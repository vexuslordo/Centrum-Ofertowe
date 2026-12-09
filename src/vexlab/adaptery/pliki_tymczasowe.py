"""Sprzątanie wtórne nie zmienia wyniku właściwej operacji zapisu."""

import logging
from pathlib import Path


def usun_pozostaly_plik(plik: Path | None) -> None:
    if plik is None:
        return
    try:
        plik.unlink(missing_ok=True)
    except OSError:
        logging.getLogger(__name__).warning(
            "Nie usunięto pliku tymczasowego. Sprawdź dostęp do katalogu danych."
        )
