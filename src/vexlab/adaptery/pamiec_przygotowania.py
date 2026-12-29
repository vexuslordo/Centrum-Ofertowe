"""Ograniczony, atomowy JSON ustawień roboczych; bez tokenów, pickle i planów API."""

import json
import os
import re
import tempfile
import types
from dataclasses import fields, is_dataclass
from pathlib import Path
from typing import Any, Union, cast, get_args, get_origin, get_type_hints

from vexlab.adaptery.pliki_tymczasowe import usun_pozostaly_plik
from vexlab.przypadki_uzycia.allegro import BladAllegro
from vexlab.przypadki_uzycia.wznowienie_paczki import StanPrzygotowania

LIMIT = 32 * 1024 * 1024


def _koduj(value: Any) -> Any:
    if is_dataclass(value):
        return {f.name: _koduj(getattr(value, f.name)) for f in fields(value)}
    if isinstance(value, dict):
        return [[_koduj(k), _koduj(v)] for k, v in value.items()]
    if isinstance(value, (tuple, frozenset)):
        return [_koduj(v) for v in value]
    if value is None or type(value) in {str, int, float, bool}:
        return value
    raise ValueError("Nieobsługiwane dane")


def _odkoduj(value: Any, typ: Any, depth: int = 0) -> Any:
    if depth > 40:
        raise ValueError("Zbyt złożony zapis")
    origin, args = get_origin(typ), get_args(typ)
    if origin in {Union, types.UnionType}:
        for candidate in args:
            try:
                return _odkoduj(value, candidate, depth + 1)
            except (ValueError, TypeError):
                pass
        raise ValueError("Niepoprawny typ")
    if is_dataclass(typ):
        hints = get_type_hints(typ)
        if not isinstance(value, dict) or set(value) != set(hints):
            raise ValueError("Niepoprawne pola")
        constructor = cast(Any, typ)
        return constructor(**{k: _odkoduj(v, hints[k], depth + 1) for k, v in value.items()})
    if origin in {tuple, frozenset}:
        if not isinstance(value, list):
            raise ValueError("Niepoprawna lista")
        if origin is frozenset or (len(args) == 2 and args[1] is Ellipsis):
            result = [_odkoduj(v, args[0], depth + 1) for v in value]
        else:
            if len(args) != len(value):
                raise ValueError("Niepoprawna para")
            result = [_odkoduj(v, t, depth + 1) for v, t in zip(value, args, strict=True)]
        return frozenset(result) if origin is frozenset else tuple(result)
    if origin is dict:
        if not isinstance(value, list):
            raise ValueError("Niepoprawny słownik")
        result_dict = {}
        for pair in value:
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError("Niepoprawna para")
            key = _odkoduj(pair[0], args[0], depth + 1)
            if key in result_dict:
                raise ValueError("Powtórzony klucz")
            result_dict[key] = _odkoduj(pair[1], args[1], depth + 1)
        return result_dict
    if typ is type(None) and value is None:
        return None
    if typ in {str, int, float, bool} and type(value) is typ:
        return value
    raise ValueError("Niepoprawny typ pola")


class PamiecPrzygotowaniaJSON:
    def __init__(self, katalog: Path) -> None:
        self.katalog = katalog

    def _plik(self, klucz: str) -> Path:
        if not re.fullmatch(r"[0-9a-f]{64}", klucz):
            raise BladAllegro("ROBOCZE", "Niepoprawny identyfikator zapisu roboczego.")
        return self.katalog / (klucz + ".json")

    def zapisz(self, klucz: str, stan: StanPrzygotowania) -> None:
        temp = None
        try:
            data = json.dumps({"wersja": 1, "stan": _koduj(stan)}, allow_nan=False).encode()
            if len(data) > LIMIT:
                raise ValueError("Limit")
            self.katalog.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=self.katalog, delete=False) as f:
                temp = Path(f.name)
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temp, self._plik(klucz))
            temp = None
        except (OSError, ValueError, TypeError):
            raise BladAllegro(
                "ROBOCZE", "Nie zapisano konfiguracji paczki. Poprzedni zapis zachowano."
            ) from None
        finally:
            usun_pozostaly_plik(temp)

    def odczytaj(self, klucz: str) -> StanPrzygotowania | None:
        try:
            plik = self._plik(klucz)
            if plik.is_symlink():
                raise ValueError("Dowiązanie")
            with plik.open("rb") as f:
                raw = f.read(LIMIT + 1)
            if len(raw) > LIMIT:
                raise ValueError("Limit")
            data = json.loads(raw)
            if (
                not isinstance(data, dict)
                or set(data) != {"wersja", "stan"}
                or type(data["wersja"]) is not int
                or data["wersja"] != 1
            ):
                raise ValueError("Wersja")
            return cast(StanPrzygotowania, _odkoduj(data["stan"], StanPrzygotowania))
        except FileNotFoundError:
            return None
        except (OSError, ValueError, TypeError, RecursionError):
            raise BladAllegro(
                "ROBOCZE",
                "Uszkodzony lub niedostępny zapis roboczy. Zachowaj plik; nie przywrócono danych.",
            ) from None
