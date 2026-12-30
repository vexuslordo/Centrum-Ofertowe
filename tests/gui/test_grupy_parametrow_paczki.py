from dataclasses import replace

from PySide6.QtWidgets import QCheckBox, QDialog, QLineEdit, QPlainTextEdit, QTableWidget

from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from vexlab.gui.grupy_parametrow_paczki import GrupaParametrowPaczki, wybierz_grupe


def przygotowanie(qtbot, fixture):
    fixture[1].znajdz_produkty = lambda *a: ()
    o, u = fixture[4:]
    w, jobs = panel(qtbot, fixture, (o, replace(o, sku="DRUGI")))
    for i, value in enumerate(("WŁASNY", "")):
        w.ustawienia[i] = replace(
            u, nowy=True, kategoria="123", wartosci=(*u.wartosci, ("kod", value)), zrodla=()
        )
    w.przygotuj()
    wykonaj(jobs)
    w.tabela.selectAll()
    return w, jobs


def test_wybor_grupy_pokazuje_wlasciwe_produkty(qtbot, nowe_produkty_fixture, monkeypatch):
    w, _ = przygotowanie(qtbot, nowe_produkty_fixture)
    groups = (
        GrupaParametrowPaczki("123", "Części", True, (("A", "Pierwszy"),), 0),
        GrupaParametrowPaczki("456", "Akcesoria", False, (("B", "Drugi"),), 1),
    )

    def inspect(d):
        table = d.findChild(QTableWidget, "listaGrupParametrow")
        assert table.rowCount() == 2 and table.item(1, 0).text() == "456"
        table.setCurrentCell(1, 0)
        details = d.findChild(QPlainTextEdit)
        assert "B • Drugi" in details.toPlainText() and "Pierwszy" not in details.toPlainText()
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", inspect)
    assert wybierz_grupe(w, groups) == 1
    assert "POST" not in nowe_produkty_fixture[1].calls


def test_tylko_puste_zachowuje_indywidualny_kod(qtbot, nowe_produkty_fixture, monkeypatch):
    w, _ = przygotowanie(qtbot, nowe_produkty_fixture)
    before = tuple(w._ustawienia(i) for i in range(2))

    def inspect(d):
        d.findChild(QCheckBox, "tylkoPusteParametry").setChecked(True)
        field = next(x for x in d.findChildren(QLineEdit) if x.accessibleName() == "Kod producenta")
        field.setText("UZUPEŁNIONY")
        field.textEdited.emit(field.text())
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", inspect)
    w.uzupelnij(True)
    assert dict(w._ustawienia(0).wartosci)["kod"] == "WŁASNY"
    assert dict(w._ustawienia(1).wartosci)["kod"] == "UZUPEŁNIONY"
    assert w._ustawienia(0) == before[0]
    assert "Zmienione oferty: 1" in w.info.text()
    assert "POST" not in nowe_produkty_fixture[1].calls


def test_zmiana_sesji_w_formularzu_nie_zapisuje_parametrow(
    qtbot, nowe_produkty_fixture, monkeypatch
):
    w, _ = przygotowanie(qtbot, nowe_produkty_fixture)
    before = dict(w.ustawienia)

    def inspect(d):
        field = next(x for x in d.findChildren(QLineEdit) if x.accessibleName() == "Kod producenta")
        field.setText("NIEZAPISANY")
        field.textEdited.emit(field.text())
        w.zmiana_sesji()
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", inspect)
    w.uzupelnij(True)
    assert w.ustawienia == before and "Dane zmieniły się" in w.info.text()
    assert "POST" not in nowe_produkty_fixture[1].calls
