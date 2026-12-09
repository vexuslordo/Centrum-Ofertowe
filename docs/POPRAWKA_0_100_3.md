# VexLab 0.100.3 — wybór kategorii bez powiększania i przewijania

04.12.2026, polecenie właściciela zastępuje maksymalizację z 0.100.2:
„usuń możliwość powiększania okna i dopasuj okno aby nie trzeba było zjeżdżać niżej”.

Okno wyboru kategorii ma stały rozmiar dopasowany przy otwarciu do dostępnego
ekranu. Brak przycisku maksymalizacji, uchwytu i ręcznej zmiany rozmiaru.
Usunięto QScrollArea; pola, opcja masowa, informacja i obie akcje są w jednym
widoku. Zwarty układ zachowuje pole obok etykiety, mniejsze odstępy i karty.
Na mniejszych ekranach pomijane są dodatkowe opisy kart, pomoc opcji masowej
i dekoracyjna odznaka kroku. Pola i opcje pozostają dostępne. Na większym
ekranie opisy i odznaka są zachowane. Długie nazwy są nadal edytowalne,
wynik kategorii wybierany z dotychczasowej listy.

Zmiana wyłącznie prezentacji tego okna; GPSR i pozostałe okna nadal działają
jak wcześniej. Wyszukiwanie, przypisywanie kategorii, zaznaczenia i zapisy
bez zmian. Brak zmian danych, API, schematów i kopii baz.

## Sprawdzenia

Pełne kontrole: 1962 testy zaliczone, 1 pominięty (DPAPI tylko Windows).
Ruff, formatowanie, mypy (246 plików), 7 kontraktów importów i Bandit poprawne.
Audyt zależności produktu i dev bez znanych podatności. Świeża paczka:
36 testów dotyczących wyboru kategorii i obsługi paczki oraz start całej
aplikacji na pustym katalogu danych poprawne; metadane 0.100.3.dev0.

Sprawdzone w obu motywach przy przestrzeni roboczej 1920×1040,
1366×728, 1024×728, 800×720 i 800×600: brak przewijanego obszaru,
wszystkie pola, opcje i akcje wewnątrz okna, stopka poniżej formularza.
Sprawdzone zablokowanie zmiany rozmiaru, zachowanie danych i dotychczasowe
wyszukiwanie/zakres/anulowanie. Zrzuty rzeczywistych widgetów sprawdzone
w Linux/offscreen. Natywny odbiór Windows i prawdziwe konto Allegro
nie były sprawdzane.
