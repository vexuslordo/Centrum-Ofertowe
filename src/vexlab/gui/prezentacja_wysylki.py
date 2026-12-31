"""Czytelne etapy i wyniki istniejącej wysyłki; bez zlecania operacji."""

from dataclasses import dataclass

from vexlab.przypadki_uzycia.nowe_szkice_allegro import USTAWIENIA_DO_SPRAWDZENIA, WynikTworzenia

STANY_POTWIERDZONE = frozenset(
    {"Utworzono szkic", "Szkic kompletny", "Szkic do poprawy", USTAWIENIA_DO_SPRAWDZENIA}
)
STANY_NIEPEWNE = frozenset({"Wynik nieznany", "Wymaga sprawdzenia", "Przetwarzanie"})
STANY_DO_SPRAWDZENIA = STANY_NIEPEWNE | {USTAWIENIA_DO_SPRAWDZENIA}


@dataclass(frozen=True)
class LicznikiWysylki:
    utworzone: int
    niepewne: int
    odrzucone: int
    niewyslane: int
    istniejace: int
    ustawienia: int
    uzupelnienia: int
    weryfikacja_tresci: int = 0

    @property
    def tekst(self) -> str:
        return (
            f"Utworzone: {self.utworzone} · Do sprawdzenia: {self.niepewne} · "
            f"Odrzucone: {self.odrzucone} · Niewysłane: {self.niewyslane} · "
            f"Już na Allegro: {self.istniejace}"
            + (f" · Ustawienia do sprawdzenia: {self.ustawienia}" if self.ustawienia else "")
            + (f" · Szkice do uzupełnienia: {self.uzupelnienia}" if self.uzupelnienia else "")
            + (
                f" · Treść/produkt do sprawdzenia: {self.weryfikacja_tresci}"
                if self.weryfikacja_tresci
                else ""
            )
        )


def licz_wyniki(wyniki: tuple[WynikTworzenia, ...]) -> LicznikiWysylki:
    utworzone = sum(
        (w.stan in STANY_POTWIERDZONE or w.odczytany_szkic) and bool(w.ident) for w in wyniki
    )
    istniejace = sum(w.stan in {"Już na Allegro", "Opublikowane"} for w in wyniki)
    odrzucone = sum(w.stan == "Odrzucono" for w in wyniki)
    niewyslane = sum(
        w.stan
        in {
            "Nie wysłano",
            "Nie sprawdzono",
            "Do poprawy",
            "Wstrzymano",
            "Anulowano",
            "Gotowa do utworzenia",
            "Pominięto",
        }
        for w in wyniki
    )
    niepewne = len(wyniki) - utworzone - istniejace - odrzucone - niewyslane
    ustawienia = sum(w.stan == USTAWIENIA_DO_SPRAWDZENIA and bool(w.ident) for w in wyniki)
    uzupelnienia = sum(w.stan == "Szkic do poprawy" and bool(w.ident) for w in wyniki)
    return LicznikiWysylki(
        utworzone,
        niepewne,
        odrzucone,
        niewyslane,
        istniejace,
        ustawienia,
        uzupelnienia,
        sum(w.odczytany_szkic and bool(w.ident) for w in wyniki),
    )


def opis_etapu(etap: str) -> tuple[str, str]:
    return {
        "PrestaShop · nieaktywne produkty": (
            "Tworzenie nieaktywnych produktów PrestaShop",
            "Sklep używa własnych ustawień oferty. Produkt pozostaje nieaktywny (active=0).",
        ),
        "Wysyłka do Allegro / PrestaShop": (
            "Wysyłka do wybranych kanałów",
            "Każdy kanał ma osobny wynik. Nie aktywujemy ofert do sprzedaży.",
        ),
        "Katalog lokalny": (
            "Zapis produktów lokalnych",
            "Zapis do Twojej bazy produktów, przed wysyłką do Allegro.",
        ),
        "Wysyłka szkiców Allegro": (
            "Tworzenie szkiców Allegro",
            "Powstają szkice INACTIVE. Oferty nie są publikowane do sprzedaży.",
        ),
        "Przelicznik cen": (
            "Ustawianie przelicznika cen",
            "Dodatkowy etap dla utworzonych szkiców. Nie tworzy ofert ponownie.",
        ),
        "Odczyt zaznaczonych wyników Allegro": (
            "Sprawdzanie zaznaczonych szkiców Allegro",
            "Tylko odczyt wybranych wyników. Nie tworzymy ofert ani nie zmieniamy cen.",
        ),
        "Sprawdzanie wyników": (
            "Potwierdzanie wyników Allegro",
            "Odczyt istniejących żądań i szkiców. Nie wysyła ofert ponownie.",
        ),
    }.get(etap, (etap, ""))


def licznik_etapu(etap: str, zakonczone: int, razem: int) -> str:
    jednostka = "reguł cenowych" if etap == "Przelicznik cen" else "przetworzonych pozycji"
    return f"{zakonczone} / {razem} {jednostka}"
