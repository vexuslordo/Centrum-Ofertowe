import struct
import zlib

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QImage

from vexlab.adaptery.logo_producenta import LokalneLogoProducenta
from vexlab.rdzen.kontrakty import BladTechniczny


@pytest.mark.parametrize("ext", ["png", "jpg", "webp"])
def test_logo_jest_male_trwale_i_bez_metadanych(tmp_path, ext):
    p = tmp_path / ("logo." + ext)
    image = QImage(800, 400, QImage.Format.Format_ARGB32)
    image.fill(QColor("#3B82F6"))
    image.setText("Opis źródłowy", "nie kopiuj metadanych")
    assert image.save(str(p))
    source = p.read_bytes()
    result = LokalneLogoProducenta().przygotuj(p)
    assert result.startswith(b"\x89PNG\r\n\x1a\n") and len(result) <= 131072
    decoded = QImage.fromData(result, "PNG")
    assert decoded.width() == 256 and decoded.height() == 128
    assert not decoded.textKeys()
    assert p.read_bytes() == source


def test_przezroczystosc_i_male_logo_nie_sa_powiekszane(tmp_path):
    p = tmp_path / "logo.png"
    image = QImage(40, 20, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    assert image.save(str(p))
    result = QImage.fromData(LokalneLogoProducenta().przygotuj(p), "PNG")
    assert result.size() == image.size()
    assert result.pixelColor(0, 0).alpha() == 0


@pytest.mark.parametrize(
    "data",
    [
        b"invalid",
        b'<svg xmlns="http://www.w3.org/2000/svg"/>',
        b"GIF89a",
        b"x" * (8 * 1024 * 1024 + 1),
    ],
)
def test_nieprawidlowy_aktywny_lub_zbyt_duzy_plik_odrzucony(tmp_path, data):
    p = tmp_path / "logo.png"
    p.write_bytes(data)
    with pytest.raises(BladTechniczny):
        LokalneLogoProducenta().przygotuj(p)


def test_wielki_obraz_odrzucany_przed_dekodowaniem(tmp_path):
    p = tmp_path / "logo.png"
    ihdr = b"IHDR" + struct.pack(">IIBBBBB", 10000, 10000, 8, 6, 0, 0, 0)
    p.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + struct.pack(">I", 13)
        + ihdr
        + struct.pack(">I", zlib.crc32(ihdr))
        + b"\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    with pytest.raises(BladTechniczny):
        LokalneLogoProducenta().przygotuj(p)
