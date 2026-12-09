"""Wspólny limit pełnych automatycznych kopii jednej bazy."""

import logging
import re
import sqlite3
from contextlib import closing
from pathlib import Path

KATALOGI_KOPII = (
    "kopie_cennikow",
    "kopie_katalogu_uzytkownika",
    "kopie_szkicow",
    "kopie_importow",
    "kopie_cen",
    "kopie_importu_allegro",
    "kopie_zdjec_seryjnych",
    "kopie_migracji",
    "kopie_usuwania",
    "kopie_edycji_masowej",
    "kopie_zdjec",
)
_LOG = logging.getLogger(__name__)


def _zwykla_kopia(plik: Path) -> bool:
    if plik.is_symlink() or not plik.is_file() or plik.stat().st_nlink != 1:
        return False
    if any(Path(str(plik) + suffix).exists() for suffix in ("-journal", "-wal", "-shm")):
        return False
    with plik.open("rb") as stream:
        return stream.read(16) == b"SQLite format 3\x00"


def _sprawna(plik: Path) -> bool:
    try:
        with closing(
            sqlite3.connect(plik.as_uri() + "?mode=ro&immutable=1", uri=True, timeout=0)
        ) as conn:
            return conn.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
    except sqlite3.Error:
        return False


def ogranicz_kopie(baza: Path, nowa: Path) -> None:
    """Wywoływać wyłącznie po zamknięciu i integrity_check nowej kopii.

    Sprzątanie jest wtórne: błąd dostępu nigdy nie unieważnia poprawnej kopii.
    Nie otwiera aktywnej bazy ani nie usuwa plików obok niej.
    """
    try:
        _ogranicz(baza.absolute(), nowa.absolute())
    except (OSError, sqlite3.Error):
        _LOG.warning("Nie ograniczono automatycznych kopii. Sprawdź dostęp do folderów kopii.")


def _ogranicz(baza: Path, nowa: Path) -> None:
    wzor = re.compile(re.escape(baza.stem) + r"-schemat-\d+-[0-9a-f]{32}\.sqlite3")
    kandydaci = []
    for nazwa in KATALOGI_KOPII:
        folder = baza.parent / nazwa
        if folder.is_symlink() or folder.is_junction() or not folder.is_dir():
            continue
        for plik in folder.iterdir():
            if wzor.fullmatch(plik.name) and _zwykla_kopia(plik):
                kandydaci.append((plik.stat(), plik))
    if nowa not in {p for _, p in kandydaci}:
        return
    # Nowa, właśnie sprawdzona kopia zawsze pozostaje, również po zmianie zegara.
    zachowaj = {nowa}
    for _, plik in sorted(kandydaci, key=lambda x: (x[0].st_mtime_ns, x[1].name), reverse=True):
        if plik != nowa and _sprawna(plik):
            zachowaj.add(plik)
        if len(zachowaj) == 3:
            break
    if len(zachowaj) < 3:
        return
    for stat, plik in kandydaci:
        if plik in zachowaj:
            continue
        # Nie usuwaj pliku zmienionego/otwartego podczas sprawdzania innych kopii.
        if plik.stat() != stat or not _zwykla_kopia(plik):
            continue
        try:
            plik.unlink()
        except OSError:
            _LOG.warning("Nie usunięto starszej automatycznej kopii. Sprawdź uprawnienia.")
