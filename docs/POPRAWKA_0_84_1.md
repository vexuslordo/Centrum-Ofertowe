# 0.84.1 — parametry całej paczki przy pierwszym otwarciu

Poprawka zgłoszona przez właściciela 24.11.2026. W Nowych ofertach można
zaznaczyć całą paczkę i od razu otworzyć Parametry, bez wcześniejszego
otwierania formularza pojedynczego produktu i ponownego zaznaczania ofert.

Przy pierwszym otwarciu pobierane są metadane kategorii/produktu. Kontrola
wyniku porównywała również aktywny wiersz tabeli. Dla operacji masowej była
to nadmiarowa zależność: zmiana fokusu mimo niezmienionego zaznaczenia
zatrzymywała otwarcie formularza. Po wypełnieniu cache przy pojedynczym
produkcie problem był omijany, ponieważ nie było kolejnego odczytu metadanych.

Formularz masowy nadal wymaga niezmienionego zakresu zaznaczenia i ustawień.
Aktywny wiersz jest nadal sprawdzany przy edycji pojedynczej. Zachowane
ograniczenia kategorii/trybu produktu oraz blokady dla ofert już utworzonych
lub z niepewnym wynikiem. Sposób stosowania zaznaczonych parametrów,
odrębne SKU/EAN i ceny poszczególnych ofert pozostają bez zmian.

Otwarcie parametrów pobiera wyłącznie metadane; nie waliduje całej paczki,
nie tworzy planów gotowych do wysyłki i nie wysyła szkiców do Allegro.
Nie zmieniono danych użytkownika, modelu, endpointów ani schematu bazy.

Weryfikacja: test 200 ofert przed pierwszą walidacją, bez aktywnego wiersza
na początku i ze zmianą fokusu podczas odczytu; pojedyncze pobranie wspólnej
kategorii. Testy odrzucenia po zmianie zaznaczenia/ustawień oraz dotychczasowe
testy edycji pojedynczej, zmiany konta, masowych parametrów i walidacji
wyłącznie na końcu. Testy korzystają z syntetycznych danych i atrap API.
Odbiór Windows/DPI pozostaje ręczny.
