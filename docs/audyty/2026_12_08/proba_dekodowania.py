from dataclasses import replace

from PySide6.QtGui import QPixmap

import vexlab.gui.zdjecia_karty_klienta as photos
from tests.gui.test_karty_klientow_wiadomosci import dokonc, otworz_karte, skrzynka
from tests.gui.test_zdjecia_karty_klienta import obraz


def test_ponowne_pokazanie_gotowej_miniatury_powtarza_dekodowanie(qtbot, tmp_path, monkeypatch):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    api.row = replace(api.row, pozycje=(replace(api.row.pozycje[0], oferta_id="probe"),))
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    reader = card.widok.zdjecia
    data = obraz()
    reader._pokaz("probe", data)
    calls = []

    class CountingPixmap(QPixmap):
        def loadFromData(self, *args, **kwargs):
            calls.append(1)
            return super().loadFromData(*args, **kwargs)

    monkeypatch.setattr(photos, "QPixmap", CountingPixmap)
    for _ in range(5):
        reader._pokaz("probe", data)
    assert len(calls) == 5
    print("Potwierdzone: pięć ponownych dekodowań obrazu już ustawionego w QLabel.")
