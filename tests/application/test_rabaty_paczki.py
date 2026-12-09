from dataclasses import replace

import pytest

from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.rabaty_paczki import CenaDoRabatu, przygotuj_rabaty


def test_rabat_nie_kumuluje_sie_i_zero_przywraca_cene():
    p = CenaDoRabatu(0, "A", "Produkt", "123,45", "PLN")
    first = przygotuj_rabaty((p,), "10")[0]
    assert first.cena == "111.11" and first.bazowa == "123,45"
    current = replace(p, cena=first.cena)
    assert przygotuj_rabaty((current,), "10", (first,))[0] == first
    second = przygotuj_rabaty((current,), "20", (first,))[0]
    assert second.cena == "98.76"
    assert przygotuj_rabaty((replace(p, cena=second.cena),), "0", (second,))[0].cena == "123.45"
    assert p.cena == "123,45"


def test_reczna_cena_lub_inna_waluta_uniewaznia_stara_baze():
    p = CenaDoRabatu(0, "A", "Produkt", "100", "PLN")
    old = przygotuj_rabaty((p,), "10")[0]
    for changed in (replace(p, cena="200"), replace(p, cena="90.00", waluta="EUR")):
        result = przygotuj_rabaty((changed,), "10", (old,))[0]
        assert result.bazowa == changed.cena
    assert przygotuj_rabaty((replace(p, cena="200"),), "10", (old,))[0].cena == "180.00"


def test_netto_presta_ma_szesc_miejsc_i_niezalezne_sku():
    p = CenaDoRabatu(2, "SKLEP", "Produkt", "1.234567", "EUR", 6)
    r = przygotuj_rabaty((p,), "12,50")[0]
    assert r.cena == "1.080246" and r.sku == "SKLEP" and r.waluta == "EUR"


@pytest.mark.parametrize("rate", ["-1", "100", "NaN", "Infinity", "10.001", "tekst"])
def test_nieprawidlowy_procent_nie_tworz_y_podgladu(rate):
    with pytest.raises(BladAllegro, match="0 do 99,99"):
        przygotuj_rabaty((CenaDoRabatu(0, "A", "", "100", "PLN"),), rate)


@pytest.mark.parametrize("price", ["0", "NaN", "Infinity", "abc", "9999999999", "0.001"])
def test_blad_jednej_ceny_odrzuca_caly_podglad(price):
    inputs = (CenaDoRabatu(0, "OK", "", "100", "PLN"), CenaDoRabatu(1, "ZLA", "", price, "PLN"))
    with pytest.raises(BladAllegro, match="ZLA"):
        przygotuj_rabaty(inputs, "99")
    assert inputs[0].cena == "100"


def test_brak_zakresu_lub_powtorzone_wiersze_sa_odrzucane():
    p = CenaDoRabatu(0, "A", "", "100", "PLN")
    for rows in ((), (p, p)):
        with pytest.raises(BladAllegro):
            przygotuj_rabaty(rows, "10")
