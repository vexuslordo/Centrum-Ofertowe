"""Podgląd rabatów cen roboczych: bez kumulacji i bez zapisu do kanałów."""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from vexlab.przypadki_uzycia.allegro import BladAllegro


@dataclass(frozen=True)
class CenaDoRabatu:
    wiersz: int
    sku: str
    tytul: str
    cena: str
    waluta: str
    precyzja: int = 2


@dataclass(frozen=True)
class RabatPozycji:
    wiersz: int
    sku: str
    waluta: str
    precyzja: int
    bazowa: str
    procent: str
    cena: str

    def pasuje(self, pozycja: CenaDoRabatu) -> bool:
        return (
            self.wiersz == pozycja.wiersz
            and self.sku == pozycja.sku
            and self.waluta == pozycja.waluta
            and self.precyzja == pozycja.precyzja
            and self.cena == pozycja.cena
        )


def przygotuj_rabaty(
    pozycje: tuple[CenaDoRabatu, ...],
    procent: str,
    poprzednie: tuple[RabatPozycji, ...] = (),
) -> tuple[RabatPozycji, ...]:
    if not pozycje or len({p.wiersz for p in pozycje}) != len(pozycje):
        raise BladAllegro("RABAT", "Wybierz niepusty zakres różnych produktów.")
    try:
        rate = Decimal(procent.replace(",", "."))
        if not rate.is_finite() or not 0 <= rate < 100:
            raise ValueError()
        if rate != rate.quantize(Decimal("0.01")):
            raise ValueError()
    except (InvalidOperation, ValueError):
        raise BladAllegro("RABAT", "Rabat musi wynosić od 0 do 99,99%.") from None
    old = {r.wiersz: r for r in poprzednie}
    wynik = []
    for p in pozycje:
        previous = old.get(p.wiersz)
        base = previous.bazowa if previous and previous.pasuje(p) else p.cena
        try:
            if p.precyzja not in (2, 6):
                raise ValueError()
            price = Decimal(base.replace(",", "."))
            if not price.is_finite() or not 0 < price <= Decimal("999999999"):
                raise ValueError()
            quantum = Decimal("0.01") if p.precyzja == 2 else Decimal("0.000001")
            after = (price * (1 - rate / 100)).quantize(quantum, rounding=ROUND_HALF_UP)
            if after <= 0:
                raise ValueError()
        except (InvalidOperation, ValueError):
            raise BladAllegro(
                "RABAT", f"{p.sku}: niepoprawna cena bazowa lub cena po rabacie jest zbyt niska."
            ) from None
        wynik.append(
            RabatPozycji(
                p.wiersz, p.sku, p.waluta, p.precyzja, base, format(rate, ".2f"), format(after, "f")
            )
        )
    return tuple(wynik)
