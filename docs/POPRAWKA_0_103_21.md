# VexLab 0.103.21 — Zaktualizuj oferty

Wydanie na polecenie „poproszę paczkę”, obejmujące całość 0.103.20.

Nowy przycisk „Zaktualizuj oferty” jest dostępny bezpośrednio w pasku działań
przygotowania i w konfiguratorze, w kroku Produkty Allegro.

Program dopasowuje opublikowane oferty po SKU i automatycznie przygotowuje
podgląd aktualizacji tytułu, opisu, zdjęć, ceny i ilości. Ilość pochodzi z bieżących
ustawień paczki. Każde pole można odznaczyć. Brak zdjęć, opisu lub ceny zachowuje
obecne dane. EAN i sygnatura nadal mają osobny formularz.

Zakres to zaznaczone pozycje, a bez zaznaczenia widoczne pozycje paczki.
Szkice i zakończone oferty nie są celem tej akcji. Dwa dopasowania wymagają
wyboru. Podwójne cele są blokowane. Zapis następuje po zatwierdzeniu podsumowania
SKU/ID/pól; otwarcie okna wykonuje wyłącznie odczyty. Zachowane ID, publikacja,
GPSR, produkt katalogowy, rejestry i świeży odczyt przed zapisem.

Bez migracji i nowych zależności. Weryfikacja implementacji: 49 testów dopasowania
i aktualizacji oraz 26 testów konfiguratora i osadzonego przygotowania zaliczone;
Ruff, formatowanie, mypy, siedem kontraktów importów i diagnostyka zaliczone.
Testy syntetyczne Linux/offscreen, bez zapisów na Allegro i natywnego testu Windows.
ZIP źródeł z dotychczasowym launcherem Windows, nie instalator.
