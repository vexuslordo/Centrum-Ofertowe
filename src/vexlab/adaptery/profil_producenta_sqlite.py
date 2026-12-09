"""Schemat 13: opcjonalny profil tego samego Producenta w tej samej transakcji."""

import hashlib
import sqlite3
from collections.abc import Callable
from datetime import UTC, datetime

from vexlab.rdzen.kontrakty import BladTechniczny

MIGRACJA_13 = (
    "CREATE TABLE profile_producentow (producent_id TEXT PRIMARY KEY NOT NULL "
    "REFERENCES producenci(id) ON DELETE CASCADE,kraj TEXT NOT NULL DEFAULT '' "
    "CHECK(length(kraj) IN (0,2)),email TEXT NOT NULL DEFAULT '' CHECK(length(email)<=254),"
    "telefon TEXT NOT NULL DEFAULT '' CHECK(length(telefon)<=40),"
    "logo BLOB NOT NULL DEFAULT X'' CHECK(typeof(logo)='blob' AND length(logo)<=131072),"
    "aktualizacja_utc TEXT NOT NULL DEFAULT '' CHECK(length(aktualizacja_utc)<=40))",
)


def suma_migracji_13() -> str:
    return hashlib.sha256("\n".join(MIGRACJA_13).encode()).hexdigest()


def migruj_profil(conn: sqlite3.Connection, kopia: Callable[[], None] | None) -> None:
    with conn:
        conn.execute("BEGIN IMMEDIATE")
        wersja = conn.execute("PRAGMA user_version").fetchone()[0]
        if wersja == 13:
            return
        if wersja != 12:
            raise BladTechniczny("Nie potwierdzono schematu przed dodaniem profilu producenta.")
        if kopia is not None:
            kopia()
        for sql in MIGRACJA_13:
            conn.execute(sql)
        conn.execute(
            "INSERT INTO migracje VALUES (13,?,?)",
            (suma_migracji_13(), datetime.now(UTC).isoformat()),
        )
        if conn.execute("PRAGMA foreign_key_check").fetchall():
            raise BladTechniczny("Niespójna baza po dodaniu profilu producenta.")
        conn.execute("PRAGMA user_version=13")
