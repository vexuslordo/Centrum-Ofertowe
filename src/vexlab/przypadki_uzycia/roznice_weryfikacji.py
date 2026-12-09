"""Ograniczone podglądy różnic, niezależne od formatów transportu i GUI."""

import json
from dataclasses import dataclass


def podglad_wartosci(value: object) -> str:
    if value is None:
        return "(brak wartości)"
    text = json.dumps(value, ensure_ascii=False, sort_keys=True)
    text = text.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")
    return text if len(text) <= 200 else text[:200] + "… (podgląd skrócony)"


def porownanie(pole: str, wyslano: object, odczytano: object) -> str:
    return f"{pole}: wysłano {podglad_wartosci(wyslano)}; odczytano {podglad_wartosci(odczytano)}"


@dataclass(frozen=True)
class WeryfikacjaProduktu:
    roznice: tuple[str, ...] = ()

    def __bool__(self) -> bool:
        return not self.roznice
