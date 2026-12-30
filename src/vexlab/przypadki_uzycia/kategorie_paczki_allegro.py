"""Jednoznaczne podpowiedzi kategorii per pozycja; wyłącznie odczyty Allegro."""

from collections.abc import Callable
from dataclasses import dataclass, replace

from vexlab.przypadki_uzycia.allegro import BladAllegro, SesjaAllegro
from vexlab.przypadki_uzycia.nowe_szkice_allegro import (
    NoweSzkiceAllegro,
    ProduktSzkicu,
    UstawieniaSzkicu,
)
from vexlab.przypadki_uzycia.paczki_ofert import OfertaPodglad


@dataclass(frozen=True)
class DoborKategorii:
    ustawienia: UstawieniaSzkicu
    nazwa: str
    komunikat: str
    produkt: ProduktSzkicu | None = None
    wstrzymano: bool = False


def dobierz_kategorie(
    serwis: NoweSzkiceAllegro,
    sesja: SesjaAllegro,
    pozycje: tuple[tuple[OfertaPodglad, UstawieniaSzkicu], ...],
    aktualne: Callable[[], bool],
    anulowano: Callable[[], bool],
    *,
    ponownie: bool = False,
) -> tuple[DoborKategorii, ...]:
    result = []
    metadata: dict[str, ProduktSzkicu] = {}
    for index, (offer, settings) in enumerate(pozycje):
        if anulowano() or not aktualne():
            break
        serwis._sesja(sesja)
        if settings.produkt or (settings.kategoria and not ponownie):
            result.append(DoborKategorii(settings, "", "Zachowano wcześniejszy wybór"))
            continue
        base = (
            replace(settings, nowy=True, kategoria="", wartosci=(), zrodla=(), automatyczny=False)
            if ponownie
            else settings
        )
        try:
            categories = {c.id: c for c in serwis.api.kategorie(sesja, offer.tytul)}
            if len(categories) != 1:
                result.append(
                    DoborKategorii(base, "", "Wybierz ręcznie: brak lub kilka propozycji Allegro")
                )
                continue
            ident, category = next(iter(categories.items()))
            if ident not in metadata:
                if anulowano() or not aktualne():
                    break
                serwis._sesja(sesja)
                metadata[ident] = serwis.api.nowy_produkt(sesja, ident)
            if metadata[ident].kategoria != ident:
                raise BladAllegro("KATEGORIA", "Metadane dotyczą innej kategorii.")
            selected = replace(
                settings,
                nowy=True,
                kategoria=ident,
                produkt="",
                wartosci=settings.wartosci if settings.kategoria == ident else (),
                zrodla=settings.zrodla if settings.kategoria == ident else (),
                automatyczny=False,
            )
            result.append(
                DoborKategorii(selected, category.nazwa, "Dobrano przez Allegro", metadata[ident])
            )
        except BladAllegro as exc:
            if exc.kod == "LIMIT":
                result.extend(
                    DoborKategorii(settings, "", str(exc), wstrzymano=True)
                    for _, settings in pozycje[index:]
                )
                break
            if exc.kod in {"AUTORYZACJA", "UPRAWNIENIA", "WYGASLA", "SIEC"}:
                raise
            result.append(DoborKategorii(base, "", str(exc)))
    return tuple(result)
