from dataclasses import replace

from PySide6.QtCore import QAbstractAnimation, QPoint
from PySide6.QtTest import QSignalSpy
from PySide6.QtWidgets import QApplication

from tests.gui.test_powiazania_rozmow import okno
from tests.gui.test_sprawy_allegro import zakoncz
from tests.gui.test_zamowienie_w_panelu_klienta import powiaz, rozwin


def test_zwarty_kontekst_pozostaje_nad_przewijanymi_wiadomosciami(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    dialog.resize(1536, 1024)
    powiaz(p, jobs)
    card = p.klient.karta_zamowienia
    p.tresc.setPlainText("Wiadomość klienta\n" * 500)
    qtbot.waitUntil(lambda: p.tresc.verticalScrollBar().maximum() > 0)
    location = card.mapTo(p.konwersacja, QPoint())
    p.tresc.verticalScrollBar().setValue(p.tresc.verticalScrollBar().maximum())
    assert card.mapTo(p.konwersacja, QPoint()) == location
    assert not card.dane.isVisible() and not card.rozwin.isChecked()
    assert card.height() <= 150
    assert card.geometry().bottom() < p.tresc.geometry().top()
    assert p.split.count() == 4 and p.edytor.parentWidget() is p.konwersacja
    assert not jobs


def test_rozwiniecie_i_zwiniecie_animuje_i_nie_wywoluje_api(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    powiaz(p, jobs)
    card = p.klient.karta_zamowienia
    spy = QSignalSpy(card.wysokosc.valueChanged)
    card.rozwin.click()
    assert card.animacja.state() == QAbstractAnimation.State.Running
    qtbot.waitUntil(lambda: card.animacja.state() == QAbstractAnimation.State.Stopped)
    assert spy.count() > 1 and card.dane.isVisible()
    assert 0 < card.dane.height() <= 320
    assert not card.efekt.isEnabled()
    assert card.pelny.isVisible() and card.odlacz.isVisible()
    card.rozwin.click()
    assert card.dane.isVisible()  # Treść znika dopiero po zakończeniu animacji.
    qtbot.waitUntil(lambda: card.animacja.state() == QAbstractAnimation.State.Stopped)
    assert not card.dane.isVisible() and card.dane.maximumHeight() == 0
    assert not jobs and card.kwota.text() == api.row.kwota


def test_ograniczenie_animacji_i_wyczyszczenie_kontekstu(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    powiaz(p, jobs)
    card = p.klient.karta_zamowienia
    app = QApplication.instance()
    previous = app.property("ograniczAnimacje")
    app.setProperty("ograniczAnimacje", True)
    try:
        card.rozwin.click()
        assert card.dane.isVisible() and card.animacja.state() == QAbstractAnimation.State.Stopped
        card.rozwin.click()
        assert not card.dane.isVisible()
    finally:
        app.setProperty("ograniczAnimacje", previous)
    card.rozwin.click()
    p.lista.setCurrentRow(-1)
    qtbot.wait(300)
    assert not card.isVisible() and not card.rozwin.isChecked()
    assert card.animacja.state() == QAbstractAnimation.State.Stopped
    assert card.lista_produktow.count() == 0 and not card.produkty.text()


def test_status_wyslania_nie_potwierdza_platnosci_ani_nieznanej_historii(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    api.row = replace(api.row, realizacja="SENT", zaplacono="0.00 PLN")
    powiaz(p, jobs)
    card = p.klient.karta_zamowienia
    assert "Wysłane" in card.status.text()
    assert "Za pobraniem" in card.platnosc.text()
    assert card.kroki[1].property("etap") != "potwierdzony"
    assert card.kroki[3].property("etap") == "biezacy"
    card.ustaw(replace(api.row, realizacja="NIEZNANY_KOD"))
    assert card.status.text() == "Nieznany status" and card.etapy.isHidden()


def test_akcje_z_karty_korzystaja_z_istniejacych_powiazan(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    powiaz(p, jobs)
    card = p.klient.karta_zamowienia
    rozwin(qtbot, card)
    card.pelny.click()
    assert len(jobs) == 1
    zakoncz(jobs)
    card.odlacz.click()
    zakoncz(jobs)
    zakoncz(jobs)
    assert not card.isVisible() and p.klient.powiazane_lista.count() == 0


def test_ponowienie_bledu_jest_dostepne_bez_rozwijania(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    powiaz(p, jobs)
    card = p.klient.karta_zamowienia
    card.odswiez.click()
    fn, ok, error = jobs.pop(0)
    error("HTTP", "Błąd odczytu")
    assert card.ponow.isVisible() and not card.dane.isVisible()
    card.ponow.click()
    assert len(jobs) == 1
    zakoncz(jobs)
    assert not card.ponow.isVisible() and not card.dane.isVisible()
    assert card.kwota.text() == api.row.kwota


def test_odswiezenie_tego_samego_zamowienia_zachowuje_rozwiniecie(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    powiaz(p, jobs)
    card = p.klient.karta_zamowienia
    rozwin(qtbot, card)
    api.row = replace(api.row, kwota="456.00 PLN")
    card.odswiez.click()
    zakoncz(jobs)
    qtbot.waitUntil(lambda: card.animacja.state() == QAbstractAnimation.State.Stopped)
    assert card.dane.isVisible() and card.rozwin.isChecked()
    assert card.kwota.text() == "456.00 PLN" and not jobs


def test_szybkie_przelaczanie_karty_konczy_sie_w_wybranym_stanie(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    powiaz(p, jobs)
    card = p.klient.karta_zamowienia
    for _ in range(6):
        card.rozwin.click()
        qtbot.wait(35)
    qtbot.waitUntil(lambda: card.animacja.state() == QAbstractAnimation.State.Stopped)
    assert not card.dane.isVisible() and not card.rozwin.isChecked()
    assert card.dane.maximumHeight() == 0 and not jobs
