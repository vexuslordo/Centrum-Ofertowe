"""Eksport jawnego podzbioru wyników, bez zależności od formatu pliku i Qt."""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia
from vexlab.rdzen.kontrakty import BladTechniczny


@dataclass(frozen=True)
class KontekstRaportu:
    konto: str
    srodowisko: str


@dataclass(frozen=True)
class WynikRaportu:
    wiersze: int
    zabezpieczone_pola: int = 0


class ZapisRaportuWysylki(Protocol):
    def zapisz(
        self, cel: Path, wyniki: tuple[WynikTworzenia, ...], kontekst: KontekstRaportu
    ) -> WynikRaportu: ...


class EksportujWynikiSzkicow:
    def __init__(self, zapis: ZapisRaportuWysylki):
        self.zapis = zapis

    def wykonaj(
        self, cel: Path, wyniki: tuple[WynikTworzenia, ...], kontekst: KontekstRaportu
    ) -> WynikRaportu:
        if not wyniki:
            raise BladTechniczny("Brak zaznaczonych wyników do eksportu.")
        if any(
            not isinstance(value, str) for value in (kontekst.konto, kontekst.srodowisko)
        ) or any(
            not isinstance(value, str)
            for w in wyniki
            for value in (w.sku, w.stan, w.ident, w.komunikat)
        ):
            raise BladTechniczny("Raport zawiera nieprawidłowe dane. Nie zapisano pliku.")
        return self.zapis.zapisz(cel, wyniki, kontekst)
