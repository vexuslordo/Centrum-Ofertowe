"""Trwałe wartości początkowe nowych paczek Allegro, osobno dla kont i środowisk."""

from dataclasses import dataclass
from typing import Protocol

from vexlab.przypadki_uzycia.allegro import BladAllegro, SesjaAllegro
from vexlab.przypadki_uzycia.przelicznik_cen_allegro import PrzelicznikCen, sprawdz_przelicznik
from vexlab.przypadki_uzycia.vat_allegro import UstawieniaVAT, sprawdz_vat


@dataclass(frozen=True)
class DomyslneOfert:
    ilosc: int = 1
    vat: UstawieniaVAT | None = None
    przelicznik: PrzelicznikCen | None = None
    waluta: str = ""


class PamiecDomyslnych(Protocol):
    def odczytaj(self, konto: str, srodowisko: str) -> DomyslneOfert: ...
    def zapisz(self, konto: str, srodowisko: str, wartosc: DomyslneOfert) -> None: ...


def sprawdz_domyslne(wartosc: DomyslneOfert, sesja: SesjaAllegro) -> None:
    if type(wartosc.ilosc) is not int or not 0 <= wartosc.ilosc <= 10000000:
        raise BladAllegro("DOMYSLNE", "Ilość musi być liczbą całkowitą od 0 do 10 000 000.")
    if type(wartosc.waluta) is not str or wartosc.waluta not in {"", "PLN", "EUR", "CZK", "HUF"}:
        raise BladAllegro(
            "DOMYSLNE", "Wybierz obsługiwaną walutę bazową lub pozostaw wybór w paczce."
        )
    if wartosc.vat is not None:
        sprawdz_vat(wartosc.vat)
    if wartosc.przelicznik is not None:
        sprawdz_przelicznik(wartosc.przelicznik, sesja, "PLN")


class DomyslneNowychOfert:
    def __init__(self, pamiec: PamiecDomyslnych) -> None:
        self.pamiec = pamiec

    def odczytaj(self, sesja: SesjaAllegro) -> DomyslneOfert:
        wynik = self.pamiec.odczytaj(sesja.konto.id, sesja.srodowisko.value)
        sprawdz_domyslne(wynik, sesja)
        return wynik

    def zapisz(self, sesja: SesjaAllegro, wartosc: DomyslneOfert) -> None:
        sprawdz_domyslne(wartosc, sesja)
        self.pamiec.zapisz(sesja.konto.id, sesja.srodowisko.value, wartosc)
