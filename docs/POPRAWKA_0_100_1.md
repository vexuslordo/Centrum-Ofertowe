# VexLab 0.100.1 — lifting i powiększanie okna GPSR

04.12.2026, polecenie właściciela: możliwość powiększenia okna.

Okno „GPSR, dostawa i warunki” ma natywny przycisk maksymalizacji/przywracania
oraz uchwyt zmiany rozmiaru w prawym dolnym rogu. Na Windows obsługuje też
dwuklik w pasek tytułu oraz przeciąganie krawędzi.

Układ dopasowuje się do dostępnego miejsca; wybrany krok i wartości pól pozostają
zachowane. Zmiana rozmiaru nie zatwierdza ustawień i nie wysyła ofert.
Bez zmian modelu, schematów bazy, integracji i wcześniejszej palety bez zieleni.

## Lifting według wklejonych wytycznych

Właściciel doprecyzował: „Układ ze screena, stylistyka z tekstu”. Zachowane
stepper, boczny panel, kolejność pól i dotychczasowe akcje. Inter 4.1 i lokalne
Lucide 0.468.0 z licencjami zastępują typografię oraz tekstowe symbole statusu
w nawigacji. Tytuł 28px, nagłówki sekcji 18px, etykiety 13px, treść 14px,
pomocnicze opisy 12px; kontrolki około 44px, edytor co najmniej 220px,
karty 12px i większe odstępy. Ciemna paleta #07111F/#101B2E/#16253D,
primary #3B82F6 i dyskretne obramowania. Zachowany jasny motyw oraz
adaptacja kolumn do wąskiego okna. Kolor ukończenia pozostaje niebieski
zgodnie z wcześniejszym poleceniem usunięcia zieleni.

Doprecyzowania ze screenów: okrągłe oznaczenia kroków z krótkimi opisami
oraz łącznikami, postęp po prawej przy szerokim oknie i pod krokami przy
wąskim. W nagłówku liczba ofert i informacja o wspólnych ustawieniach.
Lewy panel ma ikony fabryki, osoby i tarczy oraz opisy pól. Karta „Dane
z Allegro” ma niebieską ikonę, subtelne tło i przycisk ponownego pobrania,
blokowany podczas trwającego odczytu. Błędy odczytu pozostają widoczne;
zbędne stałe „Listy ustawień gotowe” nie zajmuje miejsca.

Bez nowych ekranów, funkcji biznesowych, zmian walidacji czy zapisu danych.
Fonty i ikony dostarczane w paczce; brak pobierania zasobów podczas pracy.

## Sprawdzenia

Pełny zestaw kontroli: 1957 testów zaliczonych, 1 pominięty (DPAPI tylko Windows).
Po ostatnich korektach wizualnych ponownie 30 testów formularza; sprawdzone
1536×1024, 1366×768 i 760×640 w obu motywach oraz maksymalizacja/przywracanie
z zachowaniem danych i kroku. Przycisk w karcie Allegro odczytuje listy,
blokuje podwójne wywołanie i zachowuje wpisany tekst po błędzie.
Ruff, formatowanie, mypy (245 plików), 7 kontraktów importów i Bandit poprawne.
Audyt zależności produktu i dev bez znanych podatności. Świeżo rozpakowana
paczka: 30 testów i start całej aplikacji na pustym katalogu danych poprawne.
Kontrole wykonane w Linux/offscreen; odbiór natywnego paska Windows i
rzeczywistego konta Allegro nie był wykonywany.
