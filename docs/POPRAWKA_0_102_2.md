# VexLab 0.102.2 — pełna wysokość podglądu zamówienia

07.12.2026, polecenie właściciela: wykorzystać puste miejsce pod podglądem
w środku skrzynki Wiadomości, aby ograniczyć przewijanie.

Karta wypełnia dostępną wysokość środkowego panelu. Obszar szczegółów rośnie
wraz z oknem; nie jest ograniczony do 38% wysokości i 320px. Usunięto pusty
rozpychacz pod przyciskiem otwierania karty. Przyciski pozostają u dołu.
Przewijanie działa nadal, gdy rzeczywista zawartość przekracza miejsce.

To lokalny tryb prezentacji podglądu skrzynki. Pozostałe użycia komponentu
zachowują dotychczasowe zwijanie, ograniczenie wysokości i animacje. Odczyty,
automatyczne powiązania, statusy, dane i schematy baz bez zmian.

Audyt wykazał nowe podatności developerskiej biblioteki filelock 4.2.6.
Blokada narzędzi zaktualizowana wyłącznie do filelock 4.3.0; zależności produktu
pozostają identyczne. Powtórny audyt runtime/dev bez znanych podatności.

## Sprawdzenia

Pełne końcowe kontrole na świeżej paczce z poprawioną blokadą narzędzi:
2003 testy zaliczone, 1 pominięty (DPAPI tylko Windows). Ruff, formatowanie,
mypy (251 modułów), 7 kontraktów importów i Bandit poprawne. Start całej
aplikacji na pustym katalogu danych oraz metadane 0.102.2.dev0/filelock 4.3.0
poprawne. Audyt runtime/dev świeżej paczki bez znanych podatności.
Test regresji: wysokość podglądu rośnie wraz z oknem, przycisk pozostaje
u dołu, przykładowe zamówienie nie wymaga przewijania. Dotychczasowe
zwijanie i animacje pozostałych kart nadal przechodzą testy.
Kod ZIP porównany bajtowo z testowaną instalacją.
Kontrole Linux/offscreen. Prawdziwe konto Allegro i odbiór Windows nie były sprawdzane.
