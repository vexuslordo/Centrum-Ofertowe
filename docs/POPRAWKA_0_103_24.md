# VexLab 0.103.24 — nowa aktualizacja po zakończeniu poprzedniej próby

Wydanie na polecenie „paczka”, obejmujące całość 0.103.23.

Nowy przycisk **Przygotuj nową aktualizację…** w oknie aktualizacji pozwala
rozwiązać starą blokadę po niepotwierdzonym PATCH, jeśli Allegro potwierdza
zakończenie lub jednoznaczną odmowę poprzedniej operacji.

1. Zaznacz pozycje z jednoznacznym ID oferty.
2. Kliknij Przygotuj nową aktualizację… i przeczytaj wynik kontroli.
3. Po zgodzie oryginalny rejestr zostanie zachowany w archiwum, a program
   przygotuje nowy podgląd oparty na obecnych danych Allegro.
4. Sprawdź podgląd, kliknij Zatwierdź aktualizację i potwierdź zakres.

Samo rozwiązanie blokady nie wysyła PATCH i nie uznaje starego zapisu za udany.
Operacja w toku, Retry-After, brak ID operacji lub nieznany stan serwera
pozostawiają blokadę. Odmowa Allegro może wymagać poprawienia danych przed
nowym zapisem. Nie usuwaj rejestrów ręcznie.

Kontrola ważna 120 s. Przed archiwizacją ponownie sprawdzane są konto,
zakończenie operacji, rejestr i niezmienność oferty. Awaria archiwum nie usuwa
blokady. Zaznaczony zakres pozostaje zachowany, podwójne cele są pomijane.
Szczegóły: ADR-140. Bez migracji SQLite i nowych zależności.

Weryfikacja: 109 testów kontroli blokad, aktualizacji, rejestru i GUI zaliczone;
Ruff, formatowanie, mypy i siedem kontraktów importów zaliczone. Testy obejmują
zgodę/odmowę, trwającą operację, zmianę danych/rejestru, wygaśnięcie kontroli,
brak ID operacji i awarię archiwum. Bez rzeczywistych zapisów Allegro.
Linux/offscreen, bez natywnego testu Windows. ZIP źródeł z launcherem, nie instalator.
