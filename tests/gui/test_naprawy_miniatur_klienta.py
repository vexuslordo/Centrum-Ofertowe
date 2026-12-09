from dataclasses import replace

from PySide6.QtGui import QPixmap

from tests.gui.test_karty_klientow_wiadomosci import dokonc, otworz_karte, skrzynka
from tests.gui.test_zdjecia_karty_klienta import obraz
from vexlab.przypadki_uzycia.allegro import BladAllegro


def karta(qtbot, tmp_path, images):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    uc.miniatury = images
    api.row = replace(api.row, pozycje=(replace(api.row.pozycje[0], oferta_id="123"),))
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    return dialog, p, next(iter(p.otwarte_karty.values())), api, jobs


class Zrodlo:
    def __init__(self, *, awaria=False, brak=False):
        self.calls = 0
        self.awaria, self.brak = awaria, brak

    def miniatura(self, session, ident):
        self.calls += 1
        if self.awaria and self.calls == 1:
            raise BladAllegro("SIEC", "Syntetyczna awaria")
        return b"" if self.brak else obraz()


def test_odswiez_ponawia_przejsciowy_blad_bez_petli_odczytow(qtbot, tmp_path):
    images = Zrodlo(awaria=True)
    dialog, p, card, api, jobs = karta(qtbot, tmp_path, images)
    reader = card.widok.zdjecia
    reader.pobierz()
    dokonc(jobs)
    assert images.calls == 1 and "123" not in reader.cache
    for _ in range(5):
        reader.pobierz()
    assert not jobs
    card.widok.dane.refresh.click()
    dokonc(jobs)
    reader.pobierz()
    dokonc(jobs)
    assert images.calls == 2
    assert card.widok.dane.fotografie["123"][0].property("ofertaZdjecie") == "123"


def test_potwierdzony_brak_zdjecia_nie_wywoluje_petli(qtbot, tmp_path):
    images = Zrodlo(brak=True)
    dialog, p, card, api, jobs = karta(qtbot, tmp_path, images)
    reader = card.widok.zdjecia
    reader.pobierz()
    dokonc(jobs)
    for _ in range(5):
        reader.pobierz()
    assert images.calls == 1 and not jobs
    assert reader.cache["123"] == b""


def test_stary_blad_nie_blokuje_odswiezonego_zamowienia(qtbot, tmp_path):
    images = Zrodlo(awaria=True)
    dialog, p, card, api, jobs = karta(qtbot, tmp_path, images)
    reader = card.widok.zdjecia
    reader.pobierz()
    read, done, _ = jobs.pop(0)
    stale = read()
    card.widok.dane.refresh.click()
    dokonc(jobs)
    done(stale)
    reader.pobierz()
    dokonc(jobs)
    assert images.calls == 2
    assert card.widok.dane.fotografie["123"][0].property("ofertaZdjecie") == "123"


def test_gotowe_zdjecie_nie_jest_dekodowane_ponownie_az_do_zmiany_rozmiaru(
    qtbot, tmp_path, monkeypatch
):
    images = Zrodlo()
    dialog, p, card, api, jobs = karta(qtbot, tmp_path, images)
    reader = card.widok.zdjecia
    data = obraz()
    reader._pokaz("123", data)
    calls = []

    class LiczacyPixmap(QPixmap):
        def loadFromData(self, *args, **kwargs):
            calls.append(1)
            return super().loadFromData(*args, **kwargs)

    monkeypatch.setattr("vexlab.gui.zdjecia_karty_klienta.QPixmap", LiczacyPixmap)
    for _ in range(5):
        reader._pokaz("123", data)
    assert not calls
    label = card.widok.dane.fotografie["123"][0]
    label.setFixedSize(100, 100)
    reader._pokaz("123", data)
    assert len(calls) == 1
    assert label.pixmap().width() == round(100 * label.devicePixelRatioF())
    reader._pokaz("123", data)
    assert len(calls) == 1
