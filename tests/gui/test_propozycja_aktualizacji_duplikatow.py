"""Wykrycie oferty pyta o aktualizację, bez zapisu i bez rozszerzenia zakresu."""

import pytest
from PySide6.QtWidgets import QMessageBox

from tests.gui.test_osadzone_przygotowanie import osadzone as osadzone
from vexlab.przypadki_uzycia.duplikaty_allegro import IstniejacaOferta
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia


@pytest.mark.parametrize("zgoda", [False, True])
def test_pytanie_i_odmowa_nie_wykonuja_zapisu(osadzone, monkeypatch, zgoda):
    _, w, api, jobs, offers = osadzone
    w.aktualizacja_paczki = object()
    w.duplikaty[1] = (IstniejacaOferta("123", offers[1].tytul, offers[1].sku, "ACTIVE"),)
    opened, questions = [], []
    monkeypatch.setattr(w, "_otworz_aktualizacje", opened.append)

    def answer(*args):
        questions.append(args)
        return QMessageBox.StandardButton.Yes if zgoda else QMessageBox.StandardButton.No

    monkeypatch.setattr(QMessageBox, "question", answer)
    w._zaproponuj_aktualizacje((0, 1))
    assert opened == ([(1,)] if zgoda else [])
    assert questions[0][-1] == QMessageBox.StandardButton.No
    assert not jobs and "POST" not in api.calls
    w._zaproponuj_aktualizacje((0, 1))
    assert len(questions) == 1


def test_wykrycie_podczas_serii_nie_wybiera_pierwszego_celu(osadzone, monkeypatch):
    _, w, _, _, offers = osadzone
    w.aktualizacja_paczki = object()
    w.wyniki = (WynikTworzenia(offers[0].sku, "Już na Allegro", "", "123"),)
    opened = []
    monkeypatch.setattr(w, "_otworz_aktualizacje", opened.append)
    monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.Yes)
    w._zaproponuj_aktualizacje((0,))
    assert opened == [(0,)]
    assert not w.duplikaty  # updater wymaga odczytu kandydatów, nie zgaduje celu z raportu


def test_niepewny_wynik_nie_proponuje_aktualizacji(osadzone, monkeypatch):
    _, w, _, _, offers = osadzone
    w.aktualizacja_paczki = object()
    w.wyniki = (WynikTworzenia(offers[0].sku, "Wymaga sprawdzenia", "", "123"),)
    monkeypatch.setattr(QMessageBox, "question", lambda *a: pytest.fail("Nie wolno pytać"))
    w._zaproponuj_aktualizacje((0,))
