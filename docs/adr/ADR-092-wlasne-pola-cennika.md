# ADR-092 — własne pola cennika i profil użytkownika

Status: polecenie właściciela 2026-11-18. Właściciel wybrał osobne pola
„Model wydechu” i „Motocykl”, z nazwą produktu wybieraną z innej kolumny.
Doprecyzował: nazwy, układ i wartości mają być danymi użytkownika, bez
zakodowanego słownika typów produktów.

Nie dodajemy presetu ani produkcyjnych rekordów. Użytkownik sam nazywa
profil i pola, np. „Wydechy”, oraz mapuje każde pole na kolumnę XLSX/CSV.
Do 20 pól, unikalne nazwy do 80 znaków. Bez parsowania nazwy produktu,
odgadywania motocykla lub automatycznego dopasowania do katalogu pojazdów.
Dotychczasowe mapowanie nazwy, SKU, EAN, cen, opisu i dopasowań bez zmian.

Właścicielem własnych pól jest dokument cennika użytkownika, a nie Produkt
lub oferta Allegro. MapowaniePolaCennika i PoleCennika są DTO przypadków
użycia. Dane trafiają do JSON pozycji zachowanego cennika; opcjonalne pole
pola_cennika. Dotychczasowe dokumenty mają domyślnie pustą kolekcję.
Bez zmiany schematu SQLite i migracji Produktów. Odczyt strumieniowy używa
tych samych DTO. Zapisane profile JSON przechowują nazwy i indeksy kolumn
w danych użytkownika; dotychczasowe profile v1 nadal działają.

Pola widoczne w podglądzie nowego cennika i jako osobne kolumny dokumentu.
Nie są scalane z nazwą lub opisem produktu ani przesyłane do Allegro.
Przy dodawaniu produktów z dokumentu do katalogu własne pola pozostają
w źródłowym cenniku. Import bezpośredni produktów nie kopiuje tych pól
(edycja pól cennika dostępna w trybie biblioteki). Nie zmieniamy domeny
Produktu i nie zapisujemy ich jako Producenta ani modelu pojazdu.

Sprawdzenie: profil po restarcie, wartości i niezależna nazwa produktu,
zapis/odczyt cennika także strumieniowy, puste dane nowego użytkownika,
walidacja nazw/indeksów, zgodność starych dokumentów, rzeczywiste GUI.
