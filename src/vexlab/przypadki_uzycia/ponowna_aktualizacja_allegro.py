"""Jawna nowa aktualizacja dopiero po zakończeniu poprzedniej operacji."""

from collections.abc import Callable
from dataclasses import dataclass

from vexlab.przypadki_uzycia.aktualizacja_paczki_allegro import (
    AktualizujPaczkeAllegro,
    PlanAktualizacji,
)
from vexlab.przypadki_uzycia.allegro import BladAllegro, SesjaAllegro
from vexlab.przypadki_uzycia.edycja_ofert_allegro import EdytujOfertyAllegro
from vexlab.przypadki_uzycia.paczki_ofert import OfertaPodglad
from vexlab.przypadki_uzycia.zapis_szkicu_allegro import ProbaZapisu


@dataclass(frozen=True)
class KontrolaPonownejAktualizacji:
    plan: PlanAktualizacji
    poprzednia: ProbaZapisu
    czas: float
    powod: str
    tylko_opublikowane: bool


class PonownaAktualizacjaAllegro:
    def __init__(self, serwis: AktualizujPaczkeAllegro) -> None:
        self.serwis = serwis

    def _zakonczona(self, s: SesjaAllegro, ident: str, proba: ProbaZapisu) -> str:
        if not proba.operacja:
            raise BladAllegro(
                "NIEZNANY",
                "Brak ID poprzedniej operacji. Nie można potwierdzić jej zakończenia. "
                "Zachowano blokadę; nie usuwaj rejestru ręcznie.",
            )
        try:
            if self.serwis.api.operacja_szkicu(s, ident, proba.operacja):
                return "Poprzednia operacja zakończona; nowy podgląd oparty na obecnych danych."
        except BladAllegro as exc:
            if exc.kod != "ODRZUCONO":
                raise
            return "Poprzednia operacja odrzucona: " + str(exc)
        raise BladAllegro("PRZETWARZANIE", "Poprzednia aktualizacja nadal trwa. Odczekaj.")

    def sprawdz(
        self,
        s: SesjaAllegro,
        oferta: OfertaPodglad,
        ident: str,
        pola: frozenset[str],
        waluta: str,
        ilosc: int,
        aktualne: Callable[[], bool],
        *,
        tylko_opublikowane: bool = False,
    ) -> KontrolaPonownejAktualizacji:
        self.serwis.kontekst(s, aktualne)
        key = EdytujOfertyAllegro.klucz(s, ident)
        proba = self.serwis.rejestr.odczytaj(key)
        if proba is None:
            raise BladAllegro("BRAK", "Nie ma poprzedniej blokady. Pobierz zwykły podgląd zmian.")
        powod = self._zakonczona(s, ident, proba)
        plan = self.serwis.przygotuj(
            s,
            oferta,
            ident,
            pola,
            waluta,
            ilosc,
            aktualne,
            tylko_opublikowane=tylko_opublikowane,
        )
        return KontrolaPonownejAktualizacji(
            plan,
            proba,
            self.serwis.czas.teraz(),
            powod,
            tylko_opublikowane,
        )

    def potwierdz(
        self,
        s: SesjaAllegro,
        kontrola: KontrolaPonownejAktualizacji,
        zaakceptowano: bool,
        aktualne: Callable[[], bool],
    ) -> PlanAktualizacji:
        account = self.serwis.kontekst(s, aktualne, True)
        if kontrola.plan.baza.konto != account:
            raise BladAllegro("KONTO", "Kontrola pochodzi z innego konta.")
        if not zaakceptowano or not 0 <= self.serwis.czas.teraz() - kontrola.czas <= 120:
            raise BladAllegro(
                "POTWIERDZENIE", "Wymagana świeża kontrola i zgoda na nową aktualizację."
            )
        p = kontrola.plan
        fresh = self.sprawdz(
            s,
            p.oferta,
            p.baza.ident,
            p.wybrane,
            p.waluta,
            p.ilosc,
            aktualne,
            tylko_opublikowane=kontrola.tylko_opublikowane,
        )
        if fresh.plan != p or fresh.poprzednia != kontrola.poprzednia:
            raise BladAllegro("KONFLIKT", "Oferta lub rejestr zmieniły się. Ponów kontrolę.")
        self.serwis.kontekst(s, aktualne, True)
        self.serwis.rejestr.archiwizuj(
            EdytujOfertyAllegro.klucz(s, p.baza.ident), kontrola.poprzednia
        )
        return p
