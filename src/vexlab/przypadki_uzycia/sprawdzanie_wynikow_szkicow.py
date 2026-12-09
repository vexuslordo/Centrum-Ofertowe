"""Odczyt wybranego podzbioru; port nie udostępnia operacji zapisu."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import Protocol

from vexlab.przypadki_uzycia.allegro import BladAllegro, SesjaAllegro
from vexlab.przypadki_uzycia.nowe_szkice_allegro import (
    NiezgodneDaneSzkicu,
    PlanNowegoSzkicu,
    WynikTworzenia,
)
from vexlab.przypadki_uzycia.seria_szkicow_allegro import zatrzymuje_serie


class OdczytSzkicu(Protocol):
    def sprawdz(self, s: SesjaAllegro, p: PlanNowegoSzkicu) -> WynikTworzenia: ...


@dataclass(frozen=True)
class ZlecenieOdczytuSzkicow:
    sesja: SesjaAllegro
    plany: tuple[PlanNowegoSzkicu, ...]
    indeksy: tuple[int, ...]
    poprzednie: tuple[WynikTworzenia, ...]


@dataclass(frozen=True)
class RaportOdczytuSzkicow:
    aktualizacje: tuple[tuple[int, WynikTworzenia], ...]
    wybranych: int
    zatrzymano: str = ""


class SprawdzWynikiSzkicow:
    def __init__(self, odczyt: OdczytSzkicu):
        self.odczyt = odczyt

    def wykonaj(
        self,
        z: ZlecenieOdczytuSzkicow,
        *,
        stop: Callable[[], bool],
        nieaktualne: Callable[[], bool],
        postep: Callable[[int, int, str], None],
    ) -> RaportOdczytuSzkicow:
        rows = z.indeksy
        if (
            not rows
            or any(type(i) is not int for i in rows)
            or len(set(rows)) != len(rows)
            or any(i < 0 or i >= len(z.plany) or i >= len(z.poprzednie) for i in rows)
        ):
            raise BladAllegro(
                "WYBOR", "Wybierz prawidłowe pozycje do odczytu. Nie sprawdzono paczki."
            )
        for i in rows:
            p = z.plany[i]
            if (p.konto, p.srodowisko) != (z.sesja.konto.id, z.sesja.srodowisko.value):
                raise BladAllegro("KONTO", "Wybrane plany dotyczą innego konta lub środowiska.")
            if p.bledy or p.produkt is None or p.oferta.sku != z.poprzednie[i].sku:
                raise BladAllegro(
                    "PLAN", "Wybrane pozycje wymagają aktualnego planu zgodnego z SKU."
                )
        updates: list[tuple[int, WynikTworzenia]] = []
        reason = ""
        for i in rows:
            if nieaktualne():
                reason = "Zmieniono konto lub sesję."
                break
            if stop():
                reason = "Zatrzymano odczyt na Twoje polecenie."
                break
            p = z.plany[i]
            postep(len(updates), len(rows), p.oferta.sku)
            error: BladAllegro | None = None
            try:
                result = self.odczyt.sprawdz(z.sesja, p)
                if result.sku != p.oferta.sku:
                    raise BladAllegro("ODPOWIEDZ", "Odczyt zwrócił wynik innego SKU.")
                previous = z.poprzednie[i]
                if result.stan == "Nie wysłano" and previous.ident:
                    result = WynikTworzenia(
                        previous.sku,
                        "Wymaga sprawdzenia",
                        "Nie znaleziono rejestru wcześniejszej próby. Zachowano dotychczasowe ID "
                        "i blokadę ponowienia; nie oznacza to usunięcia oferty z Allegro. "
                        + result.komunikat,
                        previous.ident,
                    )
                elif result.stan == "Nie wysłano" and previous.stan in {"Odrzucono", "Do poprawy"}:
                    result = previous
                elif not result.ident and previous.ident:
                    result = replace(result, ident=previous.ident)

            except BladAllegro as exc:
                error = exc
                known = isinstance(exc, NiezgodneDaneSzkicu)
                result = WynikTworzenia(
                    p.oferta.sku,
                    "Wymaga sprawdzenia",
                    str(exc) if known else "Błąd odczytu wyniku: " + str(exc),
                    exc.ident if isinstance(exc, NiezgodneDaneSzkicu) else z.poprzednie[i].ident,
                    known,
                )
            if nieaktualne():
                reason = "Zmieniono konto lub sesję."
                break
            updates.append((i, result))
            postep(len(updates), len(rows), p.oferta.sku)
            if (
                error is not None
                and not isinstance(error, NiezgodneDaneSzkicu)
                and zatrzymuje_serie(error)
            ):
                reason = str(error)
                break
        return RaportOdczytuSzkicow(tuple(updates), len(rows), reason)
