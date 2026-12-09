from dataclasses import replace

from PySide6.QtCore import QBuffer, QIODevice
from PySide6.QtGui import QColor, QImage

from tests.gui.test_karty_klientow_wiadomosci import dokonc, otworz_karte, skrzynka


def obraz():
    image = QImage(90, 60, QImage.Format.Format_RGB32)
    image.fill(QColor("#22C55E"))
    buf = QBuffer()
    buf.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buf, "PNG")
    return bytes(buf.data())


class Miniatury:
    def __init__(self):
        self.ids = []

    def miniatura(self, session, ident):
        self.ids.append(ident)
        return obraz() if ident != "brak" else b""


def test_fotografia_pochodzi_z_oferty_i_korzysta_z_pamieci(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    images = Miniatury()
    uc.miniatury = images
    api.row = replace(api.row, pozycje=(replace(api.row.pozycje[0], oferta_id="oferta-1"),))
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    reader = card.widok.zdjecia
    qtbot.waitUntil(lambda: card.widok.dane.produkty.viewport().isVisible())
    reader.pobierz()
    assert jobs
    dokonc(jobs)
    label = card.widok.dane.fotografie["oferta-1"][0]
    assert images.ids == ["oferta-1"]
    assert label.accessibleName() == "Zdjęcie produktu z oferty Allegro"
    assert label.pixmap().toImage().pixelColor(20, 20) == QColor("#22C55E")
    reader.pobierz()
    assert not jobs and images.ids == ["oferta-1"]
    card.widok.dane.ustaw(api.row)
    reader.ustaw(api.row)
    reader.pobierz()
    assert card.widok.dane.fotografie["oferta-1"][0].property("ofertaZdjecie") == "oferta-1"
    assert not jobs


def test_spoznione_zdjecie_nie_trafia_do_innego_zamowienia(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    uc.miniatury = Miniatury()
    api.row = replace(api.row, pozycje=(replace(api.row.pozycje[0], oferta_id="stara"),))
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    reader = card.widok.zdjecia
    reader.pobierz()
    assert jobs
    new = replace(api.row, pozycje=(replace(api.row.pozycje[0], oferta_id="brak"),))
    card.widok.dane.ustaw(new)
    reader.ustaw(new)
    dokonc(jobs)
    label = card.widok.dane.fotografie["brak"][0]
    assert label.property("ofertaZdjecie") is None
    reader.pobierz()
    dokonc(jobs)
    assert label.property("ofertaZdjecie") is None
    reader.pobierz()
    assert not jobs
    reader.ustaw(None)
    reader.pobierz()
    assert not jobs


def test_wynik_poprzedniej_sesji_nie_wstawia_zdjecia(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    uc.miniatury = Miniatury()
    api.row = replace(api.row, pozycje=(replace(api.row.pozycje[0], oferta_id="oferta"),))
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    reader = card.widok.zdjecia
    reader.pobierz()
    read, done, _ = jobs.pop(0)
    value = read()
    account[0] = None
    done(value)
    assert card.widok.dane.fotografie["oferta"][0].property("ofertaZdjecie") is None
    assert not reader.cache
