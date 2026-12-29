"""Jedna paczka może zawierać różne kategorie i osobne grupy parametrów."""

from dataclasses import replace

from PySide6.QtWidgets import QCheckBox, QDialog, QInputDialog

from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from vexlab.przypadki_uzycia.kategorie_paczki_allegro import dobierz_kategorie
from vexlab.przypadki_uzycia.nowe_szkice_allegro import KategoriaSzkicu


def test_allegro_dobiera_kazdy_produkt_osobno_i_parametry_nie_przeciekaja(
    qtbot, nowe_produkty_fixture, monkeypatch
):
    service, api, _, session, offer, settings = nowe_produkty_fixture
    offers = (
        replace(offer, tytul="Pierwszy produkt do motocykla"),
        replace(offer, sku="DRUGI", tytul="Drugi produkt do motocykla"),
    )
    api.kategorie = lambda s, title: (
        KategoriaSzkicu("123" if title.startswith("Pierwszy") else "456", title),
    )
    w, jobs = panel(qtbot, nowe_produkty_fixture, offers)
    for i in range(2):
        w.ustawienia[i] = replace(settings, nowy=False, kategoria="", produkt="")
    w.zaznacz_widoczne()
    monkeypatch.setattr(QDialog, "exec", lambda _: QDialog.DialogCode.Accepted)
    w.dobierz_kategorie_paczki()
    wykonaj(jobs)
    assert [w._ustawienia(i).kategoria for i in range(2)] == ["123", "456"]
    assert not w.plany and "POST" not in api.calls
    monkeypatch.setattr(QInputDialog, "getItem", lambda *a: (a[3][1], True))

    def accept(dialog):
        dialog.findChild(QCheckBox, "pomin_ean_allegro").setChecked(True)
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", accept)
    w.uzupelnij(True)
    assert not w._ustawienia(0).pomin_ean and w._ustawienia(1).pomin_ean
    assert [w._ustawienia(i).kategoria for i in range(2)] == ["123", "456"]
    assert "POST" not in api.calls


def test_niejednoznacznosc_nie_wybiera_pierwszej_i_zachowuje_reczne(nowe_produkty_fixture):
    service, api, _, session, offer, settings = nowe_produkty_fixture
    api.kategorie = lambda *a: (KategoriaSzkicu("123", "A"), KategoriaSzkicu("456", "B"))
    empty = replace(settings, nowy=False, kategoria="", produkt="")
    manual = replace(settings, nowy=True, kategoria="789")
    result = dobierz_kategorie(
        service, session, ((offer, empty), (offer, manual)), lambda: True, lambda: False
    )
    assert result[0].ustawienia == empty and result[0].produkt is None
    assert result[1].ustawienia == manual and result[1].produkt is None
    assert "POST" not in api.calls


def test_zmiana_konta_lub_stop_nie_pobiera_propozycji(nowe_produkty_fixture):
    service, api, _, session, offer, settings = nowe_produkty_fixture
    api.kategorie = lambda *a: (_ for _ in ()).throw(AssertionError("Nie wolno pobierać"))
    assert (
        dobierz_kategorie(service, session, ((offer, settings),), lambda: False, lambda: False)
        == ()
    )
    assert (
        dobierz_kategorie(service, session, ((offer, settings),), lambda: True, lambda: True) == ()
    )


def test_koncowy_plan_przygotowuje_nowosci_w_roznych_kategoriach(nowe_produkty_fixture):
    service, api, _, session, offer, settings = nowe_produkty_fixture
    offers = (
        replace(offer, sku="PIERWSZY", tytul="Pierwszy produkt do motocykla"),
        replace(offer, sku="DRUGI", tytul="Drugi produkt do motocykla"),
    )
    api.kategorie = lambda s, title: (
        KategoriaSzkicu("123" if title.startswith("Pierwszy") else "456", title),
    )
    empty = replace(settings, nowy=False, kategoria="", produkt="")
    result = dobierz_kategorie(
        service, session, tuple((o, empty) for o in offers), lambda: True, lambda: False
    )
    plans = tuple(
        service.przygotuj(session, o, replace(r.ustawienia, wartosci=settings.wartosci))
        for o, r in zip(offers, result, strict=True)
    )
    assert [p.produkt.kategoria for p in plans] == ["123", "456"]
    assert all(not p.bledy for p in plans)
    assert "POST" not in api.calls


def test_automat_calej_paczki_nie_narzuca_starej_kategorii(qtbot, nowe_produkty_fixture):
    service, api, _, session, offer, settings = nowe_produkty_fixture
    offers = (
        replace(offer, tytul="Pierwszy produkt do motocykla"),
        replace(offer, sku="DRUGI", tytul="Drugi produkt do motocykla"),
    )
    queries = []

    def categories(s, title):
        queries.append(title)
        return (KategoriaSzkicu("123" if title.startswith("Pierwszy") else "456", title),)

    api.kategorie = categories
    api.znajdz_produkty = lambda *a: ()
    w, jobs = panel(qtbot, nowe_produkty_fixture, offers)
    w.automatyczny_dobor.setChecked(True)
    for i in range(2):
        w.ustawienia[i] = replace(settings, nowy=True, kategoria="999")
    w._reczne_dopasowania.update((0, 1))
    w.przygotuj()
    wykonaj(jobs)
    assert queries == [o.tytul for o in offers]
    assert [p.produkt.kategoria for p in w.plany] == ["123", "456"]
    assert all(not p.bledy for p in w.plany)
    assert "POST" not in api.calls


def test_brak_jednoznacznej_propozycji_nie_uzywa_starej_kategorii(qtbot, nowe_produkty_fixture):
    w, jobs = panel(qtbot, nowe_produkty_fixture)
    api = nowe_produkty_fixture[1]
    api.znajdz_produkty = lambda *a: ()
    api.kategorie = lambda *a: (KategoriaSzkicu("123", "A"), KategoriaSzkicu("456", "B"))
    w.automatyczny_dobor.setChecked(True)
    w.ustawienia[0] = replace(w._ustawienia(0), nowy=True, kategoria="999")
    w._reczne_dopasowania.add(0)
    w.przygotuj()
    wykonaj(jobs)
    assert w.plany[0].bledy and not w.plany[0].ustawienia.kategoria
    assert not w._mozna_wyslac(0) and "POST" not in api.calls


def test_reczny_wybor_bez_opcji_zbiorczej_dotyczy_jednej_pozycji(
    qtbot, nowe_produkty_fixture, monkeypatch
):
    offer = nowe_produkty_fixture[4]
    w, jobs = panel(qtbot, nowe_produkty_fixture, (offer, replace(offer, sku="DRUGI")))
    w.zaznacz_widoczne()
    w.tabela.setCurrentCell(0, 1)

    def accept(dialog):
        dialog.wybor.addItem("Plecaki", "999")
        dialog.wybor.setCurrentIndex(dialog.wybor.count() - 1)
        assert not dialog.razem.isChecked()
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", accept)
    before = w._ustawienia(1)
    w.nowy_produkt()
    assert w._ustawienia(0).kategoria == "999"
    assert w._ustawienia(1) == before
    assert not jobs


def test_odrzucona_propozycja_nie_jest_ponownie_narzucana_przez_automat(
    qtbot, nowe_produkty_fixture, monkeypatch
):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QTableWidget

    w, jobs = panel(qtbot, nowe_produkty_fixture)
    w.automatyczny_dobor.setChecked(True)
    nowe_produkty_fixture[1].znajdz_produkty = lambda *a: ()

    def reject_candidate(dialog):
        table = dialog.findChild(QTableWidget, "propozycjeKategoriiPaczki")
        table.item(0, 0).setCheckState(Qt.CheckState.Unchecked)
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", reject_candidate)
    w.dobierz_kategorie_paczki()
    wykonaj(jobs)
    assert not w._ustawienia(0).automatyczny and not w._ustawienia(0).kategoria
    w.przygotuj()
    wykonaj(jobs)
    assert w.plany[0].bledy and not w._mozna_wyslac(0)
    assert "POST" not in nowe_produkty_fixture[1].calls
