from dataclasses import replace

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QLabel

from tests.gui.test_karty_klientow_wiadomosci import dokonc, otworz_karte, skrzynka
from vexlab.gui.produkty_karty_zamowienia import suma_pozycji
from vexlab.przypadki_uzycia.zamowienia_allegro import StronaZamowien


@pytest.mark.parametrize(
    "price,qty,total",
    [
        ("10.50 PLN", 3, "31.50 PLN"),
        ("42965.00 HUF", 1, "42965.00 HUF"),
        ("0.001 EUR", 7, "0.007 EUR"),
        ("nieznana", 2, "—"),
        ("10 PLN", 0, "—"),
        ("1e999999999 PLN", 2, "—"),
    ],
)
def test_wartosc_pozycji_jest_precyzyjna_i_nie_zgaduje_ceny(price, qty, total):
    assert suma_pozycji(price, qty) == total


def test_dluga_nazwa_ma_pelny_podglad_i_produkty_maja_najwieksza_szerokosc(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    name = "Produkt o bardzo długiej nazwie " * 24
    item = replace(api.row.pozycje[0], nazwa=name)
    api.row = replace(api.row, pozycje=(item,), email="dlugi-adres-" * 8 + "@example.invalid")
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    data = card.widok.dane
    for _ in range(8):
        QApplication.processEvents()
    assert all(k.height() <= 80 for k in data.kpi.values())
    assert data.workspace.widget(1).width() > data.workspace.widget(0).width() * 2
    if data.workspace.count() == 3:
        assert data.workspace.widget(1).width() > data.workspace.widget(2).width() * 1.7
    widget = data.produkty.itemWidget(data.produkty.item(0))
    label = next(
        w for w in widget.findChildren(QLabel) if w.objectName() == "nazwaPozycjiZamowienia"
    )
    assert label.text() == name and name in label.toolTip()
    assert label.height() <= 40
    qtbot.mouseDClick(label, Qt.MouseButton.LeftButton)
    assert label.pelny_podglad.isVisible()
    label.pelny_podglad.close()
    assert label.geometry().bottom() < widget.height()
    assert data._pola["email"].width() > data.obszar.width() * 0.65
    assert data.karta_produktow.isVisible() and not jobs


def test_strzalki_korzystaja_z_tego_samego_wyboru_zamowienia(qtbot, tmp_path):
    from uuid import UUID

    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    orders = (api.row, replace(api.row, id=str(UUID(int=2))))
    api.zamowienia_klienta = lambda s, login, offset: StronaZamowien(orders, 2)
    api.szczegoly_zamowienia = lambda s, ident: next(o for o in orders if o.id == ident)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    data = card.widok.dane
    assert not data.poprzednie.isEnabled() and data.nastepne.isEnabled()
    data.nastepne.click()
    dokonc(jobs)
    assert data._pola["numer"].text() == orders[1].id
    assert data.poprzednie.isEnabled() and not data.nastepne.isEnabled()
    data.poprzednie.click()
    dokonc(jobs)
    assert data._pola["numer"].text() == orders[0].id


def test_mini_czat_pokazuje_trzy_wiadomosci_bez_pobierania_zasobow(qtbot, tmp_path):
    from vexlab.przypadki_uzycia.wiadomosci_allegro import WiadomoscAllegro

    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    data = card.widok.dane
    rows = tuple(
        WiadomoscAllegro(
            str(i),
            card.rozmowa.id,
            "Klient" if i % 2 else "Sklep",
            bool(i % 2),
            "2026-12-07T10:00:00Z",
            "SENT",
            f"Wiadomość numer {i}",
        )
        for i in range(5)
    )
    card.panel.tresc.ustaw(rows)
    assert len(data.podglad_rozmowy.pozycje) == 3
    assert "Wiadomość numer 0" in data.podglad_rozmowy.toPlainText()
    assert "Wiadomość numer 4" not in data.podglad_rozmowy.toPlainText()
    assert data.podglad_rozmowy.loadResource(2, "https://example.invalid/a.png") is None
    assert not jobs


def test_czyszczenie_czatu_usuwa_rowniez_dane_mini_podgladu(qtbot, tmp_path):
    from vexlab.przypadki_uzycia.wiadomosci_allegro import WiadomoscAllegro

    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    card.panel.tresc.ustaw(
        (
            WiadomoscAllegro(
                "m",
                card.rozmowa.id,
                "Klient",
                True,
                "2026-12-07T10:00:00Z",
                "SENT",
                "Treść poprzedniego odczytu",
            ),
        )
    )
    assert card.widok.dane.podglad_rozmowy.pozycje
    card.panel.tresc.clear()
    mini = card.widok.dane.podglad_rozmowy
    assert mini.pozycje == () and mini.toPlainText() == ""
    mini._renderuj()
    assert mini.toPlainText() == ""
