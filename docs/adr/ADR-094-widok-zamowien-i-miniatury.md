# ADR-094 — widok zamówień zgodny z przestrzenią ofert

Status: polecenia właściciela 2026-11-18: wygląd jak Oferty, polskie nazwy,
filtry, kafelki, kolory i miniatury. Zamówienia nadal w górnym podmenu Allegro.

Nagłówek z logo/kontem/połączeniem/ostatnim odczytem i skrótem do ustawień,
karty w tym samym stylu co Oferty. Liczniki kart dotyczą całego pobranego
zakresu, podpisane wprost. Lista filtruje status zakupu, realizację, płatność
i wyszukiwane dane; szybkie widoki to konkretne kody źródłowe jednego kanału.
Brak wspólnego mapowania stanów Allegro/PrestaShop. Polskie tłumaczenia kodów
są etykietami protokołu, nie rekordami biznesowymi ani zmianą danych Allegro.

Osobny odczytowy stan płatności w przypadku użycia: wpłata pokrywa dodatnią
wartość w tej samej walucie = Opłacone, mniejsza dodatnia = Częściowo opłacone.
Bez dowodu wpłaty pobranie pozostaje Za pobraniem, zakup w trakcie = oczekiwanie,
pozostałe = Brak potwierdzenia wpłaty. Brak porównania różnych walut. Gotowość
zamówienia do obsługi nie oznacza potwierdzenia wpłaty. Anulowanie nie kasuje
informacji o wcześniejszej wpłacie i nie stanowi potwierdzenia zwrotu pieniędzy.

Pozycja DTO zachowuje ID oferty, bez zapisu do bazy. Miniatura to aktualne
zdjęcie pierwszej oferty, nie dowód historycznego zdjęcia zakupu. Na żądanie
widocznych wierszy: GET product-offers/{id}, kontrola cyfrowego ID i zgodności
odpowiedzi, obraz przez dotychczasowy bezpieczny port PodgladZdjec/ObrazHTTPS.
Token Allegro nie trafia do hosta obrazu. Brak zdjęcia/odmowa/404 nie blokują
zamówień. Jedna partia do 4 obrazów, cache do 128 ikon 48px w RAM; reset po
odświeżeniu listy/zmianie konta. Nie pobieramy zdjęć wszystkich 20 000 zamówień.
Spóźniona odpowiedź po zmianie konta/raportu nie zasila cache.

Brak nowych migracji, statusów użytkownika i operacji zapisu w kanałach.
Przyciski działań nie udają nadania przesyłki lub zmiany realizacji. Dane
klientów i obrazy nadal w pamięci, bez trwałych rekordów biznesowych. Jawny eksport CSV jest osobną akcją użytkownika.
Testy płatności, filtrów, polskich etykiet, cache miniatur, sesji i nawigacji.


Uzupełnienie zakresu 2026-11-18: właściciel wskazał konkretną referencję 1:1.
Cztery karty, pięć zakładek, tabela/karty, checkboxy wszystkich wyników filtra,
stronicowanie, panel klienta i pozycji z aktualnym zdjęciem. Datę zakupu pobieramy
z boughtAt pozycji, nie updatedAt. Dane kontaktowe nie trafiają do bazy ani
logów. Zmiana konta usuwa również wyniki filtrów, wybór i szczegóły; odpowiedzi
starego wyboru zdjęcia są ignorowane po zamknięciu lub zmianie widoku wyniku.

Nowy port ZapisZamowien implementowany przez EksportZamowienCSV: wyłącznie
plik wskazany przez użytkownika, tryb tworzenia bez nadpisywania, UTF-8 BOM,
polskie kolumny, ochrona formuł, bez telefonu/e-maila/adresu. Warstwa GUI nie
importuje adaptera. Suma wartości z 30 dni nie łączy walut i nie deklaruje salda
ani przychodu po kosztach; niepełne dane dają brak wyniku. Nadawanie przesyłek,
etykiety i wysyłanie wiadomości przez API pozostają poza zakresem tego widoku.
