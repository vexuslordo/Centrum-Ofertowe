# VexLab 0.100 — GPSR, dostawa i warunki

04.12.2026. Rzeczywista przebudowa okna według pierwszej referencji.

## Nowy układ

Nagłówek ma krótki opis, liczbę wybranych ofert i Pobierz dane ponownie.
Trzy kroki GPSR → Dostawa → Warunki sprzedaży zastępują widoczne zakładki.
Postęp wynika z rzeczywistych danych: 0, 1, 2 lub 3 uzupełnione grupy.
Po lewej są stany pól i informacja o danych z Allegro; po prawej karty formularza.
Na mniejszej szerokości pola producenta i osoby układają się jedno pod drugim,
a formularz przewija się wewnątrz okna. Stopka pozostaje dostępna.

Zgodnie z ostatnim poleceniem zielony kolor został usunięty z tego formularza.
Stan ukończenia zachowuje ✓ i niebieski akcent. Bieżący krok ma wyraźniejsze
podświetlenie. Pozostałe moduły programu zachowują swoje kolory.

## Praca z formularzem

1. Wskaż producenta GPSR i osobę odpowiedzialną lub świadomie Nie dotyczy.
2. Wczytaj własny szablon albo wpisz ostrzeżenia i instrukcje bezpieczeństwa.
3. Opcjonalne przyciski Ostrzeżenie/Instrukcja/Dzieci/Bateria/Chemikalia
   dodają fragment do dostosowania. Możesz go cofnąć. Licznik pokazuje limit
   5000 znaków; wstawka nie usuwa tekstu, jeśli zabraknie miejsca.
4. Dalej prowadzi przez dostawę i warunki. Brakujące pole jest wskazywane.
   Możesz również przełączać kroki lub wybrać pole w panelu po lewej.
5. Na końcu Zastosuj do N ofert zatwierdza ustawienia wybranego zestawu.

Komunikat kompletności dotyczy uzupełnienia formularza, nie certyfikacji GPSR.
Wszystkie dotychczasowe pola i walidacja pozostają. SKU, EAN, ceny i ilości
nie są nadpisywane przez ten formularz. Nie uruchamia wysyłki ofert.

## Zapis roboczy i szablony

Zapisz roboczo zachowuje wypełnienie dla tego zestawu ofert w bieżącej sesji
przygotowania. Po zamknięciu i ponownym otwarciu formularza wrócisz do tego
punktu; ustawienia paczki zmienia dopiero Zastosuj. Zmiana zestawu ma osobny
punkt roboczy. Zmiana sesji lub zamknięcie programu usuwa tę roboczą pamięć.
To nie zapis całej paczki na dysku.

Zapisz jako nowy w karcie szablonów zachowuje własną treść trwale, zgodnie
z dotychczasową biblioteką. Usuwanie szablonu nie kasuje tekstu w edytorze.
Błąd pobierania ustawień konta także nie usuwa wpisanej treści.

Bez migracji katalogu13/GPSR1/powiązań1 i bez dodatkowych kopii bazy produktów.

## Sprawdzenia wydania

Pełne scripts/check.py --osobne-procesy-gui: 1956 testów zaliczonych,
1 test Windows DPAPI pominięty w Linux. Ruff, formatowanie, mypy (245 modułów),
kontrakty importów, Bandit i diagnostyka poprawne. Audyt zależności produktu
oraz dev: bez znanych podatności.

Świeżo rozpakowana paczka: 35 testów formularza i szablonów oraz start
całej aplikacji na pustym katalogu danych poprawne. Metadane 0.100.0.dev0.
Natywne rendery wszystkich kroków w obu motywach przy 1536×1024, 1366×768,
760×640. Sprawdzone zawijanie, brak nakładania i poziomego przewijania,
wyrównanie głównej akcji, niebieskie stany, cofanie fragmentów i zapis roboczy.
Wyłącznie syntetyczne dane testowe.
Bez testów na prywatnym koncie Allegro i bez odbioru na Windows.
Decyzja: [ADR-128](adr/ADR-128-kreator-gpsr-premium.md).
