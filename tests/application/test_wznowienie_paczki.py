from dataclasses import replace

import pytest

from vexlab.adaptery.pamiec_przygotowania import PamiecPrzygotowaniaJSON
from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia
from vexlab.przypadki_uzycia.przelicznik_cen_allegro import PrzelicznikCen
from vexlab.przypadki_uzycia.rabaty_paczki import RabatPozycji
from vexlab.przypadki_uzycia.ustawienia_sprzedazy_allegro import UstawieniaSprzedazy
from vexlab.przypadki_uzycia.vat_allegro import StawkaVAT, UstawieniaVAT
from vexlab.przypadki_uzycia.wznowienie_paczki import StanPrzygotowania, WznowieniePaczki


def stan(fixture):
    _, _, _, session, o, u = fixture
    return StanPrzygotowania(
        (o,),
        {
            0: replace(
                u,
                vat=UstawieniaVAT((StawkaVAT("PL", "23"),)),
                sprzedaz=UstawieniaSprzedazy(producent="producent-testowy"),
                przelicznik=PrzelicznikCen(
                    "test", ("allegro-cz",), session.konto.id, session.srodowisko.value
                ),
            )
        },
        {0: 3},
        frozenset({0}),
        {0: RabatPozycji(0, o.sku, "PLN", 2, "100", "10", "90")},
        {(o.sku,): UstawieniaSprzedazy(producent="producent-testowy")},
        "PLN",
        3,
        "Producent testowy",
        False,
        True,
        True,
        4,
        (WynikTworzenia(o.sku, "Gotowa do utworzenia", ""),),
        frozenset({0}),
    )


def test_restart_odtwarza_ustawienia_ale_nie_gotowosc(tmp_path, nowe_szkice_fixture):
    service, api, _, session, o, _ = nowe_szkice_fixture
    saved = stan(nowe_szkice_fixture)
    WznowieniePaczki(PamiecPrzygotowaniaJSON(tmp_path)).zapisz(session, (o,), saved)
    fresh = WznowieniePaczki(PamiecPrzygotowaniaJSON(tmp_path))
    restored = fresh.odczytaj(session, (o,), service)
    assert replace(restored, wyniki=saved.wyniki) == saved
    assert restored.wyniki[0].stan == "Nie sprawdzono"
    assert "POST" not in api.calls
    other = replace(session, konto=replace(session.konto, id="inne-konto"))
    assert fresh.odczytaj(other, (o,), service) is None
    assert fresh.odczytaj(session, (replace(o, tytul="Inna paczka"),), service) is None


def test_ledger_ma_pierwszenstwo_przed_starym_zapisem(tmp_path, nowe_szkice_fixture):
    service, api, _, session, o, u = nowe_szkice_fixture
    memory = WznowieniePaczki(PamiecPrzygotowaniaJSON(tmp_path))
    memory.zapisz(session, (o,), stan(nowe_szkice_fixture))
    p = service.przygotuj(session, o, u)
    service.utworz(session, p, lambda: False)
    count = api.calls.count("POST")
    restored = memory.odczytaj(session, (o,), service)
    assert restored.wyniki[0].stan == "Wymaga sprawdzenia" and restored.wyniki[0].ident
    assert api.calls.count("POST") == count == 1


def test_niepewny_zapis_bez_rejestru_nie_staje_sie_gotowy(tmp_path, nowe_szkice_fixture):
    service, _, _, session, o, _ = nowe_szkice_fixture
    memory = WznowieniePaczki(PamiecPrzygotowaniaJSON(tmp_path))
    saved = replace(
        stan(nowe_szkice_fixture), wyniki=(WynikTworzenia(o.sku, "Wynik nieznany", "Timeout"),)
    )
    memory.zapisz(session, (o,), saved)
    assert memory.odczytaj(session, (o,), service).wyniki[0].stan == "Wymaga sprawdzenia"


def test_awaria_zapisu_zachowuje_poprzedni_plik(tmp_path, nowe_szkice_fixture, monkeypatch):
    memory = PamiecPrzygotowaniaJSON(tmp_path)
    saved = stan(nowe_szkice_fixture)
    key = "a" * 64
    memory.zapisz(key, saved)

    def fail(*a):
        raise OSError("Testowa awaria")

    monkeypatch.setattr("vexlab.adaptery.pamiec_przygotowania.os.replace", fail)
    with pytest.raises(BladAllegro):
        memory.zapisz(key, replace(saved, krok=6))
    assert memory.odczytaj(key) == saved
    assert len(list(tmp_path.iterdir())) == 1


@pytest.mark.parametrize(
    "data",
    ["{}", '{"wersja": 2, "stan": {}}', '{"wersja": 1, "stan": {"token": "test"}}', "not json"],
)
def test_uszkodzony_plik_nie_przywraca_danych(tmp_path, data):
    (tmp_path / ("a" * 64 + ".json")).write_text(data)
    with pytest.raises(BladAllegro, match="Uszkodzony"):
        PamiecPrzygotowaniaJSON(tmp_path).odczytaj("a" * 64)
