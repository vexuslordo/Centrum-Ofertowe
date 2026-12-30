"""Ograniczona partia odczytów, stabilne indeksy i wspólne zatrzymanie bez ponowień."""

import re
from collections.abc import Callable
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from contextlib import AbstractContextManager
from dataclasses import dataclass, field
from threading import Event, Lock
from typing import Protocol, runtime_checkable

from vexlab.przypadki_uzycia.allegro import BladAllegro

LIMIT_ODCZYTOW = 3


def wspolny_blad_odczytu(exc: BladAllegro) -> bool:
    return exc.kod in {
        "AUTORYZACJA",
        "UPRAWNIENIA",
        "WYGASLA",
        "LIMIT",
        "SIEC",
        "REJESTR",
        "KONTO",
    } or bool(re.search(r"\bHTTP\s+(?:401|403|429|5\d\d)\b", str(exc)))


@dataclass
class KontrolaOdczytow:
    anulowano: Callable[[], bool]
    koniec: Event = field(default_factory=Event)
    powod: BladAllegro | None = None
    _blokada: Lock = field(default_factory=Lock)

    def przerwane(self) -> bool:
        return self.koniec.is_set() or self.anulowano()

    def sprawdz(self) -> None:
        if self.przerwane():
            raise BladAllegro("ANULOWANO", "Przerwano odczyty paczki. Sprawdź ją ponownie.")

    def blad(self, exc: BladAllegro) -> None:
        if wspolny_blad_odczytu(exc):
            with self._blokada:
                if self.powod is None:
                    self.powod = exc
                self.koniec.set()


@runtime_checkable
class APIWspolbieznychOdczytow(Protocol):
    def kontekst_odczytow(self, kontrola: KontrolaOdczytow) -> AbstractContextManager[None]: ...


def odczytaj_partie[T, R](
    api: object,
    pozycje: tuple[T, ...],
    czytaj: Callable[[T], R],
    anulowano: Callable[[], bool],
    postep: Callable[[int, int, int], None],
) -> tuple[R | None, ...]:
    """Tylko adapter deklarujący bezpieczny kontekst dostaje trzy równoległe zadania."""
    results: list[R | None] = [None] * len(pozycje)
    if not isinstance(api, APIWspolbieznychOdczytow):
        for i, value in enumerate(pozycje):
            if anulowano():
                break
            results[i] = czytaj(value)
            postep(i + 1, len(pozycje), i)
        return tuple(results)
    kontrola = KontrolaOdczytow(anulowano)

    def worker(value: T) -> R:
        with api.kontekst_odczytow(kontrola):
            kontrola.sprawdz()
            try:
                return czytaj(value)
            except BladAllegro as exc:
                kontrola.blad(exc)
                raise

    pending: dict[Future[R], int] = {}
    next_index = completed = 0
    with ThreadPoolExecutor(max_workers=LIMIT_ODCZYTOW, thread_name_prefix="vexlab-odczyt") as pool:
        try:
            while pending or next_index < len(pozycje):
                while (
                    len(pending) < LIMIT_ODCZYTOW
                    and next_index < len(pozycje)
                    and not kontrola.przerwane()
                ):
                    pending[pool.submit(worker, pozycje[next_index])] = next_index
                    next_index += 1
                if not pending:
                    break
                done, _ = wait(pending, return_when=FIRST_COMPLETED)
                for future in sorted(done, key=lambda f: pending[f]):
                    i = pending.pop(future)
                    try:
                        results[i] = future.result()
                    except BladAllegro as exc:
                        if exc.kod != "ANULOWANO" or not kontrola.przerwane():
                            raise
                    if kontrola.powod is not None:
                        raise kontrola.powod
                    completed += 1
                    postep(completed, len(pozycje), i)
        finally:
            kontrola.koniec.set()
            for future in pending:
                future.cancel()
    return tuple(results)
