# ADR-122 — eksport podglądu rabatów

Data: 03.12.2026. Decyzja implementacyjna w ramach polecenia kontynuowania rozwoju
paczki po 0.95: lokalny raport cen i rabatów bez zatwierdzania danych oferty.

## Decyzja

Formularz rabatu udostępnia eksport bieżącego podglądu do nowego CSV.
Niezmienny raport obejmuje dokładny zakres i kolejność podglądu, indeks w paczce,
SKU, produkt, bazę, procent i cenę po rabacie, walutę oraz powody pominięć.
Nie utożsamiamy SKU z indeksem, więc powtórzone SKU nie znikają.

Metadane zawierają konto/środowisko Allegro albo adres/numer sklepu PrestaShop,
kanał i rodzaj ceny (brutto/netto), bez kluczy API lub danych połączenia.
Eksport jest podglądem ustawień formularza, nie dowodem zastosowania rabatu,
utworzenia produktu ani publikacji. Nie sumujemy różnych walut i kanałów.

Raport i port zapisu należą do przypadków użycia, CSV do adapterów, a bootstrap
składa zależności. GUI nie otwiera plików. Zapis działa jako osobne zadanie
lokalne, bez trwającej operacji Allegro i bez API. Użytkownik może potem zastosować
rabat lub zamknąć okno; sam eksport nie zmienia cen, historii rabatów i wyników.

Podczas zapisu kontrolki i zamknięcie formularza są zablokowane; callbacki
sprawdzają żywotność obiektu Qt. Eksport używa zamrożonego podglądu i metadanych.
Błąd ceny blokujący podgląd blokuje też eksport, bez fikcyjnej ceny wynikowej.
Można zapisać raport samych pominięć, z pustą ceną po rabacie i podanym powodem.

CSV: UTF-8 z BOM, średnik, CRLF, cytowane pełne pola i ochrona tekstów przed
interpretacją jako formuły arkusza. Zapis x nie nadpisuje istniejącego pliku.
Błąd usuwa wyłącznie utworzony niekompletny plik; błąd sprzątania jest jawny.
Bez migracji, trwałych pól Produktu i dodatkowych kopii katalogu.

## Dowody

Rzeczywisty tymczasowy CSV: metadane, precyzja, pełne pola, pominięcia, powtórzone
SKU, ochrona formuł, istniejący plik i błąd zapisu. GUI: zakres/kanał, praca w tle,
anulowanie, blokada zastosowania/zamknięcia oraz eksport z rzeczywistej paczki
bez zmiany cen, rabatów i bez żądań sprzedażowych.
