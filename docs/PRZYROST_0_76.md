# 0.76 — spokojne przygotowanie paczki Allegro

Na polecenie właściciela z 21.11.2026 zmiana ustawień nie uruchamia ponownie
sprawdzania całej paczki. GPSR, VAT, waluta, ilość, przelicznik, kategoria,
produkt i parametry pozostają zmianami roboczymi. Dotychczasowa gotowość
jest unieważniana. Po zakończeniu edycji kliknij **Przygotuj do wysyłki**.
To uruchamia pełne sprawdzenie. Wysyłka szkiców nadal wymaga osobnego
potwierdzenia; uruchomienie sprzedaży pozostaje osobnym działaniem.

W lewym panelu są osobne akcje **Produkt z katalogu** oraz
**Nowy produkt w Allegro…**. Gdy produktu nie ma w katalogu, wybierz drugą,
wskaż kategorię i uzupełnij parametry. To przygotowuje definicję produktu;
nie tworzy go na Allegro podczas edycji.

Formularze mogą pobierać metadane wskazanej kategorii lub produktu oraz
słowniki VAT/GPSR. Nie oznacza to walidacji paczki ani gotowości do wysyłki.
Metadane są przechowywane tylko w pamięci bieżącego przygotowania.
Zmiana kategorii lub produktu wymaga właściwych metadanych. Zmiana konta
unieważnia sesję edycji. Wynik opóźnionego pobrania nie otwiera formularza
innego wiersza.

Zachowane są wyniki utworzonych i niepewnych ofert, identyfikatory Allegro,
blokady duplikatów oraz odrzucenia wymagające poprawy. Kontynuacja po błędzie
pojedynczego SKU działa jak wcześniej. Bez zmian API, domeny, SQLite,
schematów danych i zależności. Nie wykonano rzeczywistej wysyłki w testach.

## Weryfikacja

Kontrole statyczne projektu i pełen zestaw testów z osobnymi procesami GUI;
przy zmianie oczekiwanego przebiegu testy edycji jawnie uruchamiają końcowe
przygotowanie. Audyt zależności produkcyjnych i developerskich. Dodatkowo
instalacja offline z ZIP i testy regresji na rozpakowanym wydaniu.
Renderowanie obu motywów przy 1366×768, 1920×1080, 2560×1440 i 3440×1440.
Nie wykonano odbioru Windows/DPI ani rzeczywistych zapisów w Allegro.
