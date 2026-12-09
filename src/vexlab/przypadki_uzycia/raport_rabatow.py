"""Niezmienny raport podglądu rabatów; eksport nie zatwierdza cen."""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from vexlab.przypadki_uzycia.raport_wysylki import WynikRaportu
from vexlab.rdzen.kontrakty import BladTechniczny


@dataclass(frozen=True)
class WierszRaportuRabatu:
    pozycja: int
    sku: str
    produkt: str
    bazowa: str
    procent: str
    cena: str
    waluta: str
    status: str
    uwagi: str


@dataclass(frozen=True)
class RaportRabatow:
    konto: str
    srodowisko: str
    kanal: str
    rodzaj_ceny: str
    zakres: str
    wiersze: tuple[WierszRaportuRabatu, ...]


class ZapisRaportuRabatow(Protocol):
    def zapisz(self, cel: Path, raport: RaportRabatow) -> WynikRaportu: ...


class EksportujRaportRabatow:
    def __init__(self, zapis: ZapisRaportuRabatow) -> None:
        self.zapis = zapis

    def wykonaj(self, cel: Path, raport: RaportRabatow) -> WynikRaportu:
        if not raport.wiersze:
            raise BladTechniczny("Brak pozycji podglądu do eksportu.")
        if (
            any(
                not isinstance(value, str)
                for value in (
                    raport.konto,
                    raport.srodowisko,
                    raport.kanal,
                    raport.rodzaj_ceny,
                    raport.zakres,
                )
            )
            or any(
                type(w.pozycja) is not int
                or w.pozycja < 1
                or any(
                    not isinstance(v, str)
                    for v in (
                        w.sku,
                        w.produkt,
                        w.bazowa,
                        w.procent,
                        w.cena,
                        w.waluta,
                        w.status,
                        w.uwagi,
                    )
                )
                for w in raport.wiersze
            )
            or len({w.pozycja for w in raport.wiersze}) != len(raport.wiersze)
        ):
            raise BladTechniczny("Podgląd zawiera nieprawidłowe dane. Nie zapisano raportu.")
        return self.zapis.zapisz(cel, raport)
