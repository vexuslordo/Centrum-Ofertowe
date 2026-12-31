"""Atomowy, wersjonowany zapis preferencji paczek, bez tokenów i danych klientów."""

import json
import os
import tempfile
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path

from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.domyslne_ofert import DomyslneOfert
from vexlab.przypadki_uzycia.przelicznik_cen_allegro import PrzelicznikCen
from vexlab.przypadki_uzycia.vat_allegro import StawkaVAT, UstawieniaVAT

LIMIT = 65536


class DomyslneOfertJSON:
    def __init__(self, katalog: Path) -> None:
        self.katalog = katalog

    def _plik(self, konto: str, srodowisko: str) -> Path:
        key = sha256(json.dumps([konto, srodowisko]).encode()).hexdigest()
        return self.katalog / (key + ".json")

    def odczytaj(self, konto: str, srodowisko: str) -> DomyslneOfert:
        plik = self._plik(konto, srodowisko)
        try:
            with plik.open("rb") as stream:
                data = stream.read(LIMIT + 1)
        except FileNotFoundError:
            return DomyslneOfert()
        except OSError as exc:
            raise BladAllegro("DOMYSLNE", "Nie można odczytać ustawień domyślnych.") from exc
        try:
            if len(data) > LIMIT:
                raise ValueError("Limit")
            value = json.loads(data)
            if (value["wersja"], value["konto"], value["srodowisko"]) != (1, konto, srodowisko):
                raise ValueError("Kontekst")
            item = value["ustawienia"]
            vat = item["vat"]
            if vat is not None:
                rates = vat["stawki"]
                if not isinstance(rates, list) or len(rates) > 32:
                    raise ValueError("Stawki")
                if any(
                    any(type(r[k]) is not str for k in ("kraj", "wartosc", "etykieta"))
                    for r in rates
                ) or any(type(vat[k]) is not str for k in ("przedmiot", "zwolnienie")):
                    raise ValueError("Format stawki")
                vat = UstawieniaVAT(
                    tuple(StawkaVAT(r["kraj"], r["wartosc"], r["etykieta"]) for r in rates),
                    vat["przedmiot"],
                    vat["zwolnienie"],
                )
            fx = item["przelicznik"]
            if fx is not None:
                if (
                    type(fx["regula"]) is not str
                    or not isinstance(fx["rynki"], list)
                    or any(type(x) is not str for x in fx["rynki"])
                    or (fx["konto"], fx["srodowisko"]) != (konto, srodowisko)
                ):
                    raise ValueError("Format reguły")
                fx = PrzelicznikCen(fx["regula"], tuple(fx["rynki"]), konto, srodowisko)
            return DomyslneOfert(item["ilosc"], vat, fx, item.get("waluta", ""))
        except (ValueError, KeyError, TypeError, UnicodeError) as exc:
            raise BladAllegro(
                "DOMYSLNE", "Nieprawidłowy zapis ustawień domyślnych. Popraw go w Ustawieniach."
            ) from exc

    def zapisz(self, konto: str, srodowisko: str, wartosc: DomyslneOfert) -> None:
        data = json.dumps(
            {"wersja": 1, "konto": konto, "srodowisko": srodowisko, "ustawienia": asdict(wartosc)},
            ensure_ascii=False,
        ).encode()
        if len(data) > LIMIT:
            raise BladAllegro("DOMYSLNE", "Zbyt duży zapis ustawień domyślnych.")
        temporary: Path | None = None
        try:
            self.katalog.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                dir=self.katalog, suffix=".tmp", delete=False
            ) as stream:
                temporary = Path(stream.name)
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self._plik(konto, srodowisko))
        except OSError as exc:
            raise BladAllegro(
                "DOMYSLNE", "Nie zapisano ustawień domyślnych. Poprzedni zapis zachowano."
            ) from exc
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
