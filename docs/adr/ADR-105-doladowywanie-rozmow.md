# ADR-105 — doładowywanie rozmów i bezpieczne dekodowanie treści

Zakres poleceń właściciela 23.11.2026: przewijanie zamiast paginacji listy,
poprawa polskich znaków, kolorowe ikony i KPI w stylu Dashboardu.

## Lista

API public v1 zachowuje limit 20 i offset. Przypadek użycia i adapter bez
zmian. GUI agreguje pobrane wątki w RAM, deduplikuje po ID i dopisuje elementy
listy bez odtwarzania istniejących widgetów lub wyboru. Filtry oraz KPI mają
jawny zakres wszystkich wczytanych wątków. Brak totalCount nie jest zgadywany.

Odczyt listy ma własny stan zajętości i generację, niezależną od wybranej
rozmowy. Doładowanie nie unieważnia jej callbacku ani nie czyści edytora.
Ruch kółka w dół lub dotarcie suwaka do dolnej krawędzi wyzwala najwyżej
jedno żądanie. Mniejsza porcja kończy odczyt; limit offsetu portu pozostaje
aktywny. Błąd zatrzymuje automat do jawnego ponowienia. Zmiana sesji czyści
agregat, podglądy i szkice; spóźniona odpowiedź nie odtwarza tych danych.
Nie wprowadzamy SQLite, trwałych notatek ani nowego modelu Klienta.

## Prezentacja encji

Źródłowe DTO pozostają niezmienione. Wyłącznie temat/treść w warstwie GUI
przechodzą przez pojedynczy html.unescape, a przy budowaniu dokumentu przez
html.escape. Nie interpretujemy HTML z kanału. Nie dekodujemy wielokrotnie
ani nie włączamy ładowania zasobów. Znormalizowany podgląd jest używany także
przez lokalny filtr, aby polskie znaki były spójne we wszystkich miejscach.

## Styl i kontrole

KPI korzystają z istniejącego wspólnego komponentu Dashboardu zamiast osobnej
implementacji. Ikony klienta są lokalnymi SVG w kolorowych akcentach. Bez
nowych usług, zależności, uprawnień, zapisu kanału lub zmian schematu bazy.
Testy chronią granice prywatności i równoległość zadań oraz brak dodatkowych
odczytów podczas samego filtrowania.
