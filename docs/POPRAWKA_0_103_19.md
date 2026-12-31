# VexLab 0.103.19 — domyślne nowych ofert

Wydanie na polecenie „paczka”. Zawiera całość 0.103.18 oraz nową zakładkę
Ustawienia → Domyślne ofert. Pozwala zapisać ilość, VAT według krajów, opcjonalną
walutę bazową oraz regułę kursową Allegro i rynki docelowe.

Ustawienia pozostają po restarcie i są osobne dla kont oraz środowisk Allegro.
Nowe paczki przejmują wartości. Otwarta paczka, ręczne zmiany i przywrócony punkt
roboczy nie są nadpisywane. Waluta wskazana przez paczkę ma pierwszeństwo;
przelicznik jest inicjalizowany tylko dla bazowej waluty PLN. Stawki VAT i reguły
nadal wymagają sprawdzenia z aktualną kategorią/kontem przed wysyłką.

Zapis przez osobny atomowy JSON w katalogu danych aplikacji, bez tokenów i sekretów.
Uszkodzony zapis jest zgłaszany zamiast cichego użycia innych wartości. Brak migracji
SQLite, nowych zależności oraz automatycznych zapisów lub publikacji Allegro.
Instrukcja: DOMYSLNE_OFERT.md; decyzja: adr/ADR-137-domyslne-ofert.md.

Weryfikacja implementacji: 1414 testów poza GUI przeszło, jeden natywny test DPAPI
pominięty; testy nowego panelu, zapisu, pełnego okna aplikacji i zachowania istniejącej
nawigacji zaliczone. Ruff, mypy, granice importów i Bandit zaliczone. Testy syntetyczne
Linux bez rzeczywistych zapisów Allegro; natywnego Windows nie zweryfikowano.
ZIP źródeł z dotychczasowym launcherem Windows, nie instalator.
