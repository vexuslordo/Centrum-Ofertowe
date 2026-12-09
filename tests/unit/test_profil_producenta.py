from dataclasses import replace
from uuid import UUID

import pytest

from vexlab.domena.producent import KODY_KRAJOW, NieprawidlowyProducent, Producent


@pytest.mark.parametrize(
    "field,value",
    [
        ("kraj", "ZZ"),
        ("kraj", "Polska"),
        ("email", "brak@"),
        ("email", "a@bad..test"),
        ("email", "a@example.test\nBCC:x"),
        ("telefon", "abc123"),
        ("telefon", "++48123"),
        ("telefon", "12"),
        ("logo", b"not-image"),
        ("logo", b"\x89PNG\r\n\x1a\n" + b"x" * 131072),
        ("aktualizacja_utc", "2026-12-01T10:00:00"),
    ],
)
def test_odrzuca_nieprawidlowy_profil(field, value):
    with pytest.raises(NieprawidlowyProducent):
        replace(Producent(UUID(int=1), "Test"), **{field: value})


def test_puste_dane_i_jawna_data_utc_sa_dopuszczalne():
    p = Producent(
        UUID(int=1),
        "Test",
        kraj="GB",
        email="a@example.test",
        telefon="+44 (0) 123-456",
        aktualizacja_utc="2026-12-01T10:00:00+00:00",
    )
    assert p.zmien("Test 2", False).kraj == "GB"
    assert len(KODY_KRAJOW) == 249
