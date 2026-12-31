from dataclasses import replace

import pytest

from vexlab.adaptery.domyslne_ofert_json import DomyslneOfertJSON
from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.domyslne_ofert import DomyslneNowychOfert, DomyslneOfert
from vexlab.przypadki_uzycia.przelicznik_cen_allegro import PrzelicznikCen
from vexlab.przypadki_uzycia.vat_allegro import StawkaVAT, UstawieniaVAT


def wartosc(s):
    return DomyslneOfert(
        50,
        UstawieniaVAT((StawkaVAT("PL", "23.00"), StawkaVAT("CZ", "21.00"))),
        PrzelicznikCen("test-rule", ("allegro-cz",), s.konto.id, s.srodowisko.value),
        waluta="PLN",
    )


def test_restart_i_odseparowanie_kont_srodowisk_bez_tokenow(tmp_path, nowe_szkice_fixture):
    s = nowe_szkice_fixture[3]
    uc = DomyslneNowychOfert(DomyslneOfertJSON(tmp_path))
    assert uc.odczytaj(s) == DomyslneOfert()
    uc.zapisz(s, wartosc(s))
    restarted = DomyslneNowychOfert(DomyslneOfertJSON(tmp_path))
    assert restarted.odczytaj(replace(s, token="nowy-testowy")) == wartosc(s)
    assert restarted.odczytaj(replace(s, konto=replace(s.konto, id="inne"))) == DomyslneOfert()
    assert DomyslneOfertJSON(tmp_path).odczytaj(s.konto.id, "inne-srodowisko") == DomyslneOfert()
    assert s.token not in next(tmp_path.glob("*.json")).read_text()


def test_nieprawidlowe_dane_nie_nadpisuja_zapisu(tmp_path, nowe_szkice_fixture):
    s = nowe_szkice_fixture[3]
    uc = DomyslneNowychOfert(DomyslneOfertJSON(tmp_path))
    uc.zapisz(s, wartosc(s))
    for invalid in (
        DomyslneOfert(-1),
        DomyslneOfert(True),
        DomyslneOfert(vat=UstawieniaVAT((StawkaVAT("PL", "101"),))),
        DomyslneOfert(vat=UstawieniaVAT((StawkaVAT("PL", "23"), StawkaVAT("PL", "8")))),
        replace(wartosc(s), przelicznik=replace(wartosc(s).przelicznik, konto="inne")),
    ):
        with pytest.raises(BladAllegro):
            uc.zapisz(s, invalid)
        assert uc.odczytaj(s) == wartosc(s)


def test_przerwany_zapis_zachowuje_poprzedni(tmp_path, nowe_szkice_fixture, monkeypatch):
    s = nowe_szkice_fixture[3]
    uc = DomyslneNowychOfert(DomyslneOfertJSON(tmp_path))
    uc.zapisz(s, wartosc(s))
    monkeypatch.setattr(
        "vexlab.adaptery.domyslne_ofert_json.os.replace",
        lambda *a: (_ for _ in ()).throw(OSError("Test")),
    )
    with pytest.raises(BladAllegro):
        uc.zapisz(s, DomyslneOfert(12))
    assert uc.odczytaj(s) == wartosc(s)
    assert not list(tmp_path.glob("*.tmp"))


def test_uszkodzony_zapis_nie_jest_cicho_stosowany(tmp_path, nowe_szkice_fixture):
    s = nowe_szkice_fixture[3]
    uc = DomyslneNowychOfert(DomyslneOfertJSON(tmp_path))
    uc.zapisz(s, wartosc(s))
    next(tmp_path.glob("*.json")).write_text('{"wersja": 2}')
    with pytest.raises(BladAllegro):
        uc.odczytaj(s)
    uc.zapisz(s, DomyslneOfert())
    assert uc.odczytaj(s) == DomyslneOfert()
