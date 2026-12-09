"""Jedna kopia załącznika w osobnej bibliotece; bez zmian katalogu produktów."""

import re
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID, uuid4

from vexlab.przypadki_uzycia.dokumenty_gpsr import (
    MAX_BIBLIOTEKA,
    MAX_PLIK,
    MAX_PRODUCENT,
    TYPY,
    DokumentGPSR,
    PlikGPSR,
)
from vexlab.rdzen.kontrakty import BladTechniczny


class DokumentyGPSRSQLite:
    def __init__(self, plik: Path):
        self.plik = plik

    @contextmanager
    def _conn(self) -> Iterator[sqlite3.Connection]:
        try:
            self.plik.parent.mkdir(parents=True, exist_ok=True)
            c = sqlite3.connect(self.plik, timeout=10)
            c.row_factory = sqlite3.Row
            try:
                c.execute("BEGIN IMMEDIATE")
                version = c.execute("PRAGMA user_version").fetchone()[0]
                if version == 0:
                    if c.execute("SELECT 1 FROM sqlite_master WHERE type='table'").fetchall():
                        raise BladTechniczny("Nieznana baza biblioteki GPSR. Nie zmieniono danych.")
                    c.execute(
                        "CREATE TABLE dokumenty (id TEXT PRIMARY KEY,producent TEXT NOT NULL,"
                        "nazwa TEXT NOT NULL,typ TEXT NOT NULL,plik TEXT NOT NULL,"
                        "format TEXT NOT NULL,"
                        "rozmiar INTEGER NOT NULL CHECK(rozmiar BETWEEN 1 AND 10485760),"
                        "sha256 TEXT NOT NULL,dodano_utc TEXT NOT NULL,"
                        "aktywny INTEGER NOT NULL CHECK(aktywny IN(0,1)),"
                        "dane BLOB NOT NULL CHECK(length(dane)=rozmiar),"
                        "UNIQUE(producent,sha256))"
                    )
                    c.execute("PRAGMA user_version=1")
                elif version != 1:
                    raise BladTechniczny("Nieobsługiwana wersja biblioteki GPSR.")
                c.commit()
                with c:
                    yield c
            finally:
                c.close()
        except (sqlite3.Error, OSError, ValueError, TypeError):
            raise BladTechniczny(
                "Nie można odczytać lub zapisać biblioteki GPSR. Zachowano katalog produktów."
            ) from None

    @staticmethod
    def _dto(r: sqlite3.Row) -> DokumentGPSR:
        try:
            d = DokumentGPSR(
                UUID(r["id"]),
                UUID(r["producent"]),
                r["nazwa"],
                r["typ"],
                r["plik"],
                r["format"],
                r["rozmiar"],
                r["sha256"],
                r["dodano_utc"],
                bool(r["aktywny"]),
            )
            if (
                d.format not in {"pdf", "png", "jpg"}
                or d.typ not in TYPY
                or not 0 < d.rozmiar <= MAX_PLIK
                or not re.fullmatch(r"[0-9a-f]{64}", d.sha256)
                or not 1 <= len(d.nazwa) <= 200
                or datetime.fromisoformat(d.dodano_utc).utcoffset() != timedelta(0)
            ):
                raise ValueError()
            return d
        except (ValueError, TypeError, KeyError):
            raise BladTechniczny(
                "Nieprawidłowe metadane dokumentu GPSR. Zachowaj kopię biblioteki."
            ) from None

    def lista(self, producent: UUID, archiwum: bool) -> tuple[DokumentGPSR, ...]:
        with self._conn() as c:
            rows = c.execute(
                "SELECT id,producent,nazwa,typ,plik,format,rozmiar,sha256,dodano_utc,aktywny "
                "FROM dokumenty WHERE producent=? AND (aktywny=1 OR ?=1) "
                "ORDER BY dodano_utc DESC,id",
                (str(producent), int(archiwum)),
            ).fetchall()
        return tuple(self._dto(r) for r in rows)

    def dodaj(self, producent: UUID, nazwa: str, typ: str, plik: PlikGPSR) -> DokumentGPSR:
        with self._conn() as c:
            c.execute("BEGIN IMMEDIATE")
            return self._dodaj(c, producent, nazwa, typ, plik, datetime.now(UTC).isoformat(), True)

    def _dodaj(
        self,
        c: sqlite3.Connection,
        producent: UUID,
        nazwa: str,
        typ: str,
        plik: PlikGPSR,
        dodano: str,
        aktywny: bool,
    ) -> DokumentGPSR:
        if not 0 < len(plik.dane) <= MAX_PLIK or plik.format not in {"pdf", "png", "jpg"}:
            raise BladTechniczny("Nieprawidłowy plik dokumentu GPSR.")
        old = c.execute(
            "SELECT * FROM dokumenty WHERE producent=? AND sha256=?",
            (str(producent), plik.sha256),
        ).fetchone()
        if old:
            return self._dto(old)
        size, count = c.execute(
            "SELECT COALESCE(SUM(rozmiar),0),COUNT(*) FROM dokumenty WHERE producent=?",
            (str(producent),),
        ).fetchone()
        total = c.execute("SELECT COALESCE(SUM(rozmiar),0) FROM dokumenty").fetchone()[0]
        if (
            size + len(plik.dane) > MAX_PRODUCENT
            or count >= 100
            or total + len(plik.dane) > MAX_BIBLIOTEKA
        ):
            raise BladTechniczny(
                "Limit biblioteki: 100 MiB / 100 plików producenta, 512 MiB łącznie (z archiwum)."
            )
        ident = uuid4()
        c.execute(
            "INSERT INTO dokumenty VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (
                str(ident),
                str(producent),
                nazwa,
                typ,
                plik.nazwa[:240],
                plik.format,
                len(plik.dane),
                plik.sha256,
                dodano,
                int(aktywny),
                plik.dane,
            ),
        )
        row = c.execute("SELECT * FROM dokumenty WHERE id=?", (str(ident),)).fetchone()
        return self._dto(row)

    def importuj(self, producent: UUID, dokumenty: tuple[tuple[DokumentGPSR, bytes], ...]) -> int:
        if len(dokumenty) > 100:
            raise BladTechniczny("Archiwum ma zbyt wiele dokumentów.")
        with self._conn() as c:
            c.execute("BEGIN IMMEDIATE")
            before = c.total_changes
            for doc, dane in dokumenty:
                plik = PlikGPSR(doc.plik, doc.format, dane)
                if len(dane) != doc.rozmiar or plik.sha256 != doc.sha256:
                    raise BladTechniczny("Nieprawidłowa suma dokumentu w planie importu.")
                self._dodaj(c, producent, doc.nazwa, doc.typ, plik, doc.dodano_utc, doc.aktywny)
            return c.total_changes - before

    def pobierz(self, producent: UUID, ident: UUID) -> tuple[DokumentGPSR, bytes]:
        with self._conn() as c:
            row = c.execute(
                "SELECT * FROM dokumenty WHERE producent=? AND id=?", (str(producent), str(ident))
            ).fetchone()
        if row is None:
            raise BladTechniczny("Nie znaleziono dokumentu tego producenta.")
        return self._dto(row), bytes(row["dane"])

    def aktywnosc(self, producent: UUID, ident: UUID, aktywny: bool) -> None:
        with self._conn() as c:
            if (
                c.execute(
                    "UPDATE dokumenty SET aktywny=? WHERE producent=? AND id=?",
                    (int(aktywny), str(producent), str(ident)),
                ).rowcount
                != 1
            ):
                raise BladTechniczny("Nie znaleziono dokumentu tego producenta.")

    def liczby(self) -> dict[UUID, int]:
        with self._conn() as c:
            rows = c.execute(
                "SELECT producent,COUNT(*) FROM dokumenty WHERE aktywny=1 GROUP BY producent"
            ).fetchall()
        try:
            return {UUID(r[0]): int(r[1]) for r in rows}
        except (ValueError, TypeError):
            raise BladTechniczny("Nieprawidłowy rejestr biblioteki GPSR.") from None
