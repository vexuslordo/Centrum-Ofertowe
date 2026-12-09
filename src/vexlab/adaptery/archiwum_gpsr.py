"""Ograniczony odczyt eksportu VexLab bez rozpakowywania ścieżek ZIP."""

import hashlib
import json
from collections.abc import Callable
from datetime import datetime, timedelta
from pathlib import Path
from uuid import UUID
from zipfile import BadZipFile, ZipFile
from zlib import error as ZlibError

from vexlab.przypadki_uzycia.dokumenty_gpsr import (
    MAX_PLIK,
    MAX_PRODUCENT,
    TYPY,
    DokumentGPSR,
    PlikGPSR,
)
from vexlab.rdzen.kontrakty import BladTechniczny


def czytaj_archiwum(
    path: Path, sprawdz: Callable[[str, bytes], PlikGPSR]
) -> tuple[tuple[DokumentGPSR, bytes], ...]:
    try:
        if not path.is_file() or path.stat().st_size > 110 * 1024 * 1024:
            raise ValueError()
        with ZipFile(path) as z:
            entries = z.infolist()
            names = [e.filename for e in entries]
            if (
                len(entries) > 101
                or len(set(names)) != len(names)
                or "manifest.json" not in names
                or sum(e.file_size for e in entries) > MAX_PRODUCENT + 256 * 1024
                or any(
                    e.flag_bits & 1 or (e.external_attr >> 16) & 0o170000 == 0o120000
                    for e in entries
                )
            ):
                raise ValueError()
            meta = z.getinfo("manifest.json")
            if meta.file_size > 256 * 1024:
                raise ValueError()
            manifest = json.loads(z.read(meta))
            if type(manifest["wersja"]) is not int or manifest["wersja"] != 1:
                raise ValueError()
            docs = manifest["dokumenty"]
            if not isinstance(docs, list) or not 1 <= len(docs) <= 100:
                raise ValueError()
            result = []
            expected = {"manifest.json"}
            sources: set[UUID] = set()
            hashes: set[str] = set()
            total = 0
            for row in docs:
                doc = DokumentGPSR(
                    UUID(row["id"]),
                    UUID(row["producent"]),
                    row["nazwa"],
                    row["typ"],
                    row["plik"],
                    row["format"],
                    row["rozmiar"],
                    row["sha256"],
                    row["dodano_utc"],
                    row["aktywny"],
                )
                if (
                    not isinstance(doc.nazwa, str)
                    or not 1 <= len(doc.nazwa.strip()) <= 200
                    or any(ord(c) < 32 for c in doc.nazwa)
                    or doc.typ not in TYPY
                    or doc.format not in {"pdf", "png", "jpg"}
                    or not isinstance(doc.plik, str)
                    or not 1 <= len(doc.plik) <= 240
                    or type(doc.rozmiar) is not int
                    or not 0 < doc.rozmiar <= MAX_PLIK
                    or type(doc.aktywny) is not bool
                    or datetime.fromisoformat(doc.dodano_utc).utcoffset() != timedelta(0)
                ):
                    raise ValueError()
                name = f"dokument-{doc.id}.{doc.format}"
                if row["plik_w_archiwum"] != name or name in expected:
                    raise ValueError()
                expected.add(name)
                sources.add(doc.producent)
                entry = z.getinfo(name)
                if entry.file_size != doc.rozmiar:
                    raise ValueError()
                total += entry.file_size
                if total > MAX_PRODUCENT:
                    raise ValueError()
                data = z.read(entry)
                if hashlib.sha256(data).hexdigest() != doc.sha256 or doc.sha256 in hashes:
                    raise ValueError()
                hashes.add(doc.sha256)
                if sprawdz(doc.plik, data).format != doc.format:
                    raise ValueError()
                result.append((doc, data))
            if expected != set(names) or len(sources) != 1:
                raise ValueError()
            return tuple(result)
    except (
        OSError,
        BadZipFile,
        RuntimeError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        EOFError,
        ZlibError,
    ):
        raise BladTechniczny(
            "Nie odczytano archiwum GPSR. Wybierz kompletny eksport ZIP VexLab "
            "z poprawnym manifestem, dokumentami i sumami SHA-256. Biblioteka bez zmian."
        ) from None
