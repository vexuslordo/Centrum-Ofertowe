from dataclasses import replace

from tests.gui.test_nowe_szkice_allegro import panel
from tests.integration.test_domyslne_ofert import wartosc
from vexlab.adaptery.domyslne_ofert_json import DomyslneOfertJSON
from vexlab.gui.domyslne_ofert import DomyslneOfertPanel
from vexlab.przypadki_uzycia.domyslne_ofert import DomyslneNowychOfert


def wykonaj(jobs):
    run, done, failed = jobs.pop(0)
    done(run())


def test_zapis_i_ponowne_otwarcie_ustawien(qtbot, tmp_path, nowe_szkice_fixture):
    s = nowe_szkice_fixture[3]
    service = DomyslneNowychOfert(DomyslneOfertJSON(tmp_path))
    jobs = []
    w = DomyslneOfertPanel(service, lambda: s, lambda _: (), lambda *a: jobs.append(a))
    qtbot.addWidget(w)
    w.show()
    wykonaj(jobs)
    w.ilosc.setValue(50)
    w.vat.item(0, 1).setText("23")
    w.zapisz_domyslne()
    wykonaj(jobs)
    assert service.odczytaj(s).ilosc == 50
    w.ilosc.setValue(1)
    w.odczytaj()
    wykonaj(jobs)
    assert w.ilosc.value() == 50 and w.vat.item(0, 1).text() == "23.00"
    assert "otwarta paczka" not in w.status.text()  # Pokazano wynik wczytania, nie nowy zapis.


def test_zmiana_konta_podczas_odczytu_i_zapisu_nie_miesza_danych(
    qtbot, tmp_path, nowe_szkice_fixture
):
    s = nowe_szkice_fixture[3]
    current = [s]
    service = DomyslneNowychOfert(DomyslneOfertJSON(tmp_path))
    service.zapisz(s, wartosc(s))
    jobs = []
    w = DomyslneOfertPanel(service, lambda: current[0], lambda _: (), lambda *a: jobs.append(a))
    qtbot.addWidget(w)
    w.show()
    current[0] = replace(s, konto=replace(s.konto, id="inne"))
    wykonaj(jobs)
    assert w.ilosc.value() == 1 and "Zmieniono konto" in w.status.text()
    w.zapisz_domyslne()
    assert not jobs


def test_nowa_paczka_dostaje_domyslne_a_reczne_zmiany_pozostaja(qtbot, nowe_szkice_fixture):
    s = nowe_szkice_fixture[3]
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    defaults = wartosc(s)
    w.ustawienia.clear()
    w.zastosuj_domyslne(defaults)
    assert w._ustawienia(0).ilosc == 50 and w._ustawienia(0).vat == defaults.vat
    assert w._ustawienia(0).przelicznik == defaults.przelicznik
    w.ilosc.setValue(7)
    w.ustawienia[0] = replace(w.ustawienia[0], vat=None, przelicznik=None)
    w.zastosuj_domyslne(defaults)
    assert w._ustawienia(0).ilosc == 7 and w._ustawienia(0).vat is None
    assert not jobs


def test_paczka_w_eur_nie_dostaje_reguly_pln(qtbot, nowe_szkice_fixture):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    w.waluta.setCurrentIndex(w.waluta.findData("EUR"))
    w.ustawienia.clear()
    w.zastosuj_domyslne(wartosc(w.sesja))
    assert w._ustawienia(0).przelicznik is None and w._ustawienia(0).ilosc == 50
    assert not jobs


def test_nieprawidlowy_vat_nie_uruchamia_zapisu(qtbot, tmp_path, nowe_szkice_fixture):
    s = nowe_szkice_fixture[3]
    service = DomyslneNowychOfert(DomyslneOfertJSON(tmp_path))
    jobs = []
    w = DomyslneOfertPanel(service, lambda: s, lambda _: (), lambda *a: jobs.append(a))
    qtbot.addWidget(w)
    w.show()
    wykonaj(jobs)
    w.vat.item(0, 1).setText("abc")
    w.zapisz_domyslne()
    assert not jobs and "Stawka VAT" in w.status.text()
    assert not list(tmp_path.glob("*.json"))


def test_przywrocenie_punktu_roboczego_ma_pierwszenstwo_przed_domyslnymi(
    qtbot, nowe_szkice_fixture
):
    from vexlab.gui.stan_konfiguratora_paczki import PunktRoboczy

    original, _ = panel(qtbot, nowe_szkice_fixture)
    original.ilosc.setValue(8)
    point = PunktRoboczy.zapamietaj(original, 3)
    current, _ = panel(qtbot, nowe_szkice_fixture)
    current.ustawienia.clear()
    current.zastosuj_domyslne(wartosc(current.sesja))
    assert current._ustawienia(0).vat is not None
    assert point.przywroc(current)
    assert current._ustawienia(0).ilosc == 8 and current._ustawienia(0).vat is None
