"""Nowy CSV wyników: pełne pola, zgodny format i brak nadpisywania."""

import csv
from pathlib import Path

from vexlab.adaptery.eksport_csv import _pole
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia
from vexlab.przypadki_uzycia.raport_wysylki import KontekstRaportu, WynikRaportu
from vexlab.rdzen.kontrakty import BladTechniczny


class RaportWysylkiCSV:
    def zapisz(
        self, cel: Path, wyniki: tuple[WynikTworzenia, ...], kontekst: KontekstRaportu
    ) -> WynikRaportu:
        created = False
        protected = 0
        try:
            with cel.open("x", encoding="utf-8-sig", newline="") as output:
                created = True
                writer = csv.writer(
                    output, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\r\n"
                )
                writer.writerow(("Konto", "Środowisko", "SKU", "Wynik", "ID Allegro", "Informacja"))
                for w in wyniki:
                    values = []
                    for raw in (
                        kontekst.konto,
                        kontekst.srodowisko,
                        w.sku,
                        w.stan,
                        w.ident,
                        w.komunikat,
                    ):
                        text, changed = _pole(raw)
                        values.append(text)
                        protected += changed
                    writer.writerow(values)
        except FileExistsError:
            raise BladTechniczny(
                "Plik już istnieje. Wybierz nową nazwę — nie nadpisano danych."
            ) from None
        except (OSError, UnicodeError, csv.Error):
            if created:
                try:
                    cel.unlink(missing_ok=True)
                except OSError:
                    raise BladTechniczny(
                        "Eksport CSV nie powiódł się. Pozostał niekompletny plik docelowy."
                    ) from None
            raise BladTechniczny(
                "Nie zapisano raportu CSV. Sprawdź miejsce i uprawnienia folderu."
            ) from None
        return WynikRaportu(len(wyniki), protected)
