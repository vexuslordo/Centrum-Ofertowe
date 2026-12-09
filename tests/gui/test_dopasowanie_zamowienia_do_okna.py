from dataclasses import replace

from PySide6.QtCore import QPoint, QSettings, Qt
from PySide6.QtWidgets import QApplication, QFrame, QPushButton, QTabWidget, QWidget

from tests.gui.test_karty_klientow_wiadomosci import dokonc, otworz_karte, skrzynka
from vexlab.adaptery.cenniki_sqlite import CennikiSQLite
from vexlab.adaptery.czytnik_importu import CzytnikTabel
from vexlab.adaptery.eksport_csv import EksportCSV
from vexlab.adaptery.preferencje import PreferencjeQt
from vexlab.gui.design_system import zastosuj_motyw
from vexlab.gui.okno import OknoVexLab
from vexlab.przypadki_uzycia.eksport import EksportujKatalog
from vexlab.przypadki_uzycia.importowanie import ImportujProdukty
from vexlab.przypadki_uzycia.katalog import KatalogProduktow
from vexlab.przypadki_uzycia.powloka import Motyw, PowlokaAplikacji
from vexlab.przypadki_uzycia.producenci import RejestrProducentow
from vexlab.przypadki_uzycia.wiadomosci_allegro import WiadomoscAllegro


def pelne_okno(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    api.row = replace(
        api.row,
        email="bardzo-dlugi-adres-klienta-12345@example.invalid",
        klient="Klient testowy",
        telefon="+48 000 000 000",
        kraj="Polska",
        operator_platnosci="PAYU",
        platnosc="ONLINE",
        zaplacono=api.row.kwota,
        realizacja="PROCESSING",
        adres_dostawy="ulica testowa 123/4\n00-001 Miasto\nPolska",
        dostawa="Dostawa testowa — punkt odbioru z długą nazwą",
        punkt_odbioru="PUNKT-001",
    )
    repo = CennikiSQLite(tmp_path / "main.sqlite3")
    w = OknoVexLab(
        PowlokaAplikacji(
            PreferencjeQt(QSettings(str(tmp_path / "pref.ini"), QSettings.Format.IniFormat)),
            "test",
            "test",
        ),
        KatalogProduktow(repo, repo),
        RejestrProducentow(repo),
        EksportujKatalog(EksportCSV()),
        ImportujProdukty(CzytnikTabel(), repo, repo),
    )
    qtbot.addWidget(w, before_close_func=lambda _: qtbot.waitUntil(lambda: not w._zadania))
    tabs = QTabWidget()
    tabs.addTab(QWidget(), "Oferty")
    tabs.addTab(QWidget(), "Zamówienia")
    tabs.addTab(p, "Wiadomości")
    tabs.setCurrentWidget(p)
    w.strona_wiadomosci = p
    w.stos.addWidget(tabs)
    w.stos.setCurrentWidget(tabs)
    w.show()
    qtbot.waitUntil(lambda: not w._zadania)
    return w, p, api, jobs


def zdarzenia():
    for _ in range(10):
        QApplication.processEvents()


def test_wszystkie_sekcje_mieszcza_sie_w_pelnym_oknie(qtbot, qapp, tmp_path):
    w, p, api, jobs = pelne_okno(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    rows = tuple(
        WiadomoscAllegro(
            str(i),
            card.rozmowa.id,
            "Klient",
            True,
            "2026-12-07T10:00:00Z",
            "SENT",
            "Długa wiadomość klienta " * 100,
        )
        for i in range(3)
    )
    card.panel.tresc.ustaw(rows)
    for theme in (Motyw.CIEMNY, Motyw.JASNY):
        zastosuj_motyw(qapp, theme)
        for width, height in ((1366, 768), (1536, 864), (1920, 1080)):
            w.resize(width, height)
            zdarzenia()
            data = card.widok.dane
            assert w.width() <= width and w.height() <= height
            for frame in data.workspace.findChildren(QFrame):
                if (
                    frame.objectName() in {"sekcjaDanychKlienta", "glownaKartaProduktow"}
                    and frame.isVisible()
                ):
                    point = frame.mapTo(data.workspace, QPoint())
                    assert frame.parentWidget().rect().contains(frame.geometry())
                    assert point.y() >= 0
                    assert point.y() + frame.height() <= data.workspace.height()
            assert data.produkty.verticalScrollBar().maximum() == 0
            assert data.produkty.horizontalScrollBar().maximum() == 0
            assert data.wiadomosc.mapTo(w, QPoint()).y() + data.wiadomosc.height() < w.height()
            assert data._pola["wplacono"].isVisible()
            assert not jobs


def test_produkty_przewijaja_sie_tylko_wewnatrz_stalego_panelu(qtbot, tmp_path):
    w, p, api, jobs = pelne_okno(qtbot, tmp_path)
    item = api.row.pozycje[0]
    api.row = replace(api.row, pozycje=tuple(replace(item, sku=f"SKU-{i}") for i in range(12)))
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    data = next(iter(p.otwarte_karty.values())).widok.dane
    w.resize(1366, 768)
    zdarzenia()
    panel_height = data.karta_produktow.height()
    assert all(not data.produkty.item(i).isHidden() for i in range(12))
    assert data.produkty.verticalScrollBar().maximum() > 0
    data.produkty.scrollToBottom()
    zdarzenia()
    assert data.produkty.visualItemRect(data.produkty.item(11)).intersects(
        data.produkty.viewport().rect()
    )
    data.ustaw(replace(api.row, pozycje=(item,)))
    zdarzenia()
    assert data.karta_produktow.height() <= panel_height
    assert data.karta_produktow.height() <= 150
    assert data.produkty.verticalScrollBar().maximum() == 0
    assert data.produkty.horizontalScrollBar().maximum() == 0
    w.resize(1536, 864)
    data.ustaw(replace(api.row, pozycje=(item, replace(item, sku="DRUGI"))))
    zdarzenia()
    assert data.produkty.verticalScrollBar().maximum() == 0
    assert data.karta_produktow.height() <= 240
    assert not jobs


def test_pelny_tekst_jest_dostepny_z_klawiatury_i_kopiowany_bez_skrocenia(qtbot, tmp_path):
    w, p, api, jobs = pelne_okno(qtbot, tmp_path)
    email = "bardzo-dlugi-adres-" * 10 + "@example.invalid"
    api.row = replace(api.row, email=email)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    data = next(iter(p.otwarte_karty.values())).widok.dane
    field = data._pola["email"]
    field.setFocus()
    qtbot.keyClick(field, Qt.Key.Key_Return)
    popup = field.pelny_podglad
    assert popup.isVisible() and field.text() == email
    popup.findChildren(QPushButton)[0].click()
    assert QApplication.clipboard().text() == email
    popup.close()
    data.pelne_dane.click()
    assert data.szczegoly_dialog.isVisible()
    assert data._pola["numer"].text() == api.row.id
    data.szczegoly_dialog.close()


def test_dostawa_wykorzystuje_miejsce_i_pozwala_zmniejszyc_okno(qtbot, tmp_path):
    w, p, api, jobs = pelne_okno(qtbot, tmp_path)
    api.row = replace(
        api.row,
        dostawa="Allegro Wysyłka z Polski do Węgier — Automaty Paczkowe",
        punkt_odbioru="FoxPost Box hu1209\nGyulai út 35.\n5720 Sarkad\nHU",
        adres_dostawy="Klient testowy\nTáncsics tér 3/a\n5720 Sarkad\nHU",
        operator_platnosci="AF",
    )
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    data = next(iter(p.otwarte_karty.values())).widok.dane
    for width, height in ((1920, 1080), (1366, 768), (1920, 1080)):
        w.resize(width, height)
        zdarzenia()
        assert data.karta_dostawy.height() <= 320
        for frame in (data.karta_dostawy, data.karta_kupujacego):
            assert frame.parentWidget().rect().contains(frame.geometry())
        assert w.height() <= height
        assert data.logo_kuriera.accessibleName() == "Foxpost"
        assert data.logo_platnosci.accessibleName() == "Allegro Finance"
        assert data.karta_kupujacego.layout().contentsMargins().left() in (6, 10)
        assert not jobs


def test_wolny_srodek_pokazuje_wiadomosci_bez_pustych_wysokich_kart(qtbot, tmp_path):
    w, p, api, jobs = pelne_okno(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    data = card.widok.dane
    card.panel.tresc.ustaw(
        tuple(
            WiadomoscAllegro(
                str(i),
                card.rozmowa.id,
                "Klient testowy",
                True,
                "2026-12-08T10:00:00Z",
                "SENT",
                "Treść wiadomości testowej. " * 30,
            )
            for i in range(3)
        )
    )
    for width, height, columns in ((1920, 1080, 2), (1366, 768, 3), (1920, 1080, 2)):
        w.resize(width, height)
        zdarzenia()
        assert data.workspace.count() == columns
        assert data.karta_kupujacego.height() <= 175
        assert data.karta_dostawy.height() <= 320
        if columns == 2:
            items = [data.body.itemAt(i).widget() for i in range(data.body.count())]
            shown = [v for v in items if v is not None and v.isVisible()]
            for previous, following in zip(shown, shown[1:], strict=False):
                assert previous.geometry().bottom() < following.y()
            assert data.przestrzen.lower.isVisible()
            assert all(body.linie >= 2 for body in data.podglad_rozmowy._bodies)
        else:
            assert data.przestrzen.lower.isHidden()
        assert not jobs
