"""Techniczny rejestr zapisów kanału, bez treści ofert i kluczy API."""

import json
import re
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from vexlab.przypadki_uzycia.prestashop import BladPresta
from vexlab.przypadki_uzycia.szkice_presta import ZapisPresta


class DziennikPrestaSQLite:
    def __init__(self, plik: Path):
        self.plik = plik

    @contextmanager
    def _polaczenie(self) -> Iterator[sqlite3.Connection]:
        try:
            self.plik.parent.mkdir(parents=True, exist_ok=True)
            conn = sqlite3.connect(self.plik, timeout=5)
            try:
                conn.execute("PRAGMA synchronous=FULL")
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS proby (klucz TEXT PRIMARY KEY, dane TEXT NOT NULL)"
                )
                with conn:
                    yield conn
            finally:
                conn.close()
        except (sqlite3.Error, OSError, ValueError, TypeError):
            raise BladPresta(
                "REJESTR", "Nie można odczytać lub zapisać rejestru PrestaShop. Zapis wstrzymany."
            ) from None

    @staticmethod
    def _sprawdz(key: str) -> None:
        if not re.fullmatch(r"[0-9a-f]{64}", key):
            raise BladPresta("REJESTR", "Nieprawidłowy identyfikator rejestru PrestaShop.")

    def odczytaj(self, klucz: str) -> ZapisPresta | None:
        self._sprawdz(klucz)
        with self._polaczenie() as conn:
            row = conn.execute("SELECT dane FROM proby WHERE klucz=?", (klucz,)).fetchone()
        if row is None:
            return None
        try:
            if len(row[0]) > 8192:
                raise ValueError()
            data = json.loads(row[0])
            if not isinstance(data, dict) or set(data) != {
                "odcisk",
                "ident",
                "etapy",
                "pending",
                "obrazy",
            }:
                raise ValueError()
            z = ZapisPresta(
                data["odcisk"],
                data["ident"],
                tuple(data["etapy"]),
                data["pending"],
                tuple((i, ident) for i, ident in data["obrazy"]),
            )
            if (
                not re.fullmatch(r"[0-9a-f]{64}", z.odcisk)
                or not re.fullmatch(r"(?:[1-9][0-9]{0,9})?", z.ident)
                or len(z.etapy) > 17
                or len(set(z.etapy)) != len(z.etapy)
                or len(z.obrazy) > 16
                or len({i for i, _ in z.obrazy}) != len(z.obrazy)
                or any(
                    type(i) is not int
                    or not 0 <= i < 16
                    or not re.fullmatch(r"[1-9][0-9]{0,9}", ident)
                    for i, ident in z.obrazy
                )
                or any(f"zdjecie:{i}" not in z.etapy for i, _ in z.obrazy)
                or (z.pending in {"gotowy", "produkt"} and bool(z.ident or z.etapy or z.obrazy))
                or (not z.ident and z.pending not in {"gotowy", "produkt"})
                or z.pending in z.etapy
                or z.pending
                not in {"", "gotowy", "produkt", "ilosc", *(f"zdjecie:{i}" for i in range(16))}
                or any(e not in {"ilosc", *(f"zdjecie:{i}" for i in range(16))} for e in z.etapy)
            ):
                raise ValueError()
            return z
        except (ValueError, KeyError, TypeError):
            raise BladPresta(
                "REJESTR", "Uszkodzony rejestr PrestaShop. Nie ponawiaj tworzenia produktu."
            ) from None

    @staticmethod
    def _json(z: ZapisPresta) -> str:
        return json.dumps(
            {
                "odcisk": z.odcisk,
                "ident": z.ident,
                "etapy": z.etapy,
                "pending": z.pending,
                "obrazy": z.obrazy,
            }
        )

    def rezerwuj(self, klucz: str, zapis: ZapisPresta) -> bool:
        self._sprawdz(klucz)
        with self._polaczenie() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO proby VALUES (?,?)", (klucz, self._json(zapis))
            )
            conn.commit()
            return cursor.rowcount == 1

    def porownaj_i_zapisz(self, klucz: str, stary: ZapisPresta, nowy: ZapisPresta) -> bool:
        self._sprawdz(klucz)
        with self._polaczenie() as conn:
            cursor = conn.execute(
                "UPDATE proby SET dane=? WHERE klucz=? AND dane=?",
                (self._json(nowy), klucz, self._json(stary)),
            )
            conn.commit()
            return cursor.rowcount == 1
