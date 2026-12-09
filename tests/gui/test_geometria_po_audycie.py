from dataclasses import replace

from PySide6.QtCore import QPoint
from PySide6.QtWidgets import QFrame, QLabel

from tests.gui.test_dopasowanie_zamowienia_do_okna import pelne_okno, zdarzenia
from tests.gui.test_karty_klientow_wiadomosci import dokonc, otworz_karte


def test_dostawa_miesci_sie_po_kolejnych_zmianach_rozmiaru(qtbot, tmp_path):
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
    sizes = [(1920, h) for h in (1080, 1000, 960, 935, 920, 900, 880, 860, 840, 820, 800, 780, 768)]
    sizes += list(reversed(sizes)) + [(1719, 935), (1536, 864), (1366, 768)]
    for width, height in sizes:
        w.resize(width, height)
        zdarzenia()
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
    assert not failures, failures
