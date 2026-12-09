from dataclasses import replace

from PySide6.QtWidgets import QApplication

from tests.gui.test_karty_klientow_wiadomosci import dokonc, otworz_karte, skrzynka
from vexlab.gui.design_system import zastosuj_motyw
from vexlab.przypadki_uzycia.powloka import Motyw


def test_karta_ma_podsumowanie_trzy_kolumny_i_pelny_ident(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    data = card.widok.dane
    assert data.workspace.count() in (2, 3)
    assert len(data.kpi) == 4
    assert data.kpi["produkty"].liczba.text() == str(len(api.row.pozycje))
    assert data.kpi["kwota"].liczba.text() == api.row.kwota
    assert data.naglowek.toolTip() == api.row.id
    data.kopiuj.click()
    assert QApplication.clipboard().text() == api.row.id
    assert "Skopiowano" in data.status.text()
    for theme in (Motyw.JASNY, Motyw.CIEMNY):
        zastosuj_motyw(QApplication.instance(), theme)
        for width, height in ((1366, 768), (1536, 1024)):
            dialog.resize(width, height)
            QApplication.processEvents()
            assert dialog.height() <= height
            assert data.workspace.widget(0).geometry().right() < data.workspace.widget(1).x()
            if data.workspace.count() == 3:
                assert data.workspace.widget(1).geometry().right() < data.workspace.widget(2).x()
            assert data.workspace.height() >= 250
    assert not jobs


def test_karta_nie_uznaje_wyslanego_pobrania_za_oplacone(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    api.row = replace(api.row, platnosc="CASH_ON_DELIVERY", zaplacono="", realizacja="SENT")
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    data = card.widok.dane
    assert data.kpi["platnosc"].liczba.text() != "Opłacone"
    assert data.kpi["realizacja"].liczba.text() == "Wysłane"
    data.ustaw(None)
    assert all(tile.liczba.text() == "—" for tile in data.kpi.values())
    assert not data.kopiuj.isEnabled() and not data.naglowek.text().endswith(api.row.id[-16:])
    assert data.produkty.count() == 0


def test_rozmowa_ze_szkicem_otwiera_sie_z_podgladu_i_zamyka_z_karta(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    card.panel.tresc.setPlainText("Wiadomość klienta testowego")
    assert card.widok.dane.podglad_rozmowy.toPlainText() == "Wiadomość klienta testowego"
    card.widok.dane.czat.click()
    assert card.widok.rozmowa_dialog.isVisible()
    card.panel.edytor.odpowiedz.setPlainText("Oddzielny szkic")
    p.zamknij_karte(p.karty.indexOf(card.panel))
    assert not card.widok.rozmowa_dialog.isVisible()
    p.otworz_karte(card.rozmowa)
    dokonc(jobs)
    assert (
        p.otwarte_karty[card.rozmowa.id].panel.edytor.odpowiedz.toPlainText() == "Oddzielny szkic"
    )
