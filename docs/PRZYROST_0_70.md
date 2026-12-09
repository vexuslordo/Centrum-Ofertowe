# VexLab 0.70.0 — centrum cenników producentów

Polecenie właściciela 2026-11-20: wdrożenie zaakceptowanego mockupu, wyłącznie
warstwa UX/UI. Bez zmian API, endpointów, modeli odczytu, reguł porównań,
importu lub źródeł danych. Zachowano schemat bazy oraz wszystkie przypadki użycia.

## Nowy widok

- Karty źródeł po lewej: producent, nazwa i rok wydania, liczba pozycji oraz
  rzeczywisty status cennika. Zachowano wszystkie wydania, również archiwalne;
  nie scalono ich do jednego wiersza producenta. Nadal działają Ctrl/Shift,
  zaznaczenie wielu cenników, Ctrl+A, usuwanie, menu PPM i Shift+F10.
- Karty malowane delegatem na dotychczasowej tabeli, bez osobnego widżetu dla
  każdego rekordu. Logo 64×64, odstęp 12 px, zaokrąglenie 10 px.
- Cztery KPI nad środkową i prawą częścią: liczba pozycji, średnia cena,
  liczba pozycji Inna cena oraz Do poprawy. Dwa ostatnie liczniki opisują cały
  istniejący indeks, nie tylko widoczną stronę. Średnia cena pozostaje „—”:
  obecny odczyt jej nie dostarcza, nie wprowadzono nowej reguły obliczania
  średnich i sumowania różnych walut w GUI.
- Wiersze 72 px, nagłówek 48 px. Domyślnie checkbox, Status, Produkt, Cena,
  Zmiana. Produkt grupuje nazwę, SKU i EAN; Cena pokazuje brutto/netto/VAT przez
  ten sam formatter co wcześniej. Kwoty, waluty i znak różnicy są źródłowe.
  Wzrost jest czerwony, spadek i porównywalna różnica zero zielone, brak
  porównania neutralny. Znak „—” nie zostaje zamieniony na „Bez zmian”.
- Nazwy statusów nie otrzymały nowego znaczenia: **W katalogu** oznacza obecność
  SKU, nie potwierdzoną aktualność ceny. **Inna cena**, **Nowy**, **Do poprawy**
  nadal pochodzą z poprzedniego porównania. Nie utworzono stanu synchronizacji.
- Checkbox w wierszu oraz Spacja przełączają wybór bez gubienia innych pozycji.
  Nagłówek wyboru przełącza zaznaczanie/odznaczanie całego wyniku filtra.
  Dotychczasowe Ctrl+A, Shift i wybór przez wiele stron pozostają bez zmian.
- Szybkie filtry Wszystkie, Nowe, Zmiana ceny, W katalogu i Do poprawy sterują
  istniejącym filtrem. Wzrost/Spadek/Brak w katalogu/Do synchronizacji w menu
  Więcej filtrów są jawnie niedostępne: obecny kontrakt filtrowania ich nie
  obsługuje. Nie dodano błędnego filtrowania wyłącznie jednej strony.
- Szukanie nadal obejmuje cały dokument według nazwy i SKU. EAN jest widoczny
  przy produkcie i w szczegółach, ale nie udajemy wyszukiwania EAN, którego
  istniejący indeks nie obsługuje.

## Szczegóły i zachowane funkcje

Prawy panel ma branding producenta, sekcje Produkt, SKU, EAN, Status, brutto,
netto, VAT, Cena bazowa, Zmiana ceny, Źródło i Dane dodatkowe. W ostatniej sekcji
pozostają pełny opis, wiersz źródłowy, uwaga porównania, przyczyna błędu oraz
własne pola użytkownika (np. model wydechu i motocykl). Brak zdjęć produktów.
Tekst jest zwykłym tekstem, bez interpretowania HTML i pobierania zasobów.

Akcja **Dodaj do katalogu** wykorzystuje ten sam przycisk, wybór wszystkich
stron i dotychczasowe potwierdzenie. **Historia wydań** wybiera dostępne już
wydanie tego producenta z lewej listy; nie udaje nowego rejestru historii cen.
**Pokaż różnice** włącza istniejący filtr Inna cena. **Otwórz producenta**
przechodzi do istniejącego rejestru i ustawia wyszukiwanie jego nazwy;
nie konstruuje niezweryfikowanego URL-a.

**Więcej → Kolumny źródłowe** przywraca osobne kolumny, w tym SKU, EAN,
cenę bazową i własne pola. Nie usunięto danych ani indeksów kolumn tabeli.
Kopiowanie wartości komórki, SKU i EAN nadal działa w menu, także klawiaturą.
Długi tekst pozostaje dostępny w szczegółach i podpowiedziach.

Importuj cennik otwiera dotychczasowy kreator. Aktualizacja z pliku, zapis,
bazowy/archiwalny, uzupełnianie cen, Do poprawy, import bezpośredni,
porównanie Allegro i usuwanie są nadal w dotychczasowych procesach i menu.
Asynchroniczny odczyt, odrzucanie spóźnionych generacji, stronicowanie
100/250/500 oraz globalny wybór nie zostały zastąpione nową implementacją.

## Branding użytkownika

**Ustaw logo producenta** lub ta sama akcja w Więcej wybiera lokalny PNG/JPG/WebP
(do 2 MB i 2048×2048). Plik jest weryfikowany według formatu obrazu, a nie
samego rozszerzenia. Miniatury przechowywane są w RAM. W ustawieniu UI zapisuje
się ścieżka pliku, pod identyfikatorem producenta (dla cennika bez producenta:
pod identyfikatorem cennika). Nie kopiujemy obrazu do katalogu Produktów.

W produkcji ustawienie znajduje się w `cenniki_ui.ini` w katalogu danych
użytkownika. Bez przypisania lub po braku pliku przy kolejnym uruchomieniu
widać inicjały. Nie ma wbudowanej listy producentów, logo demonstracyjnych,
zgadywania marki po nazwie ani nowych żądań sieciowych. Przypisanie można
usunąć przez Więcej. Zmiana tego ustawienia nie edytuje danych producenta.

## Responsywność i kontrola

Dla dużego obszaru roboczego lista źródeł ma około 320 px, szczegóły około
380 px, pozostałe miejsce zajmują produkty. Przy węższym oknie panel szczegółów
jest domyślnie schowany, dostępny przyciskiem Szczegóły. Przy szerokości obszaru
poniżej 1100 px źródła przechodzą nad produkty. KPI przechodzą do dwóch rzędów
wyłącznie przy bardzo wąskiej części roboczej. Nie wymuszamy jednocześnie
320+900+380 px w oknie 1366 px. Wąskie kolumny stosują elipsę z pełną treścią
w podpowiedzi/szczegółach; żadne wartości źródłowe nie są przycinane w modelu.

Paleta, fonty, komponenty przycisków i KPI pozostają VexLab. Kontrole obejmują
oba motywy, 1366×768, 1920×1080, 2560×1440 i 3440×1440, pusty katalog,
wybór wielu stron, filtry całego dokumentu, kopiowanie i przełączanie kolumn,
czyszczenie szczegółów oraz lokalny zapis/odczyt logo. Syntetyczne zrzuty
odtwarza `scripts/capture_cenniki_070.py`; fixture nie trafia do startu programu.
Testy Linux/offscreen nie zastępują odbioru na Windows i różnych skalach DPI.
