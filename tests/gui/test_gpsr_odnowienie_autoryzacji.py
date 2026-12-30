"""Jedno odnowienie po HTTP401, bez utraty formularza ani zapisu oferty."""

from PySide6.QtWidgets import QWidget

from tests.gui.test_allegro import panel_z_pamiecia, sesja
from vexlab.gui.ustawienia_sprzedazy_allegro import DaneSprzedazyAllegro
from vexlab.przypadki_uzycia.ustawienia_sprzedazy_allegro import SlownikiSprzedazy


def test_gpsr_odnawia_raz_i_pobiera_listy_bez_zmiany_wpisanego_tekstu(qtbot):
    parent = QWidget()
    qtbot.addWidget(parent)
    jobs, renew = [], []
    w = DaneSprzedazyAllegro(
        parent,
        SlownikiSprzedazy((), (), (), (), (), ()),
        None,
        2,
        pobierz=lambda: SlownikiSprzedazy((), (), (), (), (), ()),
        uruchom=lambda *a: jobs.append(a),
        odnow_polaczenie=lambda *a: renew.append(a),
    )
    w.bezpieczenstwo.setPlainText("Własna instrukcja bezpieczeństwa")
    w.pobierz_listy()
    jobs.pop(0)[2]("AUTORYZACJA", "Token odrzucony")
    assert len(renew) == 1 and w._laduje
    renew[0][0]()
    assert len(jobs) == 1
    jobs.pop(0)[2]("AUTORYZACJA", "Ponowne odrzucenie")
    assert len(renew) == 1 and not w._laduje and w.widok.odswiez_panel.isEnabled()
    assert w.bezpieczenstwo.toPlainText() == "Własna instrukcja bezpieczeństwa"
    assert "Ponowne odrzucenie" in w.status.text()
    w.reject()


def test_wspolne_odnowienie_powiadamia_po_przekazaniu_nowego_tokenu(qtbot):
    from dataclasses import replace

    page, jobs = panel_z_pamiecia(qtbot)
    page.sesja = old = sesja()
    page.zapamietane = True
    seen = []
    page.sesja_odnowiona.connect(lambda *a: seen.append("token"))
    page.odnow_polaczenie(lambda: seen.append("listy"), lambda *a: seen.append("blad"))
    page.odnow_polaczenie(lambda: seen.append("drugi"), lambda *a: seen.append("blad"))
    assert len(jobs) == 1
    jobs[0][1](replace(old, token="nowy-testowy", wygasa=9000))
    assert seen == ["token", "listy", "drugi"]
    assert not page._sluchacze_odnowienia


def test_zamkniety_gpsr_nie_ponawia_odczytu_po_odnowieniu(qtbot):
    parent = QWidget()
    qtbot.addWidget(parent)
    jobs, renew = [], []
    w = DaneSprzedazyAllegro(
        parent,
        SlownikiSprzedazy((), (), (), (), (), ()),
        None,
        2,
        pobierz=lambda: SlownikiSprzedazy((), (), (), (), (), ()),
        uruchom=lambda *a: jobs.append(a),
        odnow_polaczenie=lambda *a: renew.append(a),
    )
    w.pobierz_listy()
    jobs.pop(0)[2]("AUTORYZACJA", "Token odrzucony")
    w.reject()
    renew[0][0]()
    assert not jobs


def test_po_odnowieniu_wczytuje_producentow_i_zachowuje_opis(qtbot, sprzedaz_fixture):
    parent = QWidget()
    qtbot.addWidget(parent)
    api, session = sprzedaz_fixture[1], sprzedaz_fixture[3]
    lists = api.slowniki_sprzedazy(session)
    jobs, renew = [], []
    w = DaneSprzedazyAllegro(
        parent,
        SlownikiSprzedazy((), (), (), (), (), ()),
        None,
        2,
        pobierz=lambda: lists,
        uruchom=lambda *a: jobs.append(a),
        odnow_polaczenie=lambda *a: renew.append(a),
    )
    w.bezpieczenstwo.setPlainText("Instrukcja użytkownika")
    w.pobierz_listy()
    jobs.pop(0)[2]("AUTORYZACJA", "Token odrzucony")
    renew[0][0]()
    run, done, _ = jobs.pop(0)
    done(run())
    assert w.producent.count() == len(lists.producenci) + 1
    assert w.producent.count() > 1 and not w._laduje
    assert w.bezpieczenstwo.toPlainText() == "Instrukcja użytkownika"
    assert "POST" not in api.calls
    w.reject()
