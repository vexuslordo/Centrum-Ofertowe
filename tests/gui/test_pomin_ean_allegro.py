from dataclasses import replace

from PySide6.QtWidgets import QCheckBox, QDialog

from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from vexlab.gui.walidacja_paczki_ui import oznacz_oferte


def test_masowe_pominiecie_ean_bez_zaznaczania_innych_parametrow(
    qtbot, nowe_produkty_fixture, monkeypatch
):
    offer = replace(nowe_produkty_fixture[4], ean="840187525220")
    w, jobs = panel(qtbot, nowe_produkty_fixture, (offer, replace(offer, sku="DRUGI")))
    w.zaznacz_widoczne()

    def accept(d):
        check = d.findChild(QCheckBox, "pomin_ean_allegro")
        assert check is not None
        check.setChecked(True)
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", accept)
    w.parametry_masowe.click()
    wykonaj(jobs)
    assert all(w._ustawienia(i).pomin_ean for i in range(2))
    assert all(o.ean == "840187525220" for o in w.oferty)
    w.przygotuj()
    wykonaj(jobs)
    assert all(not p.bledy for p in w.plany)
    state = oznacz_oferte(w.oferty[0], w.plany[0], mozna_utworzyc=True)
    assert state.gotowa and "ean" not in state.grupy
    assert next(text for name, text, tone in state.kontrole if name == "EAN").startswith(
        "Nie dotyczy"
    )
    assert "POST" not in nowe_produkty_fixture[1].calls


def test_anulowanie_nie_zmienia_polityki_ean(qtbot, nowe_produkty_fixture, monkeypatch):
    w, jobs = panel(qtbot, nowe_produkty_fixture)

    def cancel(d):
        d.findChild(QCheckBox, "pomin_ean_allegro").setChecked(True)
        return QDialog.DialogCode.Rejected

    monkeypatch.setattr(QDialog, "exec", cancel)
    w.zaznacz_widoczne()
    w.parametry_masowe.click()
    wykonaj(jobs)
    assert not w._ustawienia(0).pomin_ean
