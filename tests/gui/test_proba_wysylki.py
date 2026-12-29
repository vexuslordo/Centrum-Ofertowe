from dataclasses import replace

import pytest
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QMessageBox, QSpinBox, QTableWidget

from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from vexlab.gui.proba_wysylki import wybierz_probe
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia


def przygotowanie(qtbot, fixture):
    o = fixture[4]
    w, jobs = panel(qtbot, fixture, tuple(replace(o, sku=str(i)) for i in range(4)))
    api = fixture[1]
    original = api.utworz_szkic

    def unique(s, data):
        created = original(s, data)
        ident = str(12345678 + len(api.wyniki))
        api.wyniki[data["external"]["id"]]["id"] = ident
        return replace(created, ident=ident)

    api.utworz_szkic = unique
    w.przygotuj()
    wykonaj(jobs)
    return w, jobs, api


def test_preview_liczba_i_domyslne_anulowanie(qtbot, nowe_szkice_fixture, monkeypatch):
    w, _, api = przygotowanie(qtbot, nowe_szkice_fixture)
    second = w.plany[1]
    w.plany = (
        w.plany[0],
        replace(second, produkt=replace(second.produkt, kategoria="456")),
        *w.plany[2:],
    )

    def inspect(d):
        spin = d.findChild(QSpinBox, "liczbaProbyAllegro")
        table = d.findChild(QTableWidget, "pozycjeProbyAllegro")
        spin.setValue(2)
        assert table.rowCount() == 2 and table.item(1, 0).text() == "1"
        assert table.item(1, 2).text() == "456"
        buttons = d.findChild(QDialogButtonBox)
        assert buttons.button(QDialogButtonBox.StandardButton.Cancel).isDefault()
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", inspect)
    assert wybierz_probe(w, w.plany, (0, 1, 2)) == (0, 1)
    assert "POST" not in api.calls


def test_pilot_a_potem_pozostale_tylko_z_pierwotnego_zakresu(
    qtbot, nowe_szkice_fixture, monkeypatch
):
    w, jobs, api = przygotowanie(qtbot, nowe_szkice_fixture)
    w.filtr_prezentacji = lambda i: i != 3
    w._filtruj()
    monkeypatch.setattr("vexlab.gui.nowe_szkice_allegro.wybierz_probe", lambda *a: (0,))
    confirmations = []

    def confirm(*a):
        confirmations.append(a)
        return QMessageBox.StandardButton.Yes

    monkeypatch.setattr("vexlab.gui.nowe_szkice_allegro.potwierdz_szkice", confirm)
    w.wyslij_probe()
    assert w.trwa and api.calls.count("POST") == 0
    wykonaj(jobs)
    assert list(api.wyniki) == ["0"] and w._zakres_po_probie == (0, 1, 2)
    assert w.wyniki[0].stan == "Utworzono szkic"
    w.wyslij_po_probie()
    wykonaj(jobs)
    assert set(api.wyniki) == {"0", "1", "2"}
    assert api.calls.count("POST") == 3 and len(confirmations) == 2
    before = len(jobs)
    w.wyslij_po_probie()
    assert len(jobs) == before and api.calls.count("POST") == 3


def test_odmowa_potwierdzenia_zachowuje_zaznaczenie_i_filtr(
    qtbot, nowe_szkice_fixture, monkeypatch
):
    w, jobs, api = przygotowanie(qtbot, nowe_szkice_fixture)
    w.filtr.setCurrentIndex(w.filtr.findText("Gotowe"))
    w.zaznacz_widoczne()
    selection, filtr, count = w.wybrane(), w.filtr.currentIndex(), len(jobs)
    monkeypatch.setattr("vexlab.gui.nowe_szkice_allegro.wybierz_probe", lambda *a: (0,))
    monkeypatch.setattr(
        "vexlab.gui.nowe_szkice_allegro.potwierdz_szkice", lambda *a: QMessageBox.StandardButton.No
    )
    w.wyslij_probe()
    assert w.wybrane() == selection and w.filtr.currentIndex() == filtr
    assert not w._proba_indeksy and len(jobs) == count and "POST" not in api.calls


@pytest.mark.parametrize(
    "stan,ident",
    [
        ("Wynik nieznany", ""),
        ("Odrzucono", ""),
        ("Szkic do poprawy", "12345678"),
        ("Utworzono — sprawdź ustawienia", "12345678"),
    ],
)
def test_niepewny_wynik_pilota_blokuje_pozostale(qtbot, nowe_szkice_fixture, stan, ident):
    w, jobs, api = przygotowanie(qtbot, nowe_szkice_fixture)
    w._proba_indeksy = (0,)
    w._zakres_po_probie = (0, 1, 2)
    w.wyniki = (WynikTworzenia("0", stan, "Wymaga sprawdzenia", ident), *w.wyniki[1:])
    before = len(jobs)
    w.wyslij_po_probie()
    assert len(jobs) == before and "Najpierw sprawdź" in w.info.text()
    assert "POST" not in api.calls


def test_zmiana_planu_w_preview_nie_wysyla_starego_zakresu(qtbot, nowe_szkice_fixture, monkeypatch):
    w, jobs, api = przygotowanie(qtbot, nowe_szkice_fixture)
    before = len(jobs)

    def changed(*a):
        w.uniewaznij()
        return (0,)

    monkeypatch.setattr("vexlab.gui.nowe_szkice_allegro.wybierz_probe", changed)
    w.wyslij_probe()
    assert len(jobs) == before and "POST" not in api.calls


def test_ukrycie_pozostalych_nie_rozszerza_zakresu(qtbot, nowe_szkice_fixture):
    w, jobs, api = przygotowanie(qtbot, nowe_szkice_fixture)
    w._proba_indeksy = (0,)
    w._zakres_po_probie = (0, 1, 2)
    w.wyniki = (WynikTworzenia("0", "Utworzono szkic", "", "12345678"), *w.wyniki[1:])
    w.filtr_prezentacji = lambda i: i != 1
    w._filtruj()
    before = len(jobs)
    w.wyslij_po_probie()
    assert len(jobs) == before and "Wyłącz filtry" in w.info.text()
    assert "POST" not in api.calls


def test_pilot_nie_uruchamia_drugiego_kanalu(qtbot, nowe_szkice_fixture):
    from types import SimpleNamespace

    from PySide6.QtWidgets import QCheckBox

    w, jobs, api = przygotowanie(qtbot, nowe_szkice_fixture)
    presta, allegro = QCheckBox(w), QCheckBox(w)
    presta.setChecked(True)
    allegro.setChecked(True)
    w.kanaly = SimpleNamespace(presta=presta, allegro=allegro)
    before = len(jobs)
    w.wyslij_probe()
    assert len(jobs) == before and "wyłącznie Allegro" in w.info.text()
    assert "POST" not in api.calls
    w.kanaly = None
