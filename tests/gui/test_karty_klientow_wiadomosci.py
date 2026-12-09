from dataclasses import replace

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QVBoxLayout

from tests.gui.test_sprawy_allegro import zakoncz
from tests.integration.test_powiazania_rozmow import serwis
from tests.integration.test_wiadomosci_allegro import Czas, Transport, watek
from vexlab.gui.karty_klientow_wiadomosci import CentrumKartKlientow
from vexlab.kanaly.wiadomosci_allegro import WiadomosciAllegroAPI
from vexlab.przypadki_uzycia.wiadomosci_allegro import OdczytajWiadomosciAllegro
from vexlab.przypadki_uzycia.zamowienia_allegro import StronaZamowien


def skrzynka(qtbot, tmp_path):
    uc, api, repo, session, row = serwis(tmp_path)
    api.zamowienia_klienta = lambda s, login, offset: StronaZamowien(
        (api.row,) if login == row.login else (), 1 if login == row.login else 0
    )
    t = Transport(
        {
            "threads": [watek(login=row.login), {**watek(login="drugi"), "id": "watek-2"}],
            "offset": 0,
            "limit": 20,
        }
    )
    msg = OdczytajWiadomosciAllegro(WiadomosciAllegroAPI(t), Czas())
    jobs, account = [], [session]
    dialog = QDialog()
    qtbot.addWidget(dialog)
    p = CentrumKartKlientow(
        msg, lambda *args: jobs.append(args), lambda: account[0], "", dialog, powiazania=uc
    )
    QVBoxLayout(dialog).addWidget(p)
    dialog.resize(1536, 1024)
    dialog.show()
    zakoncz(jobs)
    t.payload = {"messages": [], "offset": 0, "limit": 20}
    return dialog, p, uc, api, jobs, account


def dokonc(jobs):
    while jobs:
        zakoncz(jobs)


def otworz_karte(p, jobs, index):
    p.lista.setCurrentRow(index)
    dokonc(jobs)
    p._otworz_wybrana()


def test_przycisk_otwiera_osobna_karte_i_nie_duplikuje_odczytow(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    assert p.karty.count() == 1 and p.konwersacja.isHidden() and p.klient_scroll.isHidden()
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    assert p.karty.count() == 2 and len(p.otwarte_karty) == 1
    card = next(iter(p.otwarte_karty.values()))
    assert p.karty.currentWidget() is card.panel
    assert card.widok.dane.workspace.count() in (2, 3)
    card.widok.dane.czat.click()
    assert card.panel.konwersacja.isVisible() and card.panel.edytor.isVisible()
    card.widok.rozmowa_dialog.close()
    assert not card.panel.edytor.wyslij.isEnabled()
    p.karty.setCurrentWidget(p.skrzynka)
    p._otworz_wybrana()
    assert p.karty.currentWidget() is card.panel and not jobs


def test_dwie_karty_i_ponowne_otwarcie_zachowuja_oddzielne_szkice(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    first = next(iter(p.otwarte_karty.values()))
    first.panel.edytor.odpowiedz.setPlainText("Szkic pierwszego klienta")
    p.karty.setCurrentWidget(p.skrzynka)
    otworz_karte(p, jobs, 1)
    dokonc(jobs)
    second = next(c for c in p.otwarte_karty.values() if c is not first)
    second.panel.edytor.odpowiedz.setPlainText("Szkic drugiego klienta")
    p.karty.setCurrentWidget(first.panel)
    assert first.panel.edytor.odpowiedz.toPlainText() == "Szkic pierwszego klienta"
    p.zamknij_karte(p.karty.indexOf(first.panel))
    p.otworz_karte(first.rozmowa)
    dokonc(jobs)
    reopened = p.otwarte_karty[first.rozmowa.id]
    assert reopened.panel.edytor.odpowiedz.toPlainText() == "Szkic pierwszego klienta"
    assert second.panel.edytor.odpowiedz.toPlainText() == "Szkic drugiego klienta"


def test_komplet_danych_zamowienia_i_wszystkie_produkty(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    row = p.lista.item(0).data(Qt.ItemDataRole.UserRole)
    uc.powiaz(account[0], row, api.row.id)
    api.row = replace(
        api.row,
        email="test@example.invalid",
        telefon="000000000",
        adres_dostawy="Adres testowy",
        pozycje=api.row.pozycje * 6,
    )
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = p.otwarte_karty[row.id]
    assert card.widok.dane._pola["email"].text() == "test@example.invalid"
    assert card.widok.dane._pola["telefon"].text() == "000000000"
    assert card.widok.dane._pola["adres_dostawy"].text() == "Adres testowy"
    assert card.widok.dane.produkty.count() == len(api.row.pozycje)
    assert not card.panel.klient.karta_zamowienia.isVisible()


def test_zmiana_konta_zamyka_karty_i_czysci_szkice(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    card.panel.edytor.odpowiedz.setPlainText("Poufny szkic")
    account[0] = replace(account[0], token="inna-sesja")
    p.polaczenie()
    assert not p.otwarte_karty and p.karty.count() == 1
    assert not p._robocze and p.lista.count() == 0


def test_zamknieta_karta_odrzuca_spoznione_wiadomosci(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    card = next(iter(p.otwarte_karty.values()))
    callbacks = list(jobs)
    jobs.clear()
    p.zamknij_karte(p.karty.indexOf(card.panel))
    for fn, ok, error in callbacks:
        value = fn()
        ok(value)
        error("HTTP", "Spóźniona odpowiedź")
    assert not p.otwarte_karty and p.karty.count() == 1


def test_otwarcie_pobiera_zamowienie_i_zapamietuje_powiazanie(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    assert card.widok.dane._pola["numer"].text() == api.row.id
    assert len(uc.lista(account[0], card.rozmowa)) > 0
    assert card.panel.klient.odlacz_zamowienie.isEnabled()
    assert card.panel.klient.podglad_zamowienia.isEnabled()


def test_blad_listy_umozliwia_ponowienie_pierwszej_strony(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    zakoncz(jobs)  # Wiadomości.
    zakoncz(jobs)  # Lista lokalnych powiązań; planuje odczyt Allegro.
    zakoncz(jobs)  # Szczegóły zapamiętanego zamówienia.
    fn, ok, error = jobs.pop(0)
    error("HTTP", "Błąd testowy")
    card = next(iter(p.otwarte_karty.values()))
    assert card.widok.dane.wiecej.isVisible()
    assert "ponownie" in card.widok.dane.wiecej.text()
    card.widok.dane.wiecej.click()
    dokonc(jobs)
    assert card.offset_zamowien == 0
    assert card.widok.dane._pola["numer"].text() == api.row.id
    assert not card.widok.dane.wiecej.isVisible()


def test_odczyt_zamowien_zamknietej_karty_nie_nadpisuje_nowej(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    zakoncz(jobs)
    zakoncz(jobs)
    zakoncz(jobs)
    fn, ok, error = jobs.pop(0)
    card = next(iter(p.otwarte_karty.values()))
    p.zamknij_karte(p.karty.indexOf(card.panel))
    p.otworz_karte(card.rozmowa)
    ok(fn())
    error("HTTP", "Stary błąd")
    dokonc(jobs)
    fresh = p.otwarte_karty[card.rozmowa.id]
    assert fresh is not card
    assert fresh.widok.dane._pola["numer"].text() == api.row.id


def test_kolejna_strona_i_wybor_zamowienia_klienta(qtbot, tmp_path):
    from uuid import UUID

    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    orders = tuple(replace(api.row, id=str(UUID(int=i))) for i in range(1, 23))
    calls = []

    def lista(s, login, offset):
        calls.append(offset)
        return StronaZamowien(orders[offset : offset + 20], len(orders))

    api.zamowienia_klienta = lista
    api.szczegoly_zamowienia = lambda s, ident: next(o for o in orders if o.id == ident)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    combo = card.panel.klient.powiazane_lista
    assert combo.count() == 20 and card.widok.dane.wiecej.isVisible()
    card.widok.dane.wiecej.click()
    dokonc(jobs)
    assert combo.count() == 22 and calls == [0, 0, 20]
    assert not card.widok.dane.wiecej.isVisible()
    combo.setCurrentIndex(21)
    dokonc(jobs)
    assert card.widok.dane._pola["numer"].text() == orders[21].id
    assert len(uc.lista(account[0], card.rozmowa)) > 0
    assert card.panel.klient.odlacz_zamowienie.isEnabled()
