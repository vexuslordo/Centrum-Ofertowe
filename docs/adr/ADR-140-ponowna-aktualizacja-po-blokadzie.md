# ADR-140 — nowa aktualizacja po zakończeniu poprzedniej operacji

Status: poprawka lokalna po zgłoszeniu blokady w 0.103.23.

Przyczyna: stary rejestr niepotwierdzonego PATCH blokuje nowy PATCH. Sam ponowny
odczyt nie potrafi zawsze zweryfikować historycznego pełnego odcisku.
Nie kasujemy blokad ani nie uznajemy starych zapisów za udane.

Nowa jawna akcja sprawdza zakończenie wskazanej operacji API (303) lub jej
jednoznaczną odmowę ODRZUCONO (422), odczytuje obecną ofertę i przygotowuje plan.
Operacja w toku, Retry-After, brak ID operacji, nieznany wynik transportu lub
niedostępny odczyt blokują dalszy krok. Kontrola ważna 120 s.

Po podsumowaniu i zgodzie użytkownika ponownie sprawdzane są konto, operacja,
rejestr i niezmienność obecnej oferty. Oryginalny plik rejestru jest przenoszony
atomowo do archiwum z unikalną nazwą. Awaria archiwizacji pozostawia blokadę.
Nie jest wykonywany PATCH. GUI otrzymuje nowy plan oparty na obecnych danych.
Nowy zapis wymaga dotychczasowego osobnego potwierdzenia podglądu.

Zaznaczony zakres pozostaje jawny; podwójne cele są pomijane, niewybrane rekordy
nie są dotykane. Odmowa podsumowania nie archiwizuje plików. Zmiana konta,
wygaśnięcie kontroli, zatrzymanie, zmiana oferty lub rejestru blokują operację.
Archiwum zawiera tylko dotychczasowy techniczny rejestr, bez treści i sekretów.
Bez SQLite, nowych zależności i automatycznych wydań.
