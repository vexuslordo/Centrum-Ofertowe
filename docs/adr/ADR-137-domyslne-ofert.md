# ADR-137 — Domyślne ustawienia nowych ofert Allegro

Status: realizacja wymagania właściciela o zapisywaniu ilości, VAT i przeliczników
w Ustawieniach, aby nie ustawiać ich przy każdej paczce. Zmiana robocza po 0.103.18.

Decyzja: preferencje przygotowania mają własny port przypadku użycia, atomowy
adapter JSON i panel ustawień. Nie należą do Produktu ani technicznych preferencji
powłoki Qt. Wszystkie wartości są początkowe dla nowego konfiguratora: ilość,
VAT, opcjonalna waluta i istniejący PrzelicznikCen. Konto i środowisko stanowią
kontekst zapisu; token nie jest kluczem ani zawartością magazynu.

Waluta paczki, ręczne zmiany i przywrócenie jej punktu roboczego mają pierwszeństwo.
Istniejąca walidacja metadanych VAT i reguł Allegro oraz jawne potwierdzenie zapisu
ofert pozostają obowiązujące. JSON nie przenosi gotowości do wysyłki, zgód ani
niepewnych wyników. Otwarta paczka nie jest zmieniana przez zapis preferencji.

Alternatywa QSettings odrzucona dla danych przygotowania ofert; pozostaje nośnikiem
technicznych preferencji powłoki. Zmiana nie wprowadza migracji bazy ani zależności.
Szczegóły formatu, obsługi awarii i testów: ../DOMYSLNE_OFERT.md.
