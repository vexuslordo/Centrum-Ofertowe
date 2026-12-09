"""Scenariusze lokalnego rejestru Producentów i porty, bez SQL i Qt."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol
from uuid import UUID, uuid4

from vexlab.domena.producent import KODY_KRAJOW, NieprawidlowyProducent, Producent
from vexlab.domena.produkt import KonfliktEdycji
from vexlab.przypadki_uzycia.bledy import BladScenariuszaKatalogu


@dataclass(frozen=True)
class ProducentDTO:
    id: UUID
    nazwa: str
    aktywny: bool
    wersja: int
    strona_www: str = ""
    kraj: str = ""
    email: str = ""
    telefon: str = ""
    logo: bytes = field(default=b"", repr=False)
    aktualizacja_utc: str = ""


@dataclass(frozen=True)
class DaneProducenta:
    nazwa: str
    aktywny: bool = True
    strona_www: str = ""
    kraj: str | None = None
    email: str | None = None
    telefon: str | None = None
    logo: bytes | None = field(default=None, repr=False)


class RepozytoriumProducentow(Protocol):
    def liczby_produktow_producentow(self) -> dict[UUID, int]: ...

    def lista_producentow(self) -> list[Producent]: ...

    def pobierz_producenta(self, id_producenta: UUID) -> Producent | None: ...

    def dodaj_producenta(self, producent: Producent) -> None: ...

    def zapisz_producenta(self, producent: Producent, oczekiwana_wersja: int) -> None: ...


def producent_dto(producent: Producent) -> ProducentDTO:
    return ProducentDTO(
        producent.id,
        producent.nazwa,
        producent.aktywny,
        producent.wersja,
        producent.strona_www,
        producent.kraj,
        producent.email,
        producent.telefon,
        producent.logo,
        producent.aktualizacja_utc,
    )


class RejestrProducentow:
    def __init__(self, repozytorium: RepozytoriumProducentow) -> None:
        self._repozytorium = repozytorium

    def lista(self) -> list[ProducentDTO]:
        return [producent_dto(p) for p in self._repozytorium.lista_producentow()]

    def liczby_produktow(self) -> dict[UUID, int]:
        return self._repozytorium.liczby_produktow_producentow()

    def dodaj(self, dane: DaneProducenta) -> ProducentDTO:
        try:
            producent = Producent(
                uuid4(),
                dane.nazwa.strip(),
                dane.aktywny,
                strona_www=dane.strona_www.strip(),
                kraj=(dane.kraj or "").strip().upper(),
                email=(dane.email or "").strip(),
                telefon=(dane.telefon or "").strip(),
                logo=dane.logo or b"",
                aktualizacja_utc=datetime.now(UTC).isoformat(),
            )
        except NieprawidlowyProducent as blad:
            raise BladScenariuszaKatalogu("WALIDACJA_PRODUCENTA", str(blad)) from blad
        self._repozytorium.dodaj_producenta(producent)
        return producent_dto(producent)

    def edytuj(self, id_producenta: UUID, wersja: int, dane: DaneProducenta) -> ProducentDTO:
        producent = self._repozytorium.pobierz_producenta(id_producenta)
        if producent is None:
            raise BladScenariuszaKatalogu(
                "PRODUCENT_NIE_ISTNIEJE", "Producent nie istnieje. Odśwież listę."
            )
        if producent.wersja != wersja:
            raise BladScenariuszaKatalogu(
                "KONFLIKT_WERSJI", "Producent zmienił się w innym formularzu. Odśwież dane."
            )
        try:
            nowy = producent.zmien(
                dane.nazwa.strip(),
                dane.aktywny,
                dane.strona_www.strip(),
                kraj=None if dane.kraj is None else dane.kraj.strip().upper(),
                email=None if dane.email is None else dane.email.strip(),
                telefon=None if dane.telefon is None else dane.telefon.strip(),
                logo=dane.logo,
                aktualizacja_utc=datetime.now(UTC).isoformat(),
            )
            self._repozytorium.zapisz_producenta(nowy, wersja)
        except NieprawidlowyProducent as blad:
            raise BladScenariuszaKatalogu("WALIDACJA_PRODUCENTA", str(blad)) from blad
        except KonfliktEdycji as blad:
            raise BladScenariuszaKatalogu("KONFLIKT_WERSJI", str(blad)) from blad
        return producent_dto(nowy)


class CzytnikLogoProducenta(Protocol):
    def przygotuj(self, plik: Path) -> bytes: ...


class WczytajLogoProducenta:
    def __init__(self, obrazy: CzytnikLogoProducenta):
        self.obrazy = obrazy

    def wykonaj(self, plik: Path) -> bytes:
        return self.obrazy.przygotuj(plik)


def kraje_producentow() -> tuple[str, ...]:
    return tuple(sorted(KODY_KRAJOW))
