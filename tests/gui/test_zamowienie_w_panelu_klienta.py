from dataclasses import replace
from uuid import UUID

from PySide6.QtCore import QAbstractAnimation, QPoint, Qt
from PySide6.QtGui import QPalette

from tests.gui.test_powiazania_rozmow import okno
from tests.gui.test_sprawy_allegro import zakoncz
from vexlab.gui.design_system import zastosuj_motyw
from vexlab.przypadki_uzycia.powloka import Motyw


def powiaz(p, jobs):
    p.klient.powiaz_przycisk.click()
    d = p.okno_powiazania
    zakoncz(jobs)
    d.lista.setCurrentRow(0)
    d.zapisz.click()
    zakoncz(jobs)
    zakoncz(jobs)
    assert not jobs


def rozwin(qtbot, card):
    if not card.rozwin.isChecked():
        card.rozwin.click()
    qtbot.waitUntil(lambda: card.animacja.state() == QAbstractAnimation.State.Stopped)
    assert card.dane.isVisible()


def test_zamowienie_widoczne_od_razu_z_produktami_kwota_i_statusami(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    assert not p.klient.karta_zamowienia.isVisible()
    powiaz(p, jobs)
    card = p.klient.karta_zamowienia
    assert card.isVisible() and not card.dane.isVisible()
    rozwin(qtbot, card)
    assert card.kwota.text() == "123.00 PLN"
    assert card.data.text().startswith("Zakup: 18.11.2026 · ")
    assert "Nowe" in card.status.text()
    assert "Gotowe do obsługi" in card.zakup.text()
    assert "Za pobraniem" in card.platnosc.text()
    assert "Część testowa" in card.produkty.text() and "2 ×" in card.produkty.text()
    assert "00123" not in card.produkty.text()
    assert card.numer.toolTip() == api.row.id
    assert api.row.dostawa in card.dostawa.text()
    assert all(p.klient.pola[k].text() == "—" for k in ("zakupy", "wartosc", "relacja"))
    # Odłączenie nie zostawia w panelu starych produktów.
    p.klient.odlacz_zamowienie.click()
    zakoncz(jobs)
    zakoncz(jobs)
    assert not card.isVisible() and card.produkty.text() == ""


def test_blad_odczytu_w_panelu_zachowuje_powiazanie_i_pozwala_ponowic(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    powiaz(p, jobs)
    card = p.klient.karta_zamowienia
    card.odswiez.click()
    assert not card.dane.isVisible()
    assert not card.odswiez.isEnabled()
    fn, ok, error = jobs.pop(0)
    error("HTTP", "Nie można pobrać zamówienia.")
    assert "Nie można pobrać zamówienia." in card.komunikat.text()
    assert card.odswiez.isEnabled() and not card.dane.isVisible()
    w = p.lista.currentItem().data(Qt.ItemDataRole.UserRole)
    assert len(uc.lista(account[0], w)) == 1
    api.row = replace(api.row, realizacja="SENT")
    card.odswiez.click()
    zakoncz(jobs)
    assert not card.dane.isVisible() and "Wysłane" in card.status.text()
    rozwin(qtbot, card)


def test_przelaczanie_zamowien_odrzuca_spoznione_odpowiedzi(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    w = p.lista.currentItem().data(Qt.ItemDataRole.UserRole)
    first = api.row
    second = replace(first, id=str(UUID(int=2)), kwota="777.00 PLN")
    rows = {r.id: r for r in (first, second)}
    api.szczegoly_zamowienia = lambda s, ident: rows[ident]
    for r in rows.values():
        uc.powiaz(account[0], w, r.id)
    p._powiazania_klienta(w)
    zakoncz(jobs)
    old_fn, old_ok, old_error = jobs.pop(0)
    first_value = old_fn()
    p.klient.powiazane_lista.setCurrentIndex(1)
    zakoncz(jobs)
    card = p.klient.karta_zamowienia
    assert card.kwota.text() == second.kwota
    old_ok(first_value)
    old_error("HTTP", "Nieaktualny błąd")
    assert card.kwota.text() == second.kwota
    assert "Nieaktualny błąd" not in card.komunikat.text()
    assert not jobs
    # Zmiana rozmowy usuwa kartę także przy trwającym odczycie.
    card.odswiez.click()
    fn, ok, error = jobs.pop(0)
    value = fn()
    p.lista.setCurrentRow(-1)
    ok(value)
    assert not card.isVisible() and card.kwota.text() == ""


def test_odlaczenie_i_zmiana_sesji_nie_przywraca_starej_karty(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    powiaz(p, jobs)
    card = p.klient.karta_zamowienia
    card.odswiez.click()
    fn, ok, error = jobs.pop(0)
    value = fn()
    p.klient.odlacz_zamowienie.click()
    zakoncz(jobs)
    zakoncz(jobs)
    ok(value)
    assert not card.isVisible() and card.kwota.text() == ""
    powiaz(p, jobs)
    card.odswiez.click()
    fn, ok, error = jobs.pop(0)
    value = fn()
    account[0] = replace(account[0], token="inna-sesja")
    p.polaczenie()
    ok(value)
    error("HTTP", "Stary błąd")
    assert not card.isVisible() and card.produkty.text() == ""


def test_karta_jest_tekstowa_i_ogranicza_liste_produktow(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    item = replace(api.row.pozycje[0], nazwa='<img src="https://example.invalid/x"> & tekst')
    api.row = replace(api.row, pozycje=(item,) * 5)
    powiaz(p, jobs)
    card = p.klient.karta_zamowienia
    assert card.produkty.textFormat() == Qt.TextFormat.PlainText
    assert card.produkty.text().count("<img") == 3
    assert "Pozostałe pozycje: 2" in card.produkty.text()


def test_karta_miesci_sie_w_panelu_w_obu_motywach(qtbot, tmp_path, qapp):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    api.row = replace(api.row, pozycje=(replace(api.row.pozycje[0], nazwa="Długi tytuł " * 12),))
    powiaz(p, jobs)
    card = p.klient.karta_zamowienia
    qapp.processEvents()
    assert card.parentWidget() is p.konwersacja
    position = card.mapTo(p.konwersacja, QPoint(0, 0))
    assert 0 <= position.y() <= 150
    for theme in (Motyw.CIEMNY, Motyw.JASNY):
        zastosuj_motyw(qapp, theme)
        for width, height in ((1366, 768), (1920, 1080)):
            dialog.resize(width, height)
            qapp.processEvents()
            assert card.width() <= p.konwersacja.width()
            assert p.klient_scroll.horizontalScrollBar().maximum() == 0
            background = card.palette().color(QPalette.ColorRole.Window).lightness()
            foreground = card.produkty.palette().color(QPalette.ColorRole.WindowText).lightness()
            assert abs(background - foreground) >= 128
            assert not card.dane.isVisible() and card.kwota.text() == api.row.kwota
            rozwin(qtbot, card)
            qtbot.waitUntil(lambda: card.obszar.horizontalScrollBar().maximum() == 0)
            card.rozwin.click()
            qtbot.waitUntil(lambda: card.animacja.state() == QAbstractAnimation.State.Stopped)
    zastosuj_motyw(qapp, Motyw.CIEMNY)
