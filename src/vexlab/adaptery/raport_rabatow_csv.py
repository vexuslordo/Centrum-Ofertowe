"""CSV cen i rabatów: pełny podgląd, BOM i zapis wyłącznie do nowego pliku."""

import csv
from pathlib import Path

from vexlab.adaptery.eksport_csv import _pole
from vexlab.przypadki_uzycia.raport_rabatow import RaportRabatow
from vexlab.przypadki_uzycia.raport_wysylki import WynikRaportu
from vexlab.rdzen.kontrakty import BladTechniczny


class RaportRabatowCSV:
    def zapisz(self, cel: Path, raport: RaportRabatow) -> WynikRaportu:
        created = False
        protected = 0
        try:
            with cel.open("x", encoding="utf-8-sig", newline="") as output:
                created = True
                writer = csv.writer(
                    output, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\r\n"
                )
                writer.writerow(
                    (
                        "Konto / sklep",
                        "Środowisko",
                        "Kanał",
                        "Rodzaj ceny",
                        "Zakres",
                        "Pozycja w paczce",
                        "SKU",
                        "Produkt",
                        "Cena bazowa",
                        "Rabat (%)",
                        "Cena po rabacie",
                        "Waluta",
                        "Status podglądu",
                        "Uwagi",
                    )
                )
                for w in raport.wiersze:
                    values = []
                    for raw in (
                        raport.konto,
                        raport.srodowisko,
                        raport.kanal,
                        raport.rodzaj_ceny,
                        raport.zakres,
                        str(w.pozycja),
                        w.sku,
                        w.produkt,
                        w.bazowa,
                        w.procent,
                        w.cena,
                        w.waluta,
                        w.status,
                        w.uwagi,
                    ):
                        value, changed = _pole(raw)
                        values.append(value)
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
                        "Nie zapisano raportu rabatów. Pozostał niekompletny plik docelowy."
                    ) from None
            raise BladTechniczny(
                "Nie zapisano raportu rabatów. Sprawdź miejsce i uprawnienia folderu."
            ) from None
        return WynikRaportu(len(raport.wiersze), protected)
