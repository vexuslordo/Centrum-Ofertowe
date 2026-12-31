# ADR-139 — odciski pól aktualizacji i odmowy operacji Allegro

Status: wdrożona poprawka zgłoszonej aktualizacji po 0.103.22.

Scenariusz: cały odczyt GET nie jest stabilną reprezentacją PATCH. Metadane,
format kwoty i reprezentacja zdjęcia mogą różnić się mimo zgodnej treści.
Ponadto HTTP422 odczytu operacji był zamieniany na nieznany wynik bez powodu.
Zgłoszenie użytkownika, że oferty nie zmieniły się, nie jest dowodem sukcesu
ani wyłącznie błędu prezentacji. Wymagane są konkretne wyniki odczytu/odmowy.

Nowe próby aktualizacji paczką zapisują opcjonalne `pola` — nazwy i skróty
wartości kontrolowanych pól, z odciskiem całego zestawu w `cel`. Bez treści,
tokenów, zdjęć lub danych klienta. Rozszerzenie istniejącego JSON, bez migracji
SQLite i bez kasowania historycznych blokad. Czytnik waliduje rozmiary,
unikalność i format, a przypadek użycia weryfikuje pełny zestaw i powiązanie
odcisku. Starszy program nie odczyta nowych prób: nie obniżać wersji podczas
oczekującego zapisu.

Weryfikacja obejmuje tytuł, opis, kolejność i tożsamość galerii, kwotę/walutę,
ilość/jednostkę oraz ID, sygnaturę, publikację, kategorię, produkt i GPSR,
dostawę, lokalizację, warunki, VAT i płatności. Nie porównuje telemetryki,
znaczników czasu publikacji, liczby sprzedanych sztuk ani opisowych metadanych
produktu katalogowego. Tekst opisu dopuszcza tylko końcowe białe znaki/CRLF;
nie ignoruje zmian HTML lub treści. Rendycje original/sN zdjęć z dwóch jawnych
hostów Allegro mają tę samą tożsamość wyłącznie przy tym samym identyfikatorze
obrazu. Obcy host, kolejność lub inne zdjęcie nie przechodzą kontroli.

Nieznany wynik i różnice pozostawiają blokadę. Powód wymienia różniące się
pola. Historyczne rekordy bez `pola` nadal wymagają starego pełnego odcisku;
nie potwierdzamy ich nową luźniejszą metodą ani nie odblokowujemy automatycznie.

Kanał zwraca jednoznaczne ODRZUCONO i bezpiecznie wybrane komunikaty `errors`
przy HTTP422 operacji; błędy transportu/autoryzacji nie udają odmowy zapisu.
Odmowa asynchroniczna pozostawia dziennik do weryfikacji, ale nie jest
zamieniana w ogólny NIEZNANY i zatrzymuje automatyczne odczyty GUI.
Bez automatycznego ponowienia PATCH i bez potwierdzania zmian na realnym koncie.
