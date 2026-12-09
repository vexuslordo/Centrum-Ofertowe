"""Mała osobna baza identyfikatorów; bez kopii treści zamówień i rozmów."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from vexlab.przypadki_uzycia.powiazania_rozmow import KontekstRozmowy, PowiazanieZamowienia
from vexlab.rdzen.kontrakty import BladTechniczny


class PowiazaniaRozmowSQLite:
    def __init__(self, plik: Path):
        self.plik = plik

    @contextmanager
    def _conn(self) -> Iterator[sqlite3.Connection]:
        conn = None
        try:
            self.plik.parent.mkdir(parents=True, exist_ok=True)
            conn = sqlite3.connect(self.plik, timeout=10)
            conn.execute("BEGIN IMMEDIATE")
            version = conn.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                if conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
                    raise BladTechniczny("Nieznany format bazy powiązań rozmów.")
                conn.execute(
                    "CREATE TABLE powiazania (srodowisko TEXT NOT NULL, konto TEXT NOT NULL, "
                    "watek TEXT NOT NULL, rozmowca TEXT NOT NULL, zamowienie TEXT NOT NULL, "
                    "kupujacy TEXT NOT NULL, "
                    "PRIMARY KEY(srodowisko,konto,watek,rozmowca,zamowienie))"
                )
                conn.execute("PRAGMA user_version=1")
            elif version != 1:
                raise BladTechniczny("Nieobsługiwana wersja bazy powiązań rozmów.")
            yield conn
            conn.commit()
        except (sqlite3.Error, OSError):
            raise BladTechniczny(
                "Nie można odczytać lub zapisać powiązań zamówień. Zachowano pozostałe dane."
            ) from None
        finally:
            if conn is not None:
                conn.close()

    @staticmethod
    def _klucz(k: KontekstRozmowy) -> tuple[str, str, str, str]:
        return k.srodowisko, k.konto, k.watek, k.rozmowca

    def lista(self, k: KontekstRozmowy) -> tuple[PowiazanieZamowienia, ...]:
        if not self.plik.exists():
            return ()
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT zamowienie,kupujacy FROM powiazania "
                "WHERE srodowisko=? AND konto=? AND watek=? AND rozmowca=? ORDER BY zamowienie",
                self._klucz(k),
            ).fetchall()
            return tuple(PowiazanieZamowienia(*r) for r in rows)

    def zapisz(self, k: KontekstRozmowy, p: PowiazanieZamowienia) -> None:
        self.zapisz_wiele(k, (p,))

    def zapisz_wiele(self, k: KontekstRozmowy, rows: tuple[PowiazanieZamowienia, ...]) -> None:
        if not rows:
            return
        with self._conn() as conn:
            buyers = conn.execute(
                "SELECT DISTINCT kupujacy FROM powiazania "
                "WHERE srodowisko=? AND konto=? AND watek=? AND rozmowca=?",
                self._klucz(k),
            ).fetchall()
            identities = {r[0] for r in buyers} | {p.kupujacy for p in rows}
            if len(identities) != 1 or not all(identities):
                raise BladTechniczny("Powiązania dotyczą innego identyfikatora kupującego.")
            conn.executemany(
                "INSERT OR IGNORE INTO powiazania VALUES (?,?,?,?,?,?)",
                ((*self._klucz(k), p.zamowienie, p.kupujacy) for p in rows),
            )

    def usun(self, k: KontekstRozmowy, ident: str) -> None:
        if self.plik.exists():
            with self._conn() as conn:
                conn.execute(
                    "DELETE FROM powiazania "
                    "WHERE srodowisko=? AND konto=? AND watek=? AND rozmowca=? AND zamowienie=?",
                    (*self._klucz(k), ident),
                )
