# VexLab 0.103.11 — aktualizacja ofert Allegro z paczki

W konfiguratorze, w kroku Produkty Allegro, oraz w Więcej działań trybu zaawansowanego jest akcja „Aktualizuj istniejące oferty z paczki…”.

- Wybór pól: tytuł, opis, zdjęcia, cena i ilość. Żadne pole nie jest wybrane domyślnie.
- Dopasowanie po jednoznacznym dokładnym SKU, ręczny wybór lub wpisanie ID. Podwójny cel w jednym podglądzie jest blokowany.
- Podgląd obecnych i nowych wartości, jawne potwierdzenie z domyślnym anulowaniem.
- Zachowane ID, status publikacji i niewybrane pola. Parametry, produkt katalogowy, EAN, GPSR i dostawa poza tym zakresem.
- Zdjęcia dopiero po zgodzie, zachowanie zdjęć używanych w pozostawionym opisie. Walidacja waluty, ceny i ilości oraz odczyt przed PATCH.
- Trwała blokada przy nieznanym wyniku i HTTP 202. Jawne sprawdzenie wyniku bez automatycznego ponowienia PATCH. Raport per pozycja i zatrzymanie serii.

Bez migracji i nowych zależności. Weryfikacja obejmuje pełny zakres kontroli projektu w osobnych procesach GUI oraz ponowne testy zmienionych modułów. Ruff/format, mypy, Bandit i 7 kontraktów importów poprawne. Testy są syntetyczne; nie wykonywano zapisów na koncie użytkownika. Qt offscreen nie zastępuje odbioru natywnego Windows/DPI; znane ograniczenie Windows CI (#11) pozostaje.

[Instrukcja i szczegółowe ograniczenia](AKTUALIZACJA_OFERT_Z_PACZKI.md).

Zamknij program, rozpakuj ZIP do nowego folderu i uruchom „Uruchom VexLab.cmd”. Zachowaj katalog danych użytkownika. Paczka źródeł z uruchamiaczem, nie instalator Windows.
