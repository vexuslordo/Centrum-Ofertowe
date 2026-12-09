"""Jawne pominięcie EAN kanału bez zmiany danych źródłowych."""

from dataclasses import replace

import pytest

from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.automatyczny_dobor_szkicu import AutomatycznyDoborSzkicu


@pytest.mark.parametrize("ean", ["840187525220", "5901234123458", "5901234123457"])
def test_nowy_produkt_bez_ean_nie_wysyla_kodu_z_paczki(nowe_produkty_fixture, ean):
    service, api, _, s, o, u = nowe_produkty_fixture
    o = replace(o, ean=ean)
    u = replace(u, pomin_ean=True, wartosci=u.wartosci + (("ean", ean),))
    p = service.przygotuj(s, o, u)
    assert not p.bledy
    assert service.utworz(s, p, lambda: False).stan == "Utworzono szkic"
    product_params = api.przeslane["productSet"][0]["product"]["parameters"]
    assert all(x["id"] != "ean" for x in product_params)
    assert o.ean == ean and p.oferta.ean == ean
    assert api.calls.count("POST") == 1


def test_wymagany_ean_nie_jest_omijany_wbrew_kategorii(nowe_produkty_fixture):
    service, api, _, s, o, u = nowe_produkty_fixture
    api.produkt = replace(
        api.produkt,
        parametry=tuple(
            replace(p, wymagany_produkt=True) if p.id == "ean" else p for p in api.produkt.parametry
        ),
    )
    p = service.przygotuj(s, replace(o, ean="840187525220"), replace(u, pomin_ean=True))
    assert any("kategoria Allegro wymaga" in b for b in p.bledy)
    with pytest.raises(BladAllegro):
        service.utworz(s, p, lambda: False)
    assert "POST" not in api.calls


def test_automatyczny_dobor_i_kontrola_przed_post_nie_uzywaja_pominietego_ean(
    nowe_produkty_fixture,
):
    service, api, _, s, o, u = nowe_produkty_fixture
    o = replace(o, ean="840187525220")
    resolver = AutomatycznyDoborSzkicu(service)
    p = resolver.przygotuj(s, o, replace(u, pomin_ean=True))
    assert not p.bledy and p.ustawienia.nowy
    assert resolver.istniejacy_przed_zapisem(s, p) == p
    assert "szukaj" not in api.calls and "POST" not in api.calls


def test_zmiana_trybu_ean_nie_resetuje_niepewnej_proby(nowe_produkty_fixture):
    service, api, _, s, o, u = nowe_produkty_fixture
    p = service.przygotuj(s, o, u)
    api.awaria = "timeout"
    with pytest.raises(BladAllegro):
        service.utworz(s, p, lambda: False)
    changed = service.przygotuj(s, o, replace(u, pomin_ean=True))
    with pytest.raises(BladAllegro) as exc:
        service.utworz(s, changed, lambda: False)
    assert exc.value.kod == "KONFLIKT"
    assert api.calls.count("POST") == 1
