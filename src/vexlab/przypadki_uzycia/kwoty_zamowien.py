"""Jednolity tekst kwot modelu odczytu; Decimal bez zmiany zasad sprzedaży."""

import re
from decimal import Decimal, localcontext

MAKS_PRECYZJA = 18
_WALUTA = re.compile(r"[A-Z]{3}")
_KWOTA = re.compile(r"([0-9]{1,9}(?:\.[0-9]{1,18})?) ([A-Z]{3})")


def tekst_kwoty(amount: str, currency: str) -> str:
    if not 0 < len(amount) <= 20 or _WALUTA.fullmatch(currency) is None:
        raise ValueError("Niepoprawna kwota lub waluta zamówienia.")
    value = Decimal(amount)
    if not value.is_finite() or not 0 <= value <= 999999999:
        raise ValueError("Niepoprawna kwota zamówienia.")
    exponent = value.as_tuple().exponent
    if not isinstance(exponent, int) or exponent < -MAKS_PRECYZJA:
        raise ValueError("Przekroczona precyzja kwoty zamówienia.")
    if value.is_zero():
        value = value.copy_abs()
        if exponent > 0:
            value = Decimal(0)
    return f"{value:f} {currency}"


def suma_pozycji(cena: str, ilosc: int) -> str:
    match = _KWOTA.fullmatch(cena)
    if match is None or type(ilosc) is not int or not 0 < ilosc <= 999999999:
        return "—"
    value = Decimal(match[1])
    if value > 999999999:
        return "—"
    with localcontext() as ctx:
        ctx.prec = 40
        return f"{value * ilosc:f} {match[2]}"
