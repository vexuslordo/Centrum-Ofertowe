"""Wykrycie oferty pyta o aktualizację, bez zapisu i bez rozszerzenia zakresu."""

import pytest
from PySide6.QtWidgets import QMessageBox

from tests.gui.test_osadzone_przygotowanie import osadzone as osadzone
from vexlab.przypadki_uzycia.duplikaty_allegro import IstniejacaOferta
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia


def test_wykrycie_otwiera_automatyczne_przygotowanie_bez_dodatkowego_pytania(osadzone, monkeypatch):
    _, w, api, jobs, offers = osadzone
    w.aktualizacja_paczki = object()
    w.duplikaty[1] = (IstniejacaOferta("123", offers[1].tytul, offers[1].sku, "ACTIVE"),)
    opened = []
    monkeypatch.setattr(w, "_otworz_aktualizacje", opened.append)
    monkeypatch.setattr(QMessageBox, "question", lambda *a: pytest.fail("Zbędne pytanie"))
    w._zaproponuj_aktualizacje((0, 1))
    assert opened == [(1,)]
    assert not jobs and "POST" not in api.calls
    w._zaproponuj_aktualizacje((0, 1))
    assert opened == [(1,)]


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


def test_przycisk_aktualizacji_opublikowanych_uzywa_zaznaczonego_zakresu(osadzone, monkeypatch):
    _, w, _, jobs, _ = osadzone
    w.aktualizacja_paczki = object()
    w.tabela.clearSelection()
    w.tabela.selectRow(1)
    calls = []
    monkeypatch.setattr(w, "_otworz_aktualizacje", lambda rows, **kw: calls.append((rows, kw)))
    w._przyciski()
    w.aktualizuj_przycisk.click()
    assert calls == [((1,), {"tylko_opublikowane": True})]
    assert not jobs
