"""Przygotowanie planów paczki wyłącznie przez odczyty istniejącego przypadku użycia."""

from collections import Counter
from collections.abc import Callable
from dataclasses import replace

from vexlab.przypadki_uzycia.allegro import SesjaAllegro
from vexlab.przypadki_uzycia.automatyczny_dobor_szkicu import AutomatycznyDoborSzkicu
from vexlab.przypadki_uzycia.nowe_szkice_allegro import (
    NoweSzkiceAllegro,
    PlanNowegoSzkicu,
    UstawieniaSzkicu,
    WynikTworzenia,
    mozna_poprawic_przed_utworzeniem,
)
from vexlab.przypadki_uzycia.odczyty_paczki import odczytaj_partie
from vexlab.przypadki_uzycia.paczki_ofert import OfertaPodglad


def przygotuj_paczke(
    serwis: NoweSzkiceAllegro,
    sesja: SesjaAllegro,
    oferty: tuple[OfertaPodglad, ...],
    ustawienia: tuple[UstawieniaSzkicu, ...],
    poprzednie: tuple[WynikTworzenia, ...],
    stare_plany: tuple[PlanNowegoSzkicu, ...],
    stop: Callable[[], bool],
    postep: Callable[[int, int, int], None],
) -> tuple[PlanNowegoSzkicu, ...]:
    if len(oferty) != len(ustawienia):
        raise ValueError("Niezgodne zakresy przygotowania")
    counts = Counter(o.sku.strip().casefold() for o in oferty)

    def czytaj(i: int) -> PlanNowegoSzkicu:
        if (
            i < len(stare_plany)
            and i < len(poprzednie)
            and not mozna_poprawic_przed_utworzeniem(poprzednie[i])
        ):
            return stare_plany[i]
        o, u = oferty[i], ustawienia[i]
        dobor = AutomatycznyDoborSzkicu(serwis)
        p = dobor.przygotuj(sesja, o, u) if u.automatyczny else dobor.przygotuj_reczny(sesja, o, u)
        if counts[o.sku.strip().casefold()] > 1:
            p = replace(
                p, bledy=(*p.bledy, "Powtórzone SKU w paczce. Rozdziel pozycje przed wysyłką.")
            )
        return p

    results = odczytaj_partie(serwis.api, tuple(range(len(oferty))), czytaj, stop, postep)
    # Po zatrzymaniu zachowujemy pozycje i ich indeksy; luka nigdy nie dostaje gotowości.
    last = max((i for i, value in enumerate(results) if value is not None), default=-1)
    return tuple(
        p
        if p is not None
        else PlanNowegoSzkicu(
            oferty[i],
            ustawienia[i],
            sesja.konto.id,
            sesja.srodowisko.value,
            serwis.czas.teraz(),
            None,
            ("Nie ukończono odczytów tej pozycji. Sprawdź paczkę ponownie.",),
        )
        for i, p in enumerate(results[: last + 1])
    )
