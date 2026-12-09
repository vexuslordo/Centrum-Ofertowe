"""Lokalny podgląd terminów wskazanych przez Allegro, bez wyznaczania nowych terminów."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from vexlab.przypadki_uzycia.sprawy_allegro import RodzajSprawy, SprawaAllegro


@dataclass(frozen=True)
class StanTerminuSprawy:
    klucz: str
    opis: str
    data: datetime | None = None


@dataclass(frozen=True)
class LicznikiTerminow:
    wymagaja_decyzji: int
    po_terminie: int
    do_24h: int
    brak_terminu: int


def data_sprawy(value: str) -> datetime | None:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.utcoffset() is None:
            return None
        return parsed.astimezone(UTC)
    except (ValueError, OverflowError):
        return None


def stan_terminu(sprawa: SprawaAllegro, teraz: datetime) -> StanTerminuSprawy:
    if teraz.utcoffset() is None:
        raise ValueError("Podgląd terminów wymaga czasu ze strefą.")
    if sprawa.rodzaj != RodzajSprawy.REKLAMACJA or sprawa.status != "CLAIM_SUBMITTED":
        return StanTerminuSprawy("nie_dotyczy", "")
    due = data_sprawy(sprawa.termin)
    if due is None:
        return StanTerminuSprawy(
            "brak",
            "Brak terminu w danych Allegro"
            if not sprawa.termin
            else "Nieprawidłowy termin w danych Allegro",
        )
    now = teraz.astimezone(UTC)
    if due < now:
        return StanTerminuSprawy("po_terminie", "Po terminie według Allegro", due)
    if due - now <= timedelta(hours=24):
        return StanTerminuSprawy("24h", "Termin w najbliższych 24 godzinach", due)
    return StanTerminuSprawy("pozniej", "Termin później niż za 24 godziny", due)


def liczniki_terminow(rows: tuple[SprawaAllegro, ...], teraz: datetime) -> LicznikiTerminow:
    states = [stan_terminu(r, teraz).klucz for r in rows]
    return LicznikiTerminow(
        sum(s != "nie_dotyczy" for s in states),
        states.count("po_terminie"),
        states.count("24h"),
        states.count("brak"),
    )


def uporzadkuj_sprawy(
    rows: tuple[SprawaAllegro, ...], tryb: str, teraz: datetime
) -> tuple[SprawaAllegro, ...]:
    if tryb == "najnowsze":
        return tuple(
            sorted(
                rows,
                key=lambda r: data_sprawy(r.kiedy) or datetime.min.replace(tzinfo=UTC),
                reverse=True,
            )
        )
    if tryb == "termin":

        def key(row: SprawaAllegro) -> tuple[int, datetime]:
            state = stan_terminu(row, teraz)
            group = 2 if state.klucz == "nie_dotyczy" else 1 if state.data is None else 0
            return group, state.data or datetime.max.replace(tzinfo=UTC)

        return tuple(sorted(rows, key=key))
    return rows
