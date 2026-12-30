from dataclasses import replace

import pytest

from tests.integration.test_nowe_szkice_allegro import Transport, odpowiedz
from vexlab.kanaly.nowe_szkice_allegro import NoweSzkiceAPI
from vexlab.przypadki_uzycia.allegro import BladAllegro


def kategorie(ident="123"):
    return odpowiedz(200, {"matchingCategories": [{"id": ident, "name": "Kategoria"}]})


def meta():
    return (
        odpowiedz(200, {"id": "123", "name": "Kategoria", "leaf": True}),
        odpowiedz(200, {"parameters": []}),
    )


def test_cache_sugestii_jest_osobny_dla_tytulu_konta_i_sesji(nowe_szkice_fixture):
    s = nowe_szkice_fixture[3]
    t = Transport(kategorie("123"), kategorie("456"), kategorie(), kategorie())
    api = NoweSzkiceAPI(t)
    assert api.kategorie(s, "Plecak")[0].id == "123"
    assert api.kategorie(s, "Rękawice")[0].id == "456"
    for _ in range(10):
        assert api.kategorie(s, "Plecak")[0].id == "123"
    api.kategorie(replace(s, konto=replace(s.konto, id="drugie")), "Plecak")
    api.kategorie(replace(s, token="nowa-sesja-testowa"), "Plecak")
    assert len(t.calls) == 4
    assert s.token not in repr(api._propozycje_kategorii)


def test_ttl_i_odswiezenie_metadanych_nie_uzywaja_starego_wyniku(nowe_szkice_fixture, monkeypatch):
    s = nowe_szkice_fixture[3]
    now = [0.0]
    monkeypatch.setattr("vexlab.kanaly.nowe_szkice_allegro.time.monotonic", lambda: now[0])
    t = Transport(kategorie(), kategorie("456"), *meta(), *meta(), odpowiedz(403, {}), *meta())
    api = NoweSzkiceAPI(t)
    api.kategorie(s, "Plecak")
    now[0] = 61
    assert api.kategorie(s, "Plecak")[0].id == "456"
    api.nowy_produkt(s, "123")
    now[0] = 150
    api.nowy_produkt(s, "123")  # Wspólne parametry nie są pobierane ponownie po 30 sekundach.
    assert len(t.calls) == 4
    api.nowy_produkt(s, "123", True)
    assert len(t.calls) == 6
    with pytest.raises(BladAllegro):
        api.nowy_produkt(s, "123", True)
    api.nowy_produkt(s, "123")  # Nie wracamy do starego cache po nieudanym odświeżeniu.
    assert len(t.calls) == 9


def test_blad_sugestii_nie_jest_zapamietywany(nowe_szkice_fixture, monkeypatch):
    now = [0.0]
    monkeypatch.setattr("vexlab.kanaly.nowe_szkice_allegro.time.monotonic", lambda: now[0])
    t = Transport(odpowiedz(429, {}), kategorie())
    api = NoweSzkiceAPI(t)
    s = nowe_szkice_fixture[3]
    with pytest.raises(BladAllegro):
        api.kategorie(s, "Plecak")
    with pytest.raises(BladAllegro, match="60 s"):
        api.kategorie(s, "Plecak")
    assert len(t.calls) == 1
    now[0] = 61
    assert api.kategorie(s, "Plecak")[0].id == "123" and len(t.calls) == 2


def test_retry_after_blokuje_odczyty_tylko_wlasciwej_sesji(nowe_szkice_fixture, monkeypatch):
    from vexlab.przypadki_uzycia.allegro import OdpowiedzAllegro

    now = [0.0]
    monkeypatch.setattr("vexlab.kanaly.nowe_szkice_allegro.time.monotonic", lambda: now[0])
    t = Transport(OdpowiedzAllegro(429, b"{}", odstep=7), kategorie(), kategorie())
    api = NoweSzkiceAPI(t)
    s = nowe_szkice_fixture[3]
    with pytest.raises(BladAllegro, match="7 s"):
        api.kategorie(s, "Pierwszy")
    with pytest.raises(BladAllegro, match="7 s"):
        api.kategorie(s, "Drugi")
    assert len(t.calls) == 1
    api.kategorie(replace(s, token="inna-testowa-sesja"), "Drugi")
    now[0] = 8
    api.kategorie(s, "Drugi")
    assert len(t.calls) == 3
