"""Jednoznaczna prezentacja wyniku, bez zmiany kanonicznego stanu i zgód zapisu."""

import re
from dataclasses import dataclass

from vexlab.gui.prezentacja_wysylki import STANY_DO_SPRAWDZENIA, STANY_POTWIERDZONE
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia


@dataclass(frozen=True)
class StanWysylkiUI:
    tekst: str
    grupa: str
    ton: str


def powod_wstrzymania(w: WynikTworzenia) -> str:
    if w.ident or w.stan not in {"Odrzucono", "Do poprawy"}:
        return ""
    if re.search(r"HTTP\s*429|\(429\)|limit (?:zapisów |żądań )?Allegro", w.komunikat, re.I):
        return "limit"
    if re.search(r"HTTP\s*(?:401|403)|odrzuciło autoryzację", w.komunikat, re.I):
        return "konto"
    return ""


def stan_wysylki(w: WynikTworzenia) -> StanWysylkiUI:
    if w.stan == "Opublikowane":
        return StanWysylkiUI("Opublikowane", "istniejace", "zielony")
    if w.stan in STANY_DO_SPRAWDZENIA or w.odczytany_szkic:
        return StanWysylkiUI("Sprawdź wynik", "sprawdz", "zloty")
    if w.stan in STANY_POTWIERDZONE:
        return StanWysylkiUI(
            "Szkic zapisany" if w.ident else "Sprawdź wynik",
            "zapisane" if w.ident else "sprawdz",
            "zielony" if w.ident else "zloty",
        )
    if w.stan == "Już na Allegro" and w.ident:
        labels = {
            "INACTIVE": "Szkic na Allegro",
            "ENDED": "Zakończona",
            "ACTIVATING": "W trakcie publikacji",
        }
        return StanWysylkiUI(labels.get(w.publikacja, "Już na Allegro"), "istniejace", "zielony")
    if w.ident or w.stan == "Już na Allegro":
        return StanWysylkiUI("Już na Allegro", "istniejace", "zielony")
    if w.stan == "Wstrzymano" or powod_wstrzymania(w):
        return StanWysylkiUI("Wstrzymane", "wstrzymane", "zloty")
    if w.stan in {"Odrzucono", "Błąd"}:
        return StanWysylkiUI("Błąd wysyłki", "bledy", "czerwony")
    if w.stan == "Do poprawy":
        return StanWysylkiUI("Do poprawy", "popraw", "zloty")
    if w.stan == "Gotowa do utworzenia":
        return StanWysylkiUI("Gotowe", "gotowe", "zielony")
    if w.stan in {"Nie sprawdzono", "Nie wysłano", "Anulowano", "Pominięto", ""}:
        return StanWysylkiUI("Nie wysłano", "niewyslane", "szary")
    return StanWysylkiUI("Sprawdź wynik", "sprawdz", "zloty")
