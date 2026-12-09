from dataclasses import replace

import pytest
from PySide6.QtCore import QItemSelectionModel
from PySide6.QtWidgets import QCheckBox, QComboBox, QDialog, QPushButton

from tests.gui.test_nowe_szkice_allegro import panel, wykonaj


@pytest.mark.parametrize("aktywny", [-1, 150])
def test_nowy_produkt_otwiera_sie_od_razu_dla_calej_paczki(
    qtbot, nowe_produkty_fixture, monkeypatch, aktywny
):
    offer = nowe_produkty_fixture[4]
    w, jobs = panel(
        qtbot, nowe_produkty_fixture, tuple(replace(offer, sku=f"TEST-{i}") for i in range(200))
    )
    w.tabela.setCurrentCell(aktywny, 0, QItemSelectionModel.SelectionFlag.NoUpdate)
    w.zaznacz_widoczne()
    opened = []

    def wybierz(d):
        opened.append(d.windowTitle())
        assert not d.findChild(QCheckBox).isChecked()
        search = next(b for b in d.findChildren(QPushButton) if b.text() == "Znajdź kategorię")
        search.click()
        wykonaj(jobs)
        d.findChild(QComboBox).setCurrentIndex(1)
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", wybierz)
    w.nowy_przycisk.click()
    assert opened == ["Nowy produkt • wybierz kategorię Allegro"]
    assert len(w.wybrane()) == 200
    assert all(w._ustawienia(i).nowy and w._ustawienia(i).kategoria for i in range(200))
    assert not w.trwa and not w.plany
    assert "POST" not in nowe_produkty_fixture[1].calls


def test_nowy_produkt_nie_zmienia_niezaznaczonego_aktywnego_wiersza(
    qtbot, nowe_produkty_fixture, monkeypatch
):
    offer = nowe_produkty_fixture[4]
    w, jobs = panel(qtbot, nowe_produkty_fixture, (offer, replace(offer, sku="DRUGI")))
    w.tabela.selectRow(1)
    w.tabela.setCurrentCell(0, 0, QItemSelectionModel.SelectionFlag.NoUpdate)
    original = w._ustawienia(0)

    def wybierz(d):
        d.findChild(QComboBox).addItem("Kategoria", "456")
        d.findChild(QComboBox).setCurrentIndex(1)
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", wybierz)
    w.nowy_przycisk.click()
    assert w._ustawienia(0) == original
    assert w._ustawienia(1).kategoria == "456"
    assert w.wybrane() == (1,)
    assert not jobs


def test_cala_lista_z_niepewnym_zapisem_nadal_blokuje_zmiane_kategorii(
    qtbot, nowe_produkty_fixture, monkeypatch
):
    from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia

    offer = nowe_produkty_fixture[4]
    w, jobs = panel(qtbot, nowe_produkty_fixture, (offer, replace(offer, sku="DRUGI")))
    w.wyniki = [
        WynikTworzenia(offer.sku, "Niewysłano", ""),
        WynikTworzenia("DRUGI", "Wynik nieznany", "Brak odpowiedzi"),
    ]
    w.tabela.setCurrentCell(-1, -1, QItemSelectionModel.SelectionFlag.NoUpdate)
    w.zaznacz_widoczne()
    opened = []
    monkeypatch.setattr(QDialog, "exec", lambda d: opened.append(d))
    w.nowy_produkt()
    assert not opened and not jobs
    assert "niepewnym wynikiem" in w.info.text()
