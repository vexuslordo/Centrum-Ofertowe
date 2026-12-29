from dataclasses import replace

from PySide6.QtCore import QBuffer, QIODevice
from PySide6.QtGui import QImage

from vexlab.adaptery.podglad_zdjec import ObrazHTTPS
from vexlab.przypadki_uzycia.kontrola_zdjec_paczki import KontrolaZdjecPaczki
from vexlab.przypadki_uzycia.podglad_zdjec import PodgladZdjec


def test_kontrola_rzeczywiscie_dekoduje_bajty_a_nie_tylko_adres(seria_szkicow_fixture, qapp):
    _, api, _, request, _ = seria_szkicow_fixture
    image = QImage(8, 8, QImage.Format.Format_RGB32)
    image.fill(0x0000FF)
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    assert image.save(buffer, "PNG")
    png = bytes(buffer.data())

    class Transport:
        def odczytaj(self, url, limit):
            return b"<html>Not an image</html>" if "bad" in url else png

    plans = tuple(
        replace(p, oferta=replace(p.oferta, sekcje=(), zdjecia=(url,)))
        for p, url in zip(
            request.plany[:2],
            ("https://example.test/good.png", "https://example.test/bad.png"),
            strict=True,
        )
    )
    results = KontrolaZdjecPaczki(PodgladZdjec(ObrazHTTPS(Transport()))).sprawdz(
        plans, frozenset({0, 1}), lambda: False, lambda *a: None
    )
    assert results[0] == plans[0]
    assert "Zdjęcie 1:" in results[1].bledy[-1]
    assert "POST" not in api.calls
