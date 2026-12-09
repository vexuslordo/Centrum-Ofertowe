import json
from dataclasses import replace

from PySide6.QtCore import QPoint
from PySide6.QtWidgets import QFrame, QLabel

from tests.gui.test_dopasowanie_zamowienia_do_okna import pelne_okno, zdarzenia
from tests.gui.test_karty_klientow_wiadomosci import dokonc, otworz_karte, skrzynka
from tests.gui.test_zdjecia_karty_klienta import obraz
from vexlab.przypadki_uzycia.allegro import BladAllegro


def test_macierz_geometrii(qtbot, tmp_path):
    w, p, api, jobs = pelne_okno(qtbot, tmp_path)
    api.row = replace(
        api.row,
        dostawa="Dostawa testowa dłuższa nazwa " * 5,
        punkt_odbioru="Punkt odbioru\nUlica testowa 10\n00-001 Miasto\nPL",
        adres_dostawy="Klient testowy\nDruga ulica testowa 100\n00-002 Miasto\nPL",
    )
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    data = next(iter(p.otwarte_karty.values())).widok.dane
    failures = []
    checked = 0
    sizes = [(1920, h) for h in (1080, 1000, 960, 935, 920, 900, 880, 860, 840, 820, 800, 780, 768)]
    sizes += list(reversed(sizes)) + [(1719, 935), (1536, 864), (1366, 768)]
    for width, height in sizes:
        w.resize(width, height)
        zdarzenia()
        checked += 1
        for f in data.workspace.findChildren(QFrame):
            if f.objectName() in ("sekcjaDanychKlienta", "glownaKartaProduktow") and f.isVisible():
                pos = f.mapTo(data.workspace, QPoint())
                if (
                    not f.parentWidget().rect().contains(f.geometry())
                    or pos.y() + f.height() > data.workspace.height()
                ):
                    failures.append(
                        {
                            "requested": [width, height],
                            "actual": [w.width(), w.height()],
                            "frame": f.objectName(),
                            "title": (
                                f.findChild(QLabel, "tytulDanychKlienta").text()
                                if f.findChild(QLabel, "tytulDanychKlienta")
                                else ""
                            ),
                            "geometry": [f.x(), f.y(), f.width(), f.height()],
                            "parent": [f.parentWidget().width(), f.parentWidget().height()],
                        }
                    )
    (tmp_path / "wyniki_geometrii.json").write_text(
        json.dumps({"checked": checked, "violations": failures}, indent=2)
    )
    print("Macierz:", checked, "rozmiarów; naruszenia:", len(failures), failures[:3])


def test_przejsciowy_blad_miniatury_i_odswiezenie(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)

    class Images:
        def __init__(self):
            self.calls = 0

        def miniatura(self, s, ident):
            self.calls += 1
            if self.calls == 1:
                raise BladAllegro("SIEC", "Syntetyczna awaria")
            return obraz()

    images = Images()
    uc.miniatury = images
    api.row = replace(api.row, pozycje=(replace(api.row.pozycje[0], oferta_id="123"),))
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    reader = card.widok.zdjecia
    reader.pobierz()
    dokonc(jobs)
    assert images.calls == 1 and reader.cache["123"] == b""
    card.widok.dane.refresh.click()
    dokonc(jobs)
    reader.pobierz()
    dokonc(jobs)
    assert images.calls == 1
    assert card.widok.dane.fotografie["123"][0].property("ofertaZdjecie") is None
    print("Potwierdzone: Odśwież nie ponawia zdjęcia po przejściowym błędzie; nadal jedna próba.")


def test_podglad_skrzynki_ignoruje_wykluczenie_otwartej_karty(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    uc.odlacz(account[0], card.rozmowa, api.row.id)
    card.panel._powiazania_klienta(card.rozmowa)
    dokonc(jobs)
    assert api.row.id in card.pomin
    assert uc.lista(account[0], card.rozmowa) == ()
    p.karty.setCurrentWidget(p.skrzynka)
    p.podglad_zamowien.wyczysc()
    p.podglad_zamowien.wybierz(card.rozmowa)
    dokonc(jobs)
    assert len(uc.lista(account[0], card.rozmowa)) == 1
    print(
        "Potwierdzone GUI: podgląd skrzynki przywraca odłączone zamówienie "
        "mimo pomin w nadal otwartej karcie."
    )
