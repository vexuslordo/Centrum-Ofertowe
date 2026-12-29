# ADR-134 — Kategorie mieszanej paczki nowych ofert Allegro

Status: zatwierdzony zakres właściciela 11.12.2026, prośba o wiele produktów różnych kategorii i automatyczny dobór przez Allegro; doprecyzowanie: tworzenie nowych produktów i ofert z jednej paczki.

Kategoria należy do ustawień konkretnej oferty Allegro. Paczka nie narzuca wspólnej kategorii. Używamy istniejącego GET matching-categories i metadanych nowego produktu, bez nowej integracji, modelu katalogowego lub bazy.

Automatyczne przypisanie wymaga jednej odrębnej propozycji. Wcześniejsze wybory nie są nadpisywane; niejednoznaczność wymaga ręcznego wyboru. Wartości parametrów nie przechodzą między kategoriami. Zbiorcze uzupełnianie parametrów rozdziela kategorie i tryby produktów; operator wskazuje grupę przed formularzem. Końcowe tworzenie i publikacja nie zmieniają zasad.

Bez migracji. Instrukcja i odbiór: [wiele kategorii w jednej paczce](../KATEGORIE_PACZKI_ALLEGRO.md).

## Doprecyzowanie 0.103.14

Na polecenie właściciela aktywny automat działa we wszystkich ścieżkach przygotowania nowych ofert i ponownie ocenia wcześniejsze wspólne kategorie. Jawny wybór istniejącego produktu katalogowego ma pierwszeństwo. Odrzucenie propozycji w przeglądzie pozostawia pozycję do ręcznego poprawienia. Ręczne kategorie zachowuje się po wyłączeniu automatu.
