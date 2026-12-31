"""Kategorie nowych produktów wymagają jawnego wyboru; brak masowych sugestii."""

from dataclasses import replace

import pytest
from PySide6.QtWidgets import QCheckBox, QDialog

from tests.gui.test_nowe_szkice_allegro import panel, wykonaj


def bez_sugestii(*args):
    raise AssertionError("Przygotowanie nie może odpytywać matching-categories")


def test_reczne_rozne_kategorie_i_parametry_nie_przeciekaja(
    qtbot, nowe_produkty_fixture, monkeypatch
):
    _, api, _, _, offer, settings = nowe_produkty_fixture
    api.kategorie = bez_sugestii
    api.znajdz_produkty = lambda *a: ()
    offers = (offer, replace(offer, sku="DRUGI"))
    w, jobs = panel(qtbot, nowe_produkty_fixture, offers)
    w.automatyczny_dobor.setChecked(True)
    for i, category in enumerate(("123", "456")):
        w.ustawienia[i] = replace(settings, nowy=True, produkt="", kategoria=category)
    w.przygotuj()
    wykonaj(jobs)
    assert [p.produkt.kategoria for p in w.plany] == ["123", "456"]
    monkeypatch.setattr("vexlab.gui.nowe_szkice_allegro.wybierz_grupe", lambda *a: 1)

    def accept(dialog):
        dialog.findChild(QCheckBox, "pomin_ean_allegro").setChecked(True)
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", accept)
    w.zaznacz_widoczne()
    w.uzupelnij(True)
    assert not w._ustawienia(0).pomin_ean and w._ustawienia(1).pomin_ean
    assert "POST" not in api.calls


@pytest.mark.parametrize("automatyczny", [True, False])
def test_brak_kategorii_wymaga_wyboru_bez_zapytan_o_sugestie(
    qtbot, nowe_produkty_fixture, automatyczny
):
    _, api, _, _, _, settings = nowe_produkty_fixture
    api.kategorie = bez_sugestii
    api.znajdz_produkty = lambda *a: ()
    w, jobs = panel(qtbot, nowe_produkty_fixture)
    w.ustawienia[0] = replace(settings, nowy=True, produkt="", kategoria="")
    w.automatyczny_dobor.setChecked(automatyczny)
    w.przygotuj()
    wykonaj(jobs)
    assert w.plany[0].bledy and not w._mozna_wyslac(0)
    assert not w._ustawienia(0).kategoria and "POST" not in api.calls


@pytest.mark.parametrize("automatyczny", [True, False])
def test_stare_zapisane_kategorie_nie_sa_potajemnie_nadpisywane(
    qtbot, nowe_produkty_fixture, automatyczny
):
    _, api, _, _, _, settings = nowe_produkty_fixture
    api.kategorie = bez_sugestii
    api.znajdz_produkty = lambda *a: ()
    w, jobs = panel(qtbot, nowe_produkty_fixture)
    w.ustawienia[0] = replace(settings, nowy=True, produkt="", kategoria="999")
    w.automatyczny_dobor.setChecked(automatyczny)
    w.przygotuj()
    wykonaj(jobs)
    assert w.plany[0].ustawienia.kategoria == "999"
    assert w.plany[0].produkt.kategoria == "999"
    assert "POST" not in api.calls


def test_stara_akcja_masowa_nie_wykonuje_juz_zadnego_odczytu(qtbot, nowe_produkty_fixture):
    w, jobs = panel(qtbot, nowe_produkty_fixture)
    nowe_produkty_fixture[1].kategorie = bez_sugestii
    before = dict(w.ustawienia)
    w.dobierz_kategorie_paczki()
    assert not jobs and w.ustawienia == before
    assert "usunięty" in w.info.text()
    assert all("Dobierz kategorie" not in a.text() for a in w.menu_dzialan.actions())


def test_katalog_po_ean_pozostaje_dostepny(qtbot, nowe_produkty_fixture):
    _, api, _, _, _, settings = nowe_produkty_fixture
    api.kategorie = bez_sugestii
    w, jobs = panel(qtbot, nowe_produkty_fixture)
    w.automatyczny_dobor.setChecked(True)
    w.ustawienia[0] = replace(settings, nowy=True, kategoria="999", produkt="")
    w.przygotuj()
    wykonaj(jobs)
    assert not w.plany[0].ustawienia.nowy
    assert w.plany[0].ustawienia.produkt == api.produkt.id
    assert "POST" not in api.calls


@pytest.mark.parametrize("razem", [False, True])
def test_reczny_wybor_ma_jawny_zakres(qtbot, nowe_produkty_fixture, monkeypatch, razem):
    offer = nowe_produkty_fixture[4]
    w, jobs = panel(qtbot, nowe_produkty_fixture, (offer, replace(offer, sku="DRUGI")))
    w.zaznacz_widoczne()
    w.tabela.setCurrentCell(0, 1)

    def accept(dialog):
        dialog.wybor.addItem("Kategoria wybrana ręcznie", "999")
        dialog.wybor.setCurrentIndex(dialog.wybor.count() - 1)
        assert not dialog.razem.isChecked()
        dialog.razem.setChecked(razem)
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", accept)
    before = w._ustawienia(1)
    w.nowy_produkt()
    assert w._ustawienia(0).kategoria == "999"
    assert w._ustawienia(1).kategoria == "999" if razem else w._ustawienia(1) == before
    assert not jobs


def test_limit_operacji_nie_udaje_bledu_danych_wszystkich_produktow(nowe_produkty_fixture):
    from vexlab.gui.walidacja_paczki_ui import oznacz_oferte

    state = oznacz_oferte(
        nowe_produkty_fixture[4], blad_operacji="Limit Allegro (HTTP 429). Spróbuj za 5 s."
    )
    assert state.status == "Wstrzymane" and not state.gotowa
