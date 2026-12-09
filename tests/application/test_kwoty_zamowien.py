from decimal import Decimal

import pytest

from tests.integration.test_zamowienia_allegro import raw
from vexlab.kanaly.zamowienia_allegro import mapuj_zamowienie
from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.kwoty_zamowien import suma_pozycji, tekst_kwoty


@pytest.mark.parametrize("amount", ["1e2", "0.1234567", "1e-18", "61.50", "999999999", "-0.00"])
def test_kazda_przyjeta_cena_ma_poprawna_wartosc_pozycji(amount):
    data = raw()
    data["lineItems"][0]["price"]["amount"] = amount
    item = mapuj_zamowienie(data).pozycje[0]
    total = suma_pozycji(item.cena, item.ilosc)
    assert total != "—"
    assert Decimal(total.split()[0]) == Decimal(amount) * item.ilosc
    assert total.endswith(" PLN")


@pytest.mark.parametrize(
    "amount", ["NaN", "Infinity", "-1", "1e1000000", "1e-1000000", "1000000000"]
)
def test_nieprawidlowe_kwoty_sa_odrzucone_przed_utworzeniem_dto(amount):
    data = raw()
    data["lineItems"][0]["price"]["amount"] = amount
    with pytest.raises(BladAllegro):
        mapuj_zamowienie(data)


def test_zero_z_duzym_wykladnikiem_i_precyzja_nie_powoduja_rozrostu_tekstu():
    assert tekst_kwoty("0e999999999", "PLN") == "0 PLN"
    assert suma_pozycji("999999999.123456789123456789 PLN", 999999999) == "—"
    assert suma_pozycji("1.123456789123456789 PLN", 999999999) == (
        "1123456787.999999999876543211 PLN"
    )
