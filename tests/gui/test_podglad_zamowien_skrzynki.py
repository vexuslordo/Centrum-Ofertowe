from dataclasses import replace
from uuid import UUID

from PySide6.QtCore import Qt

from tests.gui.test_karty_klientow_wiadomosci import dokonc, otworz_karte, skrzynka
from tests.gui.test_sprawy_allegro import zakoncz
from vexlab.przypadki_uzycia.zamowienia_allegro import StronaZamowien


def test_wybor_pokazuje_podglad_a_przycisk_otwiera_karte(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    p.lista.setCurrentRow(0)
    dokonc(jobs)
    preview = p.podglad_zamowien
    row = p.lista.currentItem().data(Qt.ItemDataRole.UserRole)
    assert p.karty.currentWidget() is p.skrzynka and p.karty.count() == 1
    assert preview.karta.isVisible() and preview.karta.kwota.text() == api.row.kwota
    assert preview.karta.rozwin.isChecked()
    assert "zapisane" in preview.stan.text()
    assert len(uc.lista(account[0], row)) == 1
    preview.otworz_przycisk.click()
    dokonc(jobs)
    assert p.karty.currentWidget() is p.otwarte_karty[row.id].panel
    assert p.otwarte_karty[row.id].widok.dane._pola["numer"].text() == api.row.id


def test_spozniony_podglad_nie_pokazuje_danych_poprzedniego_klienta(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    p.lista.setCurrentRow(0)
    old = jobs.pop(0)
    p.lista.setCurrentRow(1)
    zakoncz(jobs)
    old[1](old[0]())
    preview = p.podglad_zamowien
    assert "drugi" in preview.tytul.text()
    assert preview.karta.isHidden() and preview.lista.count() == 0
    assert "Brak zamówień" in preview.stan.text()
    assert not p.otwarte_karty


def test_zmiana_sesji_czysci_podglad_i_odrzuca_odczyt(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    p.lista.setCurrentRow(0)
    fn, ok, error = jobs.pop(0)
    value = fn()
    account[0] = replace(account[0], token="inna-sesja")
    p.polaczenie()
    ok(value)
    error("HTTP", "Stary błąd")
    assert p.podglad_zamowien.karta.isHidden()
    assert p.podglad_zamowien.lista.count() == 0
    assert not p.podglad_zamowien.otworz_przycisk.isEnabled()


def test_blad_dopasowania_ma_ponowienie(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    p.lista.setCurrentRow(0)
    fn, ok, error = jobs.pop(0)
    error("HTTP", "Błąd testowy")
    preview = p.podglad_zamowien
    assert preview.ponow.isVisible() and "Błąd testowy" in preview.stan.text()
    assert preview.karta.isHidden()
    preview.ponow.click()
    dokonc(jobs)
    assert preview.ponow.isHidden() and preview.karta.isVisible()


def test_wiele_zamowien_otwiera_wlasnie_wybrane(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    orders = tuple(replace(api.row, id=str(UUID(int=i))) for i in range(1, 23))
    api.zamowienia_klienta = lambda s, login, offset: StronaZamowien(
        orders[offset : offset + 20], len(orders)
    )
    api.szczegoly_zamowienia = lambda s, ident: next(r for r in orders if r.id == ident)
    p.lista.setCurrentRow(0)
    dokonc(jobs)
    preview = p.podglad_zamowien
    assert preview.lista.count() == 20 and preview.wiecej.isVisible()
    preview.wiecej.click()
    dokonc(jobs)
    assert preview.lista.count() == 22 and not preview.wiecej.isVisible()
    preview.lista.setCurrentIndex(21)
    assert preview.karta.numer.toolTip() == orders[21].id
    preview.otworz_przycisk.click()
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    assert card.widok.dane._pola["numer"].text() == orders[21].id
    assert len(uc.lista(account[0], card.rozmowa)) == 22


def test_reczne_odlaczenie_nie_jest_natychmiast_cofane_przez_auto(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    assert card.panel.klient.odlacz_zamowienie.isEnabled()
    card.panel.klient.odlacz_zamowienie.click()
    dokonc(jobs)
    assert uc.lista(account[0], card.rozmowa) == ()
    assert not card.panel.klient.odlacz_zamowienie.isEnabled()


def test_podglad_wypelnia_dol_panelu_i_rosnie_z_oknem(qtbot, tmp_path):
    from PySide6.QtWidgets import QApplication

    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    api.row = replace(api.row, dostawa="Dostawa testowa\nPunkt odbioru\nAdres testowy\nMiasto")
    dialog.resize(1536, 1050)
    p.lista.setCurrentRow(0)
    dokonc(jobs)
    for _ in range(4):
        QApplication.processEvents()
    preview = p.podglad_zamowien
    card = preview.karta
    height = card.obszar.height()
    assert height > 320
    assert card.obszar.verticalScrollBar().maximum() == 0
    assert preview.otworz_przycisk.geometry().bottom() >= preview.height() - 24
    dialog.resize(1536, 1200)
    for _ in range(4):
        QApplication.processEvents()
    assert card.obszar.height() > height + 100
    assert not jobs
