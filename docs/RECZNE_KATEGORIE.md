# Ręczne kategorie nowych produktów — roboczo po 0.103.19

Właściciel zaproponował usunięcie automatycznego doboru kategorii po kolejnym
HTTP429 podczas przygotowania paczki. To nowsza dyspozycja niż automatyczne
przypisania z ADR-134 i późniejsza kontynuacja limitowanych propozycji.

Usunięto przycisk Dobierz kategorie przez Allegro z konfiguratora i menu trybu
zaawansowanego, jego zbiorczy przypadek użycia i okno akceptacji propozycji.
Dawne wewnętrzne wywołanie GUI nie wykonuje już zapytań i pokazuje instrukcję
ręcznego wyboru. Przygotowanie nowych szkiców nigdy nie wywołuje wyszukiwania
kategorii na podstawie tytułu, także po wczytaniu starego punktu roboczego z
ustawieniem automatycznego doboru.

Pozostaje:

- Dopasuj produkt po EAN: wybór jednoznacznego, istniejącego produktu katalogowego.
  Jego kategoria pochodzi z produktu katalogowego, a nie z sugestii tytułu.
- Ręcznie wybrany produkt ma pierwszeństwo. Niejednoznaczny EAN wymaga wyboru.
- Nowy produkt w Allegro: użytkownik sam wyszukuje i zatwierdza kategorię.
  Zastosowanie kategorii do wybranego zakresu pozostaje jawną, domyślnie odznaczoną opcją.
- Różne ręczne kategorie w jednej paczce oraz dotychczasowe grupowanie parametrów.
- Dopasowanie istniejącego katalogu przed zapisem i po pewnym422; bez ponawiania
  niepewnego POST i bez przekierowania już zarejestrowanej próby.

Jeżeli produktu nie znaleziono po EAN i brak kategorii, pozycja wymaga ręcznego
wyboru. Brak lub nieprawidłowy identyfikator kategorii blokuje przygotowanie
nowego produktu przed pobraniem metadanych. Istniejące przypisania i parametry
nie są kasowane. Także wcześniejsze, zapisane przypisania automatyczne pozostają
w danych roboczych: użytkownik powinien sprawdzić je i zmienić ręcznie, jeśli
były nieprawidłowe. Nowa wersja nie zgaduje ich pochodzenia i ich nie nadpisuje.

Usunięcie serii matching-categories ogranicza liczbę zapytań, ale nie usuwa
limitów Allegro: wyszukiwanie katalogowe, parametry, GPSR i zapis ofert nadal
korzystają z API. HTTP429 nadal wymaga odczekania. Ręczne wyszukiwanie kategorii
po kliknięciu użytkownika pozostaje dostępne; nie jest wykonywane dla całej paczki.

Schemat punktu roboczego pozostaje zgodny. Pole automatyczny steruje obecnie
wyłącznie dopasowaniem katalogowym; nie uruchamia przypisywania nowych kategorii.
Nie ma migracji SQLite ani nowych zależności. Zmiana jest robocza; bez nowej
paczki do osobnego polecenia.

Testy dostosowano do nowej dyspozycji: brak wywołań sugestii w przygotowaniu,
ręczne różne kategorie i izolacja parametrów, brak kategorii z wyłączonym lub
włączonym dopasowaniem, zachowanie dawnych przypisań, jawny zakres ręcznego
wyboru, katalog po EAN i blokady zapisanej/niepewnej próby. Rzeczywisty adapter
z syntetycznym transportem przygotowuje trzy różne ręczne kategorie równolegle,
bez matching-categories i bez POST. Bez zapisów na koncie użytkownika.
