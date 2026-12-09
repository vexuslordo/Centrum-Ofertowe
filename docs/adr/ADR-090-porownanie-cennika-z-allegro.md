# ADR-090 — porównanie cennika z cenami Allegro

Status: realizacja kolejnego etapu roadmapy na polecenie właściciela
2026-11-18. PrestaShop i Subiekt pozostają odłożone. Pierwszy pionowy zakres
synchronizacji cen: wiarygodny podgląd różnic i eksport, bez zapisu cen do API.

Właścicielem kwoty źródłowej jest cennik użytkownika, kwoty odczytanej — oferta
konta Allegro. Produkt nie otrzymuje kolejnej konkurencyjnej ceny. Wybrany
cennik, ID/wersja, konto/środowisko i czas odczytu to kontekst raportu.
Pełny SKU trim/casefold zgodnie z lokalną unikalnością; bez dopasowania
po skróconej etykiecie, tytule lub samym EAN. Nie wybierać automatycznie
jednej spośród wielu ofert tego samego SKU.

Reguła właściciela ADR-082: docelowe pełne brutto, netto ×1.23 przed HALF_UP
do jednostki; netto w podglądzie z docelowego brutto /1.23 do2 miejsc.
Cennik nie jest przepisywany. Odczytana cena Allegro pozostaje dokładną kwotą
brutto; dopuszczalne różnice w groszach nie są ukrywane. Porównanie tylko tej
samej waluty, bez przeliczania kursów i bez używania VAT rynków Allegro.
Różnica = docelowe brutto minus obecne brutto; % względem obecnej ceny.
Dodatnia cena i poprawne kwoty wymagane; zerowej nie dzielić na procenty.

GET listy konta z dotychczasową kontrolą pełnej paginacji, odczyt sellingMode
price.amount/currency jako opcjonalnych danych DTO. Import produktów nie
zaczyna kopiować tych cen. Brak/malformed cena nie blokuje niezależnego
importu/statusów, ale nie kwalifikuje wiersza do porównania. Wykrycie różnic
wyłącznie dla jednoznacznej ACTIVE. Brak, wiele, nieaktywna, różne waluty,
błędne/powtórzone SKU i ceny źródła mają osobne wyniki/przyczyny.

Przypadek użycia ma porty odczytu cenników, API i eksportu; składanie wyłącznie
w bootstrap. GUI model/proxy, filtry i sortowanie liczbowe bez float, praca
w tle z postępem i anulowaniem. Brak częściowego raportu po błędzie/anulowaniu;
zmiana sesji/cennika unieważnia stary wynik. Wersja źródła sprawdzana ponownie
po pobraniu danych. CSV zawiera kontekst, BOM i ochronę formuł, nie nadpisuje
istniejącego pliku; eksport obejmuje wszystkie wiersze bieżącego filtra.

Scenariusz UI: Oferty → Zmiana cen albo Cenniki → Więcej → Porównaj ceny
z Allegro. Zachowana kolejność menu, brak fikcyjnego przycisku aktualizacji.
Następny etap: osobny kontrolowany zapis cen z zatwierdzanym podglądem,
ponownym odczytem przed zapisem, dziennikiem i GET-only po nieznanym wyniku.
Bez migracji, seedów lub testowych zapisów na koncie właściciela.
