# VexLab 0.103.22 — potwierdzanie aktualizacji i zwarta stopka

Wydanie na polecenie „paczka”, obejmujące całość 0.103.21.

- Jednoznaczne stany w tabeli i liczniki: Zaktualizowano, Bez zmian, Oczekiwanie
  na Allegro, Nie potwierdzono zmian, Błąd aktualizacji.
- Zaktualizowano oznacza potwierdzenie odczytem nowych danych z Allegro.
  Samo przyjęcie żądania HTTP202 nie oznacza sukcesu.
- Po zapisie zachowany podgląd zatwierdzonych danych. Stan wybranej pozycji
  i pełne wyjaśnienie są widoczne nad podglądem bez zmieniania zakładki.
- Automatyczny odczyt wyniku operacji po PATCH i do trzech dalszych sprawdzeń
  z GUI, bez ponawiania zapisu. Retry-After traktowany jako oczekiwanie;
  transport nadal blokuje przedwczesne zapytania. Po limicie pozostaje przycisk
  Sprawdź wyniki aktualizacji. Zatrzymanie/zamknięcie/zmiana konta blokują odczyty.
- Niewysłane plany nie znikają po wysłaniu innego zaznaczenia.
- Usunięte podwójne checkboxy i podwójny tekst SKU w tabeli aktualizacji.
- Dolny panel przygotowania domyślnie zwinięty do jednego wiersza; szczegóły
  i kontynuacja dostępne przez Rozwiń wyniki. Mniejszy komunikat operacji.

Niepotwierdzony wynik zachowuje blokadę ponownego zapisu. Nie osłabiono kontroli
zgodności danych. Ta wersja nie oznacza, że wcześniejsze aktualizacje na koncie
użytkownika zostały potwierdzone — sprawdź ich wyniki w programie.

Bez migracji i zależności. Weryfikacja implementacji: 76 testów aktualizacji
oraz podsumowania i 15 regresji osadzonego widoku/centrum zaliczone. Ruff,
formatowanie, mypy i siedem kontraktów importów zaliczone. Testy syntetyczne
Linux/offscreen, bez zapisów na Allegro i natywnego testu Windows.
ZIP źródeł z dotychczasowym launcherem Windows, nie instalator.
