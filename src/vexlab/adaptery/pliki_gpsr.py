"""Ograniczony import i jawny eksport oryginalnych załączników; bez sieci."""

import json
from dataclasses import asdict
from pathlib import Path
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile

from PySide6.QtCore import QBuffer, QByteArray, QIODevice
from PySide6.QtGui import QImageReader
from PySide6.QtPdf import QPdfDocument

from vexlab.przypadki_uzycia.dokumenty_gpsr import MAX_PLIK, DokumentGPSR, PlikGPSR
from vexlab.rdzen.kontrakty import BladTechniczny


class LokalnePlikiGPSR:
    def czytaj(self, path: Path) -> PlikGPSR:
        try:
            if not path.is_file():
                raise BladTechniczny("Wybierz zwykły plik PDF, PNG lub JPEG.")
            with path.open("rb") as f:
                data = f.read(MAX_PLIK + 1)
        except OSError:
            raise BladTechniczny("Nie można odczytać dokumentu GPSR.") from None
        return self.z_danych(path.name, data)

    def z_danych(self, nazwa: str, data: bytes) -> PlikGPSR:
        if not 0 < len(data) <= MAX_PLIK:
            raise BladTechniczny("Dokument może mieć maksymalnie 10 MiB.")
        fmt = (
            "pdf"
            if data.startswith(b"%PDF-")
            else "png"
            if data.startswith(b"\x89PNG\r\n\x1a\n")
            else "jpg"
            if data.startswith(b"\xff\xd8\xff")
            else ""
        )
        if not fmt:
            raise BladTechniczny("Obsługiwane są tylko PDF, PNG i JPEG.")
        buffer = QBuffer()
        buffer.setData(QByteArray(data))
        buffer.open(QIODevice.OpenModeFlag.ReadOnly)
        try:
            if fmt == "pdf":
                doc = QPdfDocument()
                try:
                    doc.load(buffer)
                    if doc.error() != QPdfDocument.Error.None_ or doc.pageCount() < 1:
                        raise BladTechniczny(
                            "Niepoprawny lub zaszyfrowany PDF. Wybierz dostępny dokument."
                        )
                finally:
                    doc.close()
            else:
                reader = QImageReader(buffer)
                size = reader.size()
                if (
                    not size.isValid()
                    or max(size.width(), size.height()) > 8192
                    or size.width() * size.height() > 16_000_000
                    or reader.imageCount() > 1
                ):
                    raise BladTechniczny("Wybierz pojedynczy obraz do 16 MP i 8192 px na bok.")
                if reader.read().isNull():
                    raise BladTechniczny("Niepoprawny obraz dokumentu.")
        finally:
            buffer.close()
        return PlikGPSR(nazwa, fmt, data)

    def eksportuj(self, path: Path, dokumenty: tuple[tuple[DokumentGPSR, bytes], ...]) -> None:
        created = False
        try:
            with path.open("xb") as output:
                created = True
                with ZipFile(output, "w", ZIP_DEFLATED) as z:
                    manifest = []
                    for doc, data in dokumenty:
                        name = f"dokument-{doc.id}.{doc.format}"
                        z.writestr(name, data)
                        manifest.append({**asdict(doc), "plik_w_archiwum": name})
                    z.writestr(
                        "manifest.json",
                        json.dumps(
                            {
                                "wersja": 1,
                                "uwaga": "Załączniki, bez potwierdzenia zgodności GPSR.",
                                "dokumenty": manifest,
                            },
                            ensure_ascii=False,
                            indent=2,
                            default=str,
                        ),
                    )
            with ZipFile(path) as z:
                if z.testzip() is not None:
                    raise BadZipFile()
        except (OSError, BadZipFile, RuntimeError):
            if created:
                path.unlink(missing_ok=True)
            raise BladTechniczny(
                "Nie zapisano archiwum GPSR. Wybierz nowy plik i sprawdź wolne miejsce."
            ) from None

    def czytaj_archiwum(self, path: Path) -> tuple[tuple[DokumentGPSR, bytes], ...]:
        from vexlab.adaptery.archiwum_gpsr import czytaj_archiwum

        return czytaj_archiwum(path, self.z_danych)

    def zapisz(self, path: Path, dane: bytes) -> None:
        created = False
        try:
            with path.open("xb") as output:
                created = True
                output.write(dane)
        except OSError:
            cleanup_failed = False
            if created:
                try:
                    path.unlink(missing_ok=True)
                except OSError:
                    cleanup_failed = True
            message = "Nie zapisano dokumentu. Wybierz nowy plik i sprawdź wolne miejsce."
            if cleanup_failed:
                message += " W miejscu docelowym może pozostać niepełny plik."
            raise BladTechniczny(message) from None
