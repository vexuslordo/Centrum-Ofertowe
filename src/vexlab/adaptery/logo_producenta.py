"""Import wybranego pliku bez sieci; zachowujemy jedynie mały bezpieczny raster PNG."""

from pathlib import Path

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, Qt
from PySide6.QtGui import QImage, QImageReader, QPainter

from vexlab.domena.producent import MAX_LOGO
from vexlab.rdzen.kontrakty import BladTechniczny


class LokalneLogoProducenta:
    def przygotuj(self, plik: Path) -> bytes:
        try:
            with plik.open("rb") as f:
                dane = f.read(8 * 1024 * 1024 + 1)
        except OSError:
            raise BladTechniczny("Nie można odczytać wybranego pliku logo.") from None
        if len(dane) > 8 * 1024 * 1024:
            raise BladTechniczny("Logo źródłowe może mieć maksymalnie 8 MiB.")
        if not (
            dane.startswith(b"\x89PNG\r\n\x1a\n")
            or dane.startswith(b"\xff\xd8\xff")
            or (dane.startswith(b"RIFF") and dane[8:12] == b"WEBP")
        ):
            raise BladTechniczny("Wybierz pojedynczy obraz PNG, JPEG lub WebP.")
        source = QBuffer()
        source.setData(QByteArray(dane))
        source.open(QIODevice.OpenModeFlag.ReadOnly)
        try:
            reader = QImageReader(source)
            reader.setDecideFormatFromContent(True)
            reader.setAutoTransform(True)
            size = reader.size()
            if (
                bytes(reader.format().data()) not in {b"png", b"jpeg", b"webp"}
                or not size.isValid()
                or max(size.width(), size.height()) > 8192
                or size.width() * size.height() > 16_000_000
                or reader.imageCount() > 1
            ):
                raise BladTechniczny(
                    "Wybierz pojedynczy PNG, JPEG lub WebP do 16 megapikseli, bez animacji."
                )
            image = reader.read()
        finally:
            source.close()
        if image.isNull():
            raise BladTechniczny("Plik nie jest poprawnym obrazem logo.")
        for limit in (256, 192, 128):
            small = image.scaled(
                min(limit, image.width()),
                min(limit, image.height()),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            clean = QImage(small.size(), QImage.Format.Format_ARGB32)
            clean.fill(Qt.GlobalColor.transparent)
            painter = QPainter(clean)
            painter.drawImage(0, 0, small)
            painter.end()
            dest = QBuffer()
            dest.open(QIODevice.OpenModeFlag.WriteOnly)
            try:
                if not clean.save(dest, "PNG"):  # type: ignore[call-overload]
                    raise BladTechniczny("Nie można przygotować obrazu logo.")
                result = bytes(dest.data().data())
            finally:
                dest.close()
            if len(result) <= MAX_LOGO:
                return result
        raise BladTechniczny("Nie można zmniejszyć logo do 128 KiB.")
