"""Odczyt postępu i odwracalny punkt roboczy aktywnego przygotowania w RAM."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from vexlab.gui.walidacja_paczki_ui import oznacz_oferte
from vexlab.przypadki_uzycia.nowe_szkice_allegro import UstawieniaSzkicu
from vexlab.przypadki_uzycia.paczki_ofert import OfertaPodglad
from vexlab.przypadki_uzycia.rabaty_paczki import RabatPozycji
from vexlab.przypadki_uzycia.ustawienia_sprzedazy_allegro import (
    UstawieniaSprzedazy,
    bledy_pol_ustawien,
)

if TYPE_CHECKING:
    from vexlab.gui.nowe_szkice_allegro import DialogNowychSzkicow


KROKI = (
    ("Paczka i produkty", "Sprawdź zakres, walutę i ustawienia lokalne."),
    ("Produkty Allegro", "Dobierz produkt z katalogu lub kategorię nowego produktu."),
    ("Parametry", "Uzupełnij wymagane pola, EAN i źródła wartości."),
    ("GPSR", "Wybierz producenta, osobę odpowiedzialną i bezpieczeństwo."),
    ("Dostawa i warunki", "Ustaw dostawę, czas wysyłki i warunki sprzedaży."),
    ("Ceny i VAT", "Sprawdź ceny, rabaty i opcjonalne ustawienia krajowe."),
    ("Podsumowanie", "Sprawdź plan i potwierdź wysyłkę osobną akcją."),
)


def postep(d: "DialogNowychSzkicow", rows: tuple[int, ...]) -> tuple[tuple[str, bool], ...]:
    """Opis stanu, nie druga walidacja dopuszczająca zapis do Allegro."""
    if not rows:
        return tuple(("Brak wybranego zakresu", False) for _ in KROKI)
    values = [d._ustawienia(i) for i in rows]
    plans = [d.plany[i] for i in rows if i < len(d.plany)]
    checked = len(plans) == len(rows) and not d._zmienione.intersection(rows)
    product = sum(bool(u.produkt or (u.nowy and u.kategoria)) for u in values)
    params = sum(bool(u.wartosci or u.zrodla) for u in values)
    gpsr = delivery = 0
    for u in values:
        if u.sprzedaz is None:
            continue
        errors = {key for key, _ in bledy_pol_ustawien(u.sprzedaz)}
        gpsr += not errors.intersection({"producent", "osoba", "bezpieczenstwo"})
        delivery += not errors.difference({"producent", "osoba", "bezpieczenstwo"})
    n = len(rows)
    ready = sum(d._mozna_wyslac(i) for i in rows)
    return (
        (
            f"{n} produktów • {d.waluta.currentData() or 'wybierz walutę'}",
            bool(d.waluta.currentData()),
        ),
        (f"Wybrano {product}/{n} • pozostałe: dobór przy sprawdzeniu", product == n),
        (
            "Sprawdzone w planie"
            if checked
            else f"Ustawiono pola dla {params}/{n} • do sprawdzenia",
            checked
            and all(
                any(
                    name == "Parametry" and tone == "zielony"
                    for name, _, tone in oznacz_oferte(p.oferta, p).kontrole
                )
                for p in plans
            ),
        ),
        (f"Uzupełniono {gpsr}/{n}", gpsr == n),
        (f"Uzupełniono {delivery}/{n}", delivery == n),
        ("Ceny z paczki • VAT i przelicznik opcjonalne", bool(d.waluta.currentData())),
        (
            f"Gotowe do szkicu: {ready}/{n}" if checked else "Wymaga końcowego sprawdzenia",
            checked and ready == n,
        ),
    )


@dataclass(frozen=True)
class PunktRoboczy:
    oferty: tuple[OfertaPodglad, ...]
    ustawienia: dict[int, UstawieniaSzkicu]
    ilosci: dict[int, int]
    reczne: frozenset[int]
    rabaty: dict[int, RabatPozycji]
    gpsr: dict[tuple[str, ...], UstawieniaSprzedazy]
    waluta: str
    ilosc: int
    producent: str
    lokalnie: bool
    automatycznie: bool
    kompletne: bool
    krok: int

    @classmethod
    def zapamietaj(cls, d: "DialogNowychSzkicow", krok: int) -> "PunktRoboczy":
        return cls(
            d.oferty,
            dict(d.ustawienia),
            dict(d.ilosci),
            frozenset(d._reczne_dopasowania),
            dict(d.rabaty.rabaty["allegro"]),
            dict(d._robocze_sprzedazy),
            str(d.waluta.currentData()),
            d.ilosc.value(),
            d.producent_lokalny.currentText(),
            d.zapis_lokalny.isChecked(),
            d.automatyczny_dobor.isChecked(),
            d.kompletny.isChecked(),
            krok,
        )

    def przywroc(self, d: "DialogNowychSzkicow") -> bool:
        if d.trwa or d.nieaktualny or len(d.oferty) != len(self.oferty):
            return False
        if d.kanaly is not None and d.kanaly.wyniki:
            return False
        if any(not d._edytowalny(i) for i in range(len(d.oferty))):
            return False
        d.oferty = self.oferty
        d.waluta.setCurrentIndex(d.waluta.findData(self.waluta))
        d.ilosc.setValue(self.ilosc)
        d.producent_lokalny.setEditText(self.producent)
        d.zapis_lokalny.setChecked(self.lokalnie)
        d.automatyczny_dobor.setChecked(self.automatycznie)
        d.kompletny.setChecked(self.kompletne)
        d.ustawienia = dict(self.ustawienia)
        d.ilosci = dict(self.ilosci)
        d._reczne_dopasowania = set(self.reczne)
        d.rabaty.rabaty["allegro"] = dict(self.rabaty)
        d._robocze_sprzedazy = dict(self.gpsr)
        d.uniewaznij()
        return True
