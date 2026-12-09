from dataclasses import replace
from datetime import UTC, datetime

import pytest

from vexlab.przypadki_uzycia.sprawy_allegro import RodzajSprawy, SprawaAllegro
from vexlab.przypadki_uzycia.terminy_spraw import liczniki_terminow, stan_terminu, uporzadkuj_sprawy

NOW = datetime(2026, 12, 3, 12, tzinfo=UTC)
BASE = SprawaAllegro(
    "1", RodzajSprawy.REKLAMACJA, "R/1", "klient", "2026-12-01T10:00:00Z", "CLAIM_SUBMITTED", "Test"
)


@pytest.mark.parametrize(
    "due,key",
    [
        ("2026-12-03T11:59:59Z", "po_terminie"),
        ("2026-12-03T12:00:00Z", "24h"),
        ("2026-12-03T13:00:00+01:00", "24h"),
        ("2026-12-04T12:00:00Z", "24h"),
        ("2026-12-04T12:00:01Z", "pozniej"),
        ("", "brak"),
        ("błędna data", "brak"),
        ("2026-12-03T13:00:00", "brak"),
    ],
)
def test_termin_wedlug_czasu_api_i_granice_24h(due, key):
    row = replace(BASE, termin=due)
    assert stan_terminu(row, NOW).klucz == key
    assert row.termin == due


@pytest.mark.parametrize(
    "row",
    [
        replace(BASE, status="CLAIM_ACCEPTED"),
        replace(BASE, status="CLAIM_REJECTED"),
        replace(BASE, status="NOWY_NIEZNANY_STATUS"),
        replace(BASE, rodzaj=RodzajSprawy.DYSKUSJA),
        replace(BASE, rodzaj=RodzajSprawy.ZWROT),
    ],
)
def test_inne_statusy_i_rodzaje_nie_udaja_pilnych_reklamacji(row):
    assert stan_terminu(replace(row, termin="2026-01-01T00:00:00Z"), NOW).klucz == "nie_dotyczy"


def test_sortowanie_i_liczniki_bez_dopowiadania_brakujacych_terminow():
    expired = replace(BASE, id="late", termin="2026-12-02T10:00:00Z")
    soon = replace(BASE, id="soon", termin="2026-12-04T10:00:00Z")
    later = replace(BASE, id="later", termin="2026-12-10T10:00:00Z")
    closed = replace(expired, id="closed", status="CLAIM_REJECTED")
    rows = (closed, later, BASE, soon, expired)
    result = uporzadkuj_sprawy(rows, "termin", NOW)
    assert [r.id for r in result] == ["late", "soon", "later", "1", "closed"]
    count = liczniki_terminow(rows, NOW)
    assert (count.wymagaja_decyzji, count.po_terminie, count.do_24h, count.brak_terminu) == (
        4,
        1,
        1,
        1,
    )
    assert uporzadkuj_sprawy(rows, "allegro", NOW) is rows
    assert rows[0] is closed


def test_zegar_bez_strefy_nie_jest_zgadywany():
    with pytest.raises(ValueError, match="strefą"):
        stan_terminu(BASE, datetime(2026, 12, 3, 12))
