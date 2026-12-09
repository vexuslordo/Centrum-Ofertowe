from dataclasses import replace

import pytest
from PySide6.QtCore import QItemSelectionModel
from PySide6.QtWidgets import QDialog

from tests.gui.test_kanaly_przygotowania import panel as panel_kanalow
from tests.gui.test_nowe_szkice_allegro import panel
from vexlab.gui.rabaty_paczki import RabatyPaczki
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia
from vexlab.przypadki_uzycia.szkice_presta import WynikPresta


def ustaw(monkeypatch, percent, scope=None, channel="allegro"):
    def edit(d):
        d.kanal.setCurrentIndex(d.kanal.findData(channel))
        if scope is not None:
            d.zakres.setCurrentIndex(scope)
        d.procent.setValue(percent)
        d.zastosuj.click()
        return QDialog.DialogCode.Accepted if d.wynik else QDialog.DialogCode.Rejected

    monkeypatch.setattr(RabatyPaczki, "exec", edit)


def test_cala_paczka_pojedynczy_produkt_i_powtorne_ustawienie_bez_kumulacji(
    qtbot, nowe_szkice_fixture, monkeypatch
):
    o = nowe_szkice_fixture[4]
    w, jobs = panel(
        qtbot, nowe_szkice_fixture, (replace(o, cena="100"), replace(o, sku="B", cena="200"))
    )
    w.tabela.setCurrentCell(-1, -1, QItemSelectionModel.SelectionFlag.NoUpdate)
    w.zaznacz_widoczne()
    source = w.oferty
    ustaw(monkeypatch, 10, 0)
    w.rabat_przycisk.click()
    assert [w._ustawienia(i).cena for i in range(2)] == ["90.00", "180.00"]
    w.rabat_przycisk.click()
    assert [w._ustawienia(i).cena for i in range(2)] == ["90.00", "180.00"]
    ustaw(monkeypatch, 25)
    w.rabaty.otworz(1)
    assert [w._ustawienia(i).cena for i in range(2)] == ["90.00", "150.00"]
    assert w.wybrane() == (0, 1)
    ustaw(monkeypatch, 0)
    w.rabaty.otworz(1)
    assert w._ustawienia(1).cena == "200.00"
    assert w.oferty is source and not jobs
    assert "Rabat 0% zastosowany" in w.info.text()
    assert "POST" not in nowe_szkice_fixture[1].calls


@pytest.mark.parametrize("stan", ["Utworzono szkic", "Wynik nieznany"])
def test_zablokowany_wynik_jest_pominiety_bez_usuniecia_id(
    qtbot, nowe_szkice_fixture, monkeypatch, stan
):
    o = replace(nowe_szkice_fixture[4], cena="100")
    w, jobs = panel(qtbot, nowe_szkice_fixture, (o, replace(o, sku="B")))
    result = WynikTworzenia("B", stan, "Zachowaj", "123")
    w.wyniki = (WynikTworzenia(o.sku, "Nie sprawdzono", ""), result)
    ustaw(monkeypatch, 10, 0)
    w.rabaty.otworz()
    assert w._ustawienia(0).cena == "90.00" and not w._ustawienia(1).cena
    assert w.wyniki[1] == result
    assert set(w.rabaty.rabaty["allegro"]) == {0} and not jobs


def test_anulowanie_i_zmiana_sesji_nie_zmieniaja_cen(qtbot, nowe_szkice_fixture, monkeypatch):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    before = dict(w.ustawienia)
    monkeypatch.setattr(RabatyPaczki, "exec", lambda d: QDialog.DialogCode.Rejected)
    w.rabaty.otworz()
    assert w.ustawienia == before and not w.rabaty.rabaty["allegro"]

    def edit(d):
        d.procent.setValue(10)
        d.zastosuj.click()
        w.zmiana_sesji()
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(RabatyPaczki, "exec", edit)
    w.rabaty.otworz()
    assert w.ustawienia == before and not w.rabaty.rabaty["allegro"] and not jobs


def test_rabat_sklepu_nie_zmienia_allegro_i_nie_wysyla(qtbot, nowe_szkice_fixture, monkeypatch):
    w, c, api, config, jobs = panel_kanalow(qtbot, nowe_szkice_fixture)
    a_before, p_before = dict(w.ustawienia), c.plany[0]
    plans, source, count = w.plany, w.oferty, len(jobs)
    ustaw(monkeypatch, 10, 0, "presta")
    w.rabaty.otworz()
    assert c.plany[0].netto == "13.950000"
    assert c.robocze[0] == c.plany[0]
    assert replace(c.plany[0], netto=p_before.netto) == p_before
    assert w.ustawienia == a_before and w.plany is plans and w.oferty is source
    assert len(jobs) == count
    assert not api.calls
    c.wyniki[0] = WynikPresta("SKLEP-1", "Wynik nieznany", "Sprawdź", "77")
    after = c.plany[0]
    ustaw(monkeypatch, 20, 0, "presta")
    w.rabaty.otworz()
    assert c.plany[0] == after and c.wyniki[0].ident == "77"


def test_blad_ceny_blokuje_calosc_zamiast_czesciowej_zmiany(
    qtbot, nowe_szkice_fixture, monkeypatch
):
    o = nowe_szkice_fixture[4]
    w, jobs = panel(
        qtbot, nowe_szkice_fixture, (replace(o, cena="100"), replace(o, sku="B", cena="blad"))
    )
    original = dict(w.ustawienia)

    def edit(d):
        d.procent.setValue(10)
        assert not d.zastosuj.isEnabled() and not d._podglad
        assert "B:" in d.info.text()
        return QDialog.DialogCode.Rejected

    monkeypatch.setattr(RabatyPaczki, "exec", edit)
    w.rabaty.otworz()
    assert w.ustawienia == original and not jobs
