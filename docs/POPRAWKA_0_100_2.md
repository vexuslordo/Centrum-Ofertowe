# VexLab 0.100.2 — wybór kategorii nowego produktu Allegro

04.12.2026, polecenie właściciela: wygląd według pierwszego (lewego) screena
i stylistyka z wklejonych wytycznych. Implementacja natywna PySide6.

## Zmiana

Nagłówek ze znakiem Allegro, tytułem, opisem i „Krok 1 z 1”. Trzy karty:
Produkt (edytowalna nazwa z czyszczeniem), Znajdź kategorię (wyróżniona akcja)
i Wybierz kategorię (lista wyników z placeholderem). Oddzielna karta opcji
masowej i wybranego zakresu, niebieski panel informacji/wyników/błędów,
Anuluj po lewej i Wybierz kategorię po prawej. Inter i lokalne Lucide,
ciemna paleta zgodna z wytycznymi oraz zachowany jasny motyw.

Na szerokim oknie opisy są po lewej, pola po prawej. Na węższym opisy
przechodzą nad pola; przewijana jest tylko zawartość, stopka pozostaje
widoczna. Okno można ręcznie powiększać oraz maksymalizować/przywracać.

## Zachowane działanie

Te same odczyty kategorii, walidacja wyboru, obsługa błędu i pustych wyników.
Opcja masowa domyślnie odznaczona. Dotychczasowy zakres zaznaczonych ofert,
blokady niepewnych wyników i dodatkowe objęcie edytowalnych pozycji bez produktu
Allegro po zaznaczeniu opcji bez zmian. Opis zaznacza, że opcja obejmuje także
pozostałe pozycje paczki; licznik „Wybrany zakres” oznacza zaznaczenie wejściowe.
Enter w polu nazwy uruchamia wyszukiwanie. Zatwierdzenie kategorii nadal tylko
przygotowuje ustawienia — nie wysyła produktu ani oferty. Anulowanie nie
zmienia paczki. Bez zmiany modeli, schematów, kopii baz i integracji.

## Sprawdzenia

Pełne kontrole: 1962 testów zaliczonych, 1 pominięty (DPAPI tylko Windows).
Ruff, formatowanie, mypy (246 plików), 7 kontraktów importów i Bandit poprawne.
Audyt zależności produktu i dev bez znanych podatności. Świeża paczka:
36 testów wyboru kategorii i obsługi paczki oraz start całej aplikacji na
pustym katalogu danych poprawne; metadane 0.100.2.dev0.

Sprawdzone: oba motywy, 1536×1024, 1366×768 i 760×640, maksymalizacja i
przywrócenie z zachowaniem frazy/kategorii/checkboxa, wyszukiwanie Enterem,
obsługa pustych wyników i błędu, anulowanie bez zmian oraz zachowanie zakresu
całej listy. Opis opcji masowej przełącza checkbox; spacja działa nadal.
Kontrole wykonane w Linux/offscreen; odbiór Windows i prawdziwego konta
Allegro nie był wykonywany.
