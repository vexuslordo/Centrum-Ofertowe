"""Robocza konfiguracja paczki; rejestr Allegro pozostaje źródłem stanu wysyłki."""

import hashlib
import json
from dataclasses import asdict, dataclass, replace
from typing import Protocol

from vexlab.przypadki_uzycia.allegro import BladAllegro, SesjaAllegro
from vexlab.przypadki_uzycia.nowe_szkice_allegro import (
    NoweSzkiceAllegro,
    UstawieniaSzkicu,
    WynikTworzenia,
    mozna_poprawic_przed_utworzeniem,
)
from vexlab.przypadki_uzycia.paczki_ofert import OfertaPodglad
from vexlab.przypadki_uzycia.rabaty_paczki import RabatPozycji
from vexlab.przypadki_uzycia.ustawienia_sprzedazy_allegro import UstawieniaSprzedazy


@dataclass(frozen=True)
class StanPrzygotowania:
    oferty: tuple[OfertaPodglad, ...]
    ustawienia: dict[int, UstawieniaSzkicu]
    ilosci: dict[int, int]
    reczne: frozenset[int]
    rabaty: dict[int, RabatPozycji]
    gpsr: dict[tuple[str, ...], UstawieniaSprzedazy]
    waluta: str
    ilosc: int
    producent: str
    lokalnie: bool
    automatycznie: bool
    kompletne: bool
    krok: int
    wyniki: tuple[WynikTworzenia, ...] = ()
    odrzucone: frozenset[int] = frozenset()


class PamiecPrzygotowania(Protocol):
    def zapisz(self, klucz: str, stan: StanPrzygotowania) -> None: ...
    def odczytaj(self, klucz: str) -> StanPrzygotowania | None: ...


class WznowieniePaczki:
    def __init__(self, pamiec: PamiecPrzygotowania) -> None:
        self.pamiec = pamiec

    @staticmethod
    def _klucz(s: SesjaAllegro, zrodlo: tuple[OfertaPodglad, ...]) -> str:
        data = (s.konto.id, s.srodowisko.value, tuple(asdict(o) for o in zrodlo))
        return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()

    def zapisz(
        self, s: SesjaAllegro, zrodlo: tuple[OfertaPodglad, ...], stan: StanPrzygotowania
    ) -> None:
        if len(stan.oferty) != len(zrodlo):
            raise BladAllegro("ROBOCZE", "Zmieniono zakres paczki. Zapis roboczy nie pasuje.")
        self.pamiec.zapisz(self._klucz(s, zrodlo), stan)

    def odczytaj(
        self, s: SesjaAllegro, zrodlo: tuple[OfertaPodglad, ...], serwis: NoweSzkiceAllegro
    ) -> StanPrzygotowania | None:
        stan = self.pamiec.odczytaj(self._klucz(s, zrodlo))
        if stan is None:
            return None
        n = len(zrodlo)
        indexes = set(stan.ustawienia) | set(stan.ilosci) | set(stan.reczne) | set(stan.rabaty)
        indexes |= set(stan.odrzucone)
        if (
            len(stan.oferty) != n
            or len(stan.wyniki) > n
            or not 0 <= stan.krok < 7
            or any(not 0 <= i < n for i in indexes)
        ):
            raise BladAllegro("ROBOCZE", "Niepoprawny zapis roboczy; nie przywrócono danych.")
        wyniki = []
        for i, o in enumerate(stan.oferty):
            old = stan.wyniki[i] if i < len(stan.wyniki) else None
            if old is not None and old.sku != o.sku:
                raise BladAllegro("ROBOCZE", "Wynik nie pasuje do pozycji zapisanej paczki.")
            record = serwis.rejestr.odczytaj(serwis.klucz(s, o.sku))
            if record is not None or not mozna_poprawic_przed_utworzeniem(old):
                wyniki.append(
                    WynikTworzenia(
                        o.sku,
                        "Wymaga sprawdzenia",
                        "Wznowiono wcześniejszą próbę. Odczytaj wynik Allegro; "
                        "nie wysyłaj ponownie.",
                        record.ident if record else old.ident if old else "",
                    )
                )
            elif old is not None and old.stan in {"Odrzucono", "Do poprawy"}:
                wyniki.append(old)
            else:
                wyniki.append(
                    WynikTworzenia(
                        o.sku,
                        "Nie sprawdzono",
                        "Wznowiono ustawienia. Sprawdź paczkę przed wysyłką.",
                    )
                )
        return replace(stan, wyniki=tuple(wyniki))
