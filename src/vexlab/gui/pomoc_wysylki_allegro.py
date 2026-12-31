"""Wskazówki do źródłowych wyników. Nie ustala gotowości i nie ponawia zapisu."""

import re
from dataclasses import dataclass

from vexlab.gui.wynik_wysylki_ui import powod_wstrzymania
from vexlab.przypadki_uzycia.nowe_szkice_allegro import USTAWIENIA_DO_SPRAWDZENIA, WynikTworzenia

AKCJE_BEZPOSREDNIE = frozenset(
    {"parametry", "gpsr", "dostawa", "warunki", "vat", "kategoria", "dane"}
)


def wskazowka_wyniku(stan: str, komunikat: str = "") -> str:
    if "inną wersję danych" in komunikat:
        return "Wybierz Sprawdź blokadę i ponów. Najpierw sprawdzimy poprzednie ID i konto Allegro."
    if stan == USTAWIENIA_DO_SPRAWDZENIA:
        return (
            "Oferta jest już utworzona. Sprawdź wskazane ustawienia w Allegro "
            "lub kliknij „Sprawdź wyniki wysyłki”. Nie twórz jej ponownie."
        )
    if stan in {"Wynik nieznany", "Wymaga sprawdzenia", "Przetwarzanie"}:
        return "Kliknij „Sprawdź wyniki wysyłki”. Nie twórz tej oferty ponownie."
    if stan == "Odrzucono" and "HTTP 429" in komunikat:
        return "Allegro ograniczyło liczbę żądań. Odczekaj przed kolejną wysyłką."
    if stan == "Odrzucono" and any(k in komunikat for k in ("HTTP 401", "HTTP 403")):
        return "Sprawdź połączenie i uprawnienia konta w Ustawienia → Integracje → Allegro."
    if stan == "Odrzucono" and "numer katalogowy" in komunikat.casefold():
        match = re.search(
            r"change the value to ['\"`]([^'\"`]{1,256})['\"`]", komunikat, re.IGNORECASE
        )
        wartosc = (" Wartość wskazana przez Allegro: " + match[1] + ".") if match else ""
        return (
            "Kliknij „Popraw wybrane…”. W parametrze Numer katalogowy części "
            "wybierz źródło ręczne i wpisz wartość wymaganą przez Allegro. "
            "SKU pozostaje osobnym kodem Twojej oferty." + wartosc
        )
    if stan in {"Do poprawy", "Odrzucono"}:
        return "Kliknij „Popraw wybrane…”, uzupełnij wskazane pola i kliknij „Sprawdź paczkę”."
    if stan == "Szkic do poprawy":
        return "Szkic jest już w Allegro. Uzupełnij wskazane dane w Allegro; nie twórz go ponownie."
    if stan == "Wstrzymano" and komunikat.startswith(
        "Nie wysłano: Błąd zapisu katalogu lokalnego:"
    ):
        return (
            "Popraw problem bazy albo odznacz zapis produktów w bazie lokalnej "
            "w Ustawieniach paczki i ponów wysyłkę."
        )
    if stan == "Wstrzymano":
        return "Sprawdź przyczynę zatrzymania i wynik poprzedniej oferty przed wznowieniem."
    if stan in {"Nie wysłano", "Nie sprawdzono", "Anulowano"}:
        return (
            "Kliknij „Sprawdź paczkę”, popraw ewentualne braki "
            "i wybierz „Utwórz zaznaczone szkice”."
        )
    return ""


@dataclass(frozen=True)
class PomocWysylki:
    tytul: str
    powod: str
    kroki: str
    akcja: str = ""
    przycisk: str = ""


def pomoc_wysylki(w: WynikTworzenia) -> PomocWysylki:
    """Wynik i ID mają pierwszeństwo przed słowami znalezionymi w komunikacie."""
    stan, powod = w.stan, w.komunikat
    if stan == "Opublikowane":
        return PomocWysylki(
            "Oferta jest opublikowana",
            powod,
            "Oferta jest aktywna na Allegro. Nie wysyłaj jej ponownie. "
            "Istniejącą ofertę znajdziesz po ID w zakładce Allegro.",
            "szczegoly",
            "Szczegóły wysyłki",
        )
    if stan in {"Utworzono szkic", "Szkic kompletny", "Szkic do poprawy"} and not w.ident:
        return PomocWysylki(
            "Brakuje potwierdzonego ID szkicu",
            powod,
            "Nie wysyłaj tej pozycji ponownie. Zachowaj raport i odszukaj szkic "
            "po SKU na koncie Allegro przed następną próbą.",
            "szczegoly",
            "Szczegóły wysyłki",
        )
    if w.odczytany_szkic:
        return PomocWysylki(
            "Szkic istnieje — porównaj dane",
            powod,
            "Otwórz szkic w Allegro po wskazanym ID i porównaj wymienione pola. "
            "Następnie kliknij Sprawdź wyniki wysyłki. Nie twórz tej oferty ponownie.",
            "wynik",
            "Sprawdź wyniki wysyłki",
        )
    if "inną wersję danych" in powod:
        return PomocWysylki(
            "Blokada poprzedniej próby",
            powod,
            wskazowka_wyniku(stan, powod),
            "blokada",
            "Sprawdź blokadę i ponów…",
        )
    if stan in {"Wynik nieznany", "Wymaga sprawdzenia", "Przetwarzanie"}:
        return PomocWysylki(
            "Nie wiadomo jeszcze, czy szkic został utworzony",
            powod,
            wskazowka_wyniku(stan, powod),
            "wynik",
            "Sprawdź wyniki wysyłki",
        )
    if stan in {"Utworzono szkic", "Szkic kompletny", "Szkic do poprawy"} and w.ident:
        return PomocWysylki(
            "Szkic zapisany"
            if stan != "Szkic do poprawy"
            else "Szkic zapisany — uzupełnij dane w Allegro",
            powod,
            "Allegro potwierdziło zapis szkicu. Możesz otworzyć jego podgląd. "
            "Nie wysyłaj tej pozycji ponownie; publikacja pozostaje osobną akcją.",
            "otworz",
            "Otwórz szkic",
        )
    if w.ident or stan in {
        "Utworzono szkic",
        "Szkic kompletny",
        "Szkic do poprawy",
        USTAWIENIA_DO_SPRAWDZENIA,
        "Już na Allegro",
    }:
        steps = (
            wskazowka_wyniku(stan, powod)
            if stan in {"Szkic do poprawy", USTAWIENIA_DO_SPRAWDZENIA}
            else ""
        ) or (
            "Szkic/oferta jest już w Allegro. Nie wysyłaj jej drugi raz. "
            "Otwórz zakładkę Allegro i odszukaj ją po ID lub SKU. Sprzedaż uruchomisz osobno."
        )
        return PomocWysylki(
            "Oferta jest już w Allegro", powod, steps, "szczegoly", "Szczegóły wysyłki"
        )
    if stan == "Gotowa do utworzenia":
        return PomocWysylki(
            "Gotowa do wysłania — jeszcze nie wysłano",
            powod,
            "1. Sprawdź dopasowany produkt i cenę.\n"
            "2. Kliknij „Utwórz szkic…”, przeczytaj podsumowanie i potwierdź wysyłkę.\n"
            "3. Zapis potwierdzi status „Utworzono szkic” lub „Szkic kompletny” oraz ID Allegro.",
            "utworz",
            "Utwórz szkic…",
        )
    if powod_wstrzymania(w) == "limit":
        return PomocWysylki(
            "Limit żądań Allegro",
            powod,
            "Odczekaj zgodnie z komunikatem Allegro. Nie ponawiaj wysyłki wielokrotnie. "
            "Przed kolejną próbą sprawdź raport i poprzedni wynik.",
            "szczegoly",
            "Szczegóły wysyłki",
        )
    if powod_wstrzymania(w) == "konto":
        return PomocWysylki(
            "Sprawdź dostęp do konta Allegro",
            powod,
            "Otwórz Ustawienia → Integracje → Allegro. Sprawdź połączenie i zgodę "
            "na zapis ofert. Po przywróceniu dostępu wróć do paczki i wybierz "
            "Sprawdź poprawione i wyślij pozostałe. Zapis wymaga potwierdzenia. "
            "Po rzeczywistej zmianie konta otwórz przygotowanie ponownie.",
            "polaczenie",
            "Sprawdź połączenie",
        )
    if stan in {"Do poprawy", "Odrzucono"} and "rodzaj sprzedaży" in powod.casefold():
        return PomocWysylki(
            "Uzupełnij rodzaj sprzedaży w ustawieniach VAT",
            powod,
            "Nie wybrano prawidłowej wartości pola „Rodzaj sprzedaży”. "
            "Otwórz „VAT według krajów” → „Rodzaj sprzedaży i zwolnienia” "
            "i wybierz rodzaj sprzedaży z listy Allegro dla tej kategorii. "
            "Sama stawka VAT (np. 23%) nie uzupełnia tego pola. "
            "Zapisz ustawienia i kliknij „Sprawdź paczkę”. "
            "Dla wielu ofert zaznacz produkty jednej kategorii i ustaw VAT wspólnie. "
            "Ta pozycja nie została wysłana.",
            "vat",
            "Uzupełnij rodzaj sprzedaży…",
        )
    if stan in {"Do poprawy", "Odrzucono"}:
        where = []
        text = powod.casefold()
        if any(k in text for k in ("gpsr", "dostaw", "delivery", "warunk", "responsible")):
            where.append("GPSR, dostawa i warunki: przycisk „GPSR, dostawa i warunki…”.")
        if any(k in text for k in ("parametr", "parameter", "numer katalogowy")):
            where.append(
                "Parametry produktu: „Popraw wybrane…” → „Parametry produktu…”. "
                "Wpisz wartość wymaganą w pełnym komunikacie Allegro."
            )
        if any(k in text for k in ("tytuł", "title", "cenę", "cena", "price", "ilość", "quantity")):
            where.append("Tytuł, cena lub ilość: „Edytuj dane…” albo „Popraw wybrane…”.")
        if any(k in text for k in ("ean", "gtin", "wybierz produkt", "produktu allegro")):
            where.append(
                "Dopasowanie: „Wybierz produkt Allegro…”. Sprawdź zgodność z Twoim produktem."
            )
        if any(k in text for k in ("zdję", "image", "opis", "description")):
            where.append(
                "Zdjęcia lub opis: popraw dane źródłowej oferty/paczki i wczytaj ją ponownie. "
                "Edycja tytułu i ceny nie zmienia zdjęć ani opisu."
            )
        if "vat" in text:
            where.append(
                "VAT: otwórz „VAT według krajów”, sprawdź kraje, stawki, "
                "rodzaj sprzedaży i ewentualne zwolnienie zgodnie z powodem powyżej."
            )
        steps = "\n".join(where)
        if "numer katalogowy" in text:
            steps = wskazowka_wyniku(stan, powod) + "\n" + steps
        steps = (steps + "\n" if steps else "") + (
            "Po poprawieniu danych kliknij „Sprawdź paczkę”. Dopiero po usunięciu braków "
            "wybierz „Wyślij poprawione szkice…” i potwierdź podsumowanie."
        )
        if not where:
            steps = (
                "Pełny powód znajduje się powyżej. " + wskazowka_wyniku(stan, powod) + "\n" + steps
            )
        groups = []
        for action, label, words in (
            (
                "parametry",
                "Popraw wskazany parametr…",
                ("parametr", "parameter", "numer katalogowy", "ean", "gtin"),
            ),
            ("gpsr", "Uzupełnij GPSR…", ("gpsr", "responsible", "bezpieczeństw")),
            ("dostawa", "Popraw dostawę…", ("dostaw", "delivery")),
            ("warunki", "Popraw warunki sprzedaży…", ("warunk", "zwrot", "reklamac", "gwaranc")),
            ("vat", "Popraw VAT…", ("vat",)),
            ("kategoria", "Wybierz kategorię…", ("kategori", "category")),
            (
                "dane",
                "Popraw dane oferty…",
                ("tytuł", "title", "cenę", "cena", "price", "ilość", "quantity"),
            ),
        ):
            if any(word in text for word in words):
                if action == "parametry" and not any(
                    marker in text
                    for marker in (
                        ":",
                        "numer katalogowy",
                        "parameter '",
                        'parameter "',
                        "ean",
                        "gtin",
                    )
                ):
                    groups.append(("popraw", "Popraw wybrane…"))
                    continue
                groups.append((action, label))
        action, label = groups[0] if len(groups) == 1 else ("popraw", "Popraw wybrane…")
        title = "Allegro odrzuciło szkic" if stan == "Odrzucono" else "Uzupełnij dane przed wysyłką"
        if action == "gpsr" and any(word in text for word in ("producent", "producer")):
            title = "Brakuje producenta GPSR"
        return PomocWysylki(title, powod, "Szkic nie został wysłany. " + steps, action, label)
    if stan == "Wstrzymano" and powod.startswith("Nie wysłano: Błąd zapisu katalogu lokalnego:"):
        return PomocWysylki(
            "Wysyłkę zatrzymał zapis lokalny",
            powod,
            "Tej pozycji nie wysłano do Allegro. Popraw wskazany problem bazy i ponów wysyłkę "
            "albo w Ustawieniach paczki odznacz „Zapisz produkty z paczki w bazie lokalnej”, "
            "jeśli chcesz wysłać bez zapisu produktów. Następnie wybierz wysyłkę i potwierdź "
            "podsumowanie. Istniejące produkty pozostaną. Pozycje z niepewnym wynikiem "
            "nadal wymagają sprawdzenia; nie twórz ich ponownie.",
            "zapis_lokalny",
            "Ustawienia zapisu lokalnego",
        )
    if stan == "Wstrzymano":
        return PomocWysylki(
            "Seria została wstrzymana",
            powod,
            "Sprawdź pełny powód oraz wynik poprzedniej pozycji. Jeśli poprzedni wynik jest "
            "nieznany, najpierw użyj „Sprawdź wyniki wysyłki”. "
            "Nie twórz ponownie niepewnych ofert.",
            "szczegoly",
            "Szczegóły wysyłki",
        )
    if stan in {"Nie sprawdzono", "Nie wysłano", "Anulowano"}:
        return PomocWysylki(
            "Ta pozycja nie została wysłana",
            powod or "Nie ma potwierdzonego zapisu w Allegro.",
            "1. Kliknij „Sprawdź paczkę”.\n2. Popraw wskazane braki i sprawdź ponownie.\n"
            "3. Przy statusie gotowości wybierz „Utwórz zaznaczone szkice…” i potwierdź wysyłkę.",
            "sprawdz",
            "Sprawdź paczkę",
        )
    return PomocWysylki(
        stan or "Wybierz ofertę",
        powod,
        "Przeczytaj pełny komunikat. Jeśli wynik zapisu nie jest pewny, sprawdź wyniki "
        "wysyłki przed kolejną próbą.",
        "szczegoly",
        "Szczegóły wysyłki",
    )
