from dataclasses import replace

import pytest
from PySide6.QtWidgets import QCheckBox, QComboBox, QDialog, QDialogButtonBox, QPushButton, QWidget

from tests.gui import test_osadzone_przygotowanie as przygotowanie
from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from vexlab.gui.design_system import zastosuj_motyw
from vexlab.gui.ustawienia_sprzedazy_allegro import DaneSprzedazyAllegro
from vexlab.przypadki_uzycia.powloka import Motyw

osadzone = przygotowanie.osadzone


@pytest.fixture(autouse=True)
def motyw_przed_formularzami(qapp):
    # OknoVexLab inicjalizuje styl przed otwieraniem formularzy. Odtwarzamy ten
    # start także w testach izolowanych widgetów, zanim powstaną połączenia Qt.
    zastosuj_motyw(qapp, Motyw.CIEMNY)


def test_gpsr_pokazuje_postep_i_prowadzi_do_brakujacego_pola(qtbot, sprzedaz_fixture):
    root = QWidget()
    qtbot.addWidget(root)
    config = sprzedaz_fixture[5].sprzedaz
    d = DaneSprzedazyAllegro(root, sprzedaz_fixture[-1], config, 17)
    d.show()
    assert "3/3" in d.postep.text()
    assert all("✓" in d.tabs.tabText(i) for i in range(3))
    d.dostawa.setCurrentIndex(0)
    assert "2/3" in d.postep.text() and "cennik dostaw" in d._sekcje[1].text()
    d.tabs.setCurrentIndex(0)
    d.zapisz()
    assert d.wynik is None and d.tabs.currentIndex() == 1
    assert "cennik dostaw" in d.info.text()
    assert d.bezpieczenstwo.toPlainText() == config.bezpieczenstwo
    d.dostawa.setCurrentIndex(d.dostawa.findData(config.dostawa))
    assert "3/3" in d.postep.text()
    d.zapisz()
    assert d.wynik == config


def test_masowa_zmiana_wartosci_sama_zaznacza_pole_i_sku_jednym_kliknieciem(
    qtbot, nowe_produkty_fixture, monkeypatch
):
    nowe_produkty_fixture[1].znajdz_produkty = lambda *a: ()
    offer = nowe_produkty_fixture[4]
    w, jobs = panel(qtbot, nowe_produkty_fixture, (offer, replace(offer, sku="DRUGI")))
    w.ustawienia[1] = replace(w.ustawienia[1], pomin_ean=True)
    w.przygotuj()
    wykonaj(jobs)
    w.zaznacz_widoczne()

    def edit(d):
        save = d.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Save)
        assert not save.isEnabled()
        stan = next(c for c in d.findChildren(QComboBox) if c.accessibleName() == "Stan")
        stan_check = next(c for c in d.findChildren(QCheckBox) if c.text().startswith("Stan"))
        stan.setCurrentIndex(0 if stan.currentIndex() else 1)
        assert stan_check.isChecked() and save.isEnabled()
        stan_check.setChecked(False)
        stan.activated.emit(stan.currentIndex())
        assert stan_check.isChecked()
        stan_check.setChecked(False)
        sku = next(
            b for b in d.findChildren(QPushButton) if b.text() == "Użyj SKU każdego produktu"
        )
        sku.click()
        checks = [c for c in d.findChildren(QCheckBox) if c.isChecked()]
        assert len(checks) == 1 and "Kod producenta" in checks[0].text()
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", edit)
    w.uzupelnij(True)
    assert "Zastosowano parametry • Pola: 1 • Oferty: 2" in w.info.text()
    assert not w._ustawienia(0).pomin_ean and w._ustawienia(1).pomin_ean
    assert dict(w._ustawienia(0).zrodla)["kod"] == "sku"
    assert dict(w._ustawienia(1).zrodla)["kod"] == "sku"
    assert "POST" not in nowe_produkty_fixture[1].calls


def test_potwierdzenie_gpsr_pozostaje_widoczne_w_osadzonej_paczce(
    osadzone, sprzedaz_fixture, monkeypatch
):
    page, d, api, jobs, _ = osadzone

    def edit(dialog):
        dialog.wynik = sprzedaz_fixture[5].sprzedaz
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(DaneSprzedazyAllegro, "exec", edit)
    d.zaznacz_widoczne()
    d.ustaw_sprzedaz()
    page.centrum.odswiez()
    assert not d.info.isHidden() and "Zastosowano GPSR" in d.info.text()
    assert "2 ofert" in d.info.text()
    assert not jobs and "POST" not in api.calls


def test_rabat_z_panelu_produktu_pokazuje_baze_i_cene_po_rabacie(osadzone, monkeypatch):
    from vexlab.gui.rabaty_paczki import RabatyPaczki

    page, d, api, jobs, offers = osadzone
    d.zaznacz_widoczne()
    d.tabela.setCurrentCell(1, 0)
    page.centrum.odswiez(wymus=True)
    before = list(api.calls)

    def edit(dialog):
        assert dialog.zakresy[dialog.zakres.currentIndex()][1] == (1,)
        dialog.procent.setValue(10)
        dialog.zastosuj.click()
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(RabatyPaczki, "exec", edit)
    page.centrum.panel.rabat_przycisk.click()
    page.centrum.odswiez(wymus=True)
    r = d.rabaty.rabat_allegro(1)
    assert r is not None and r.bazowa == offers[1].cena
    assert page.centrum.panel.pola["Rabat"].text() == "10.00%"
    assert page.centrum.panel.pola["Cena brutto"].text() == r.cena + " PLN"
    assert d._komorka(1, 3).text() == r.cena
    assert not d._ustawienia(0).cena and not d.plany
    assert api.calls == before and not jobs
