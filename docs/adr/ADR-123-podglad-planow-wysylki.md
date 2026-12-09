# ADR-123 — opcjonalny podgląd planów przed wysyłką

03.12.2026. Decyzja implementacyjna w ramach kontynuacji rozwoju paczek po 0.96.

## Decyzja

Przycisk „Podgląd wysyłki…” otwiera niezmienny lokalny obraz bieżącego zakresu
i istniejących planów. Nie zastępuje obowiązującego potwierdzenia wysyłki i nie
jest dodatkowym obowiązkowym krokiem. Z podglądu nie można uruchomić zapisu.

Zakres korzysta z zaznaczenia widocznych wierszy albo widocznej paczki, według
obecnej obsługi. Kwalifikacja Allegro pochodzi z _mozna_wyslac, dwóch kanałów
z gotowe. Uwzględniamy także dotychczasowy warunek producenta przy włączonym
zapisie lokalnym. PrestaShop wymaga istniejącej konfiguracji. Nie dodajemy równoległej
walidacji ani reguł kwalifikacji w nowym modelu domenowym.

Wiersz przedstawia oryginalną pozycję, własne SKU i tytuł kanału, cenę z planu,
rodzaj ceny, walutę, ilość, zgodny z planem roboczy rabat, konto i środowisko oraz
wynik kwalifikacji/uwagi. Bez planu cena pozostaje nieznana. Allegro: brutto,
PrestaShop: netto. Nie mieszamy sum brutto/netto i różnych walut. Istniejący
wynik PrestaShop dopuszczony przez obecny serwis opisujemy jako „Obsługa wyniku”,
a nie obietnicę nowego POST. Rejestry i blokady pozostają bez zmian.

Podgląd zawiera osobny wiersz dla każdego wybranego kanału danej pozycji. Liczniki
mówią o obsłudze w kanale, nie o liczbie unikalnych Produktów. Konto i pełne uwagi
są dostępne po wybraniu wiersza; wyszukiwanie i filtr operują wyłącznie lokalnie
na kopii, bez zmiany zaznaczenia/filtrów oryginalnej paczki.

GUI przechowuje tylko model prezentacji. Brak API, SQL, zadań w tle, zmiany cen,
wyników i migrowania bazy. Przycisk jest nieaktywny podczas operacji i po zmianie
sesji. Zamknięcie podglądu nie powoduje żadnej zmiany przygotowania lub wysyłki.

## Weryfikacja

Testy podglądu ceny po rabacie z planu i braku ceny przed przygotowaniem, osobnych
pól kanałów, istniejącego wyniku PrestaShop, zachowania ID i pominięć, lokalnego
wyszukiwania oraz braku żądań/zmian zakresu. Dotychczasowe testy potwierdzenia
wysyłki nadal sprawdzają domyślną odmowę i brak POST po odmowie.
