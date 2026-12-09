# 0.87 — Producenci: karty, wspólne KPI i inspector

Polecenie właściciela 01.12.2026: wdrożyć nowy wygląd modułu Producenci w rzeczywistym programie; KPI takie same jak w pozostałych modułach. Bez zmiany danych Producenta i schematu katalogu.

## Widok

- Cztery kafelki istniejącego komponentu `KafelekKPI`: wszyscy, aktywni, nieaktywni i rzeczywista liczba powiązanych produktów. Wspólna typografia, ikony, gradienty i wysokość. Liczniki dotyczą całego odczytu, niezależnie od filtrów.
- Lista kart zamiast wyglądu DataGrid, monogramy z rzeczywistych nazw, aktywność, liczby produktów, wersja rekordu. Podświetlenie wyboru, hover, klawiatura i menu kontekstowe pod prawym przyciskiem myszy.
- Wyszukiwanie po nazwie, trzy statusy i sortowanie A–Z / Z–A.
- Dwie regulowane kolumny 60/40. Inspector: nazwa, stan, liczba powiązanych produktów, WWW, wersja i ID z kopiowaniem. Przyciski Edytuj / Pokaż produkty pozostają widoczne na dole, szczegóły przewijają się niezależnie.
- Pokaż produkty otwiera istniejący katalog z filtrem po ID producenta, także przy identycznych nazwach. Dodawanie, edycja, konflikt wersji i dezaktywacja zachowują dotychczasowe reguły.
- Pusta instalacja wyświetla zero producentów; brak odczytu pozostaje kreską. Błąd odczytu zachowuje poprzednie dane z wyraźnym komunikatem. Brak producentów lub wyników czyści inspector.

## Granice dostępnych danych

Rejestr przechowuje nazwę, aktywność i stronę WWW. Nie przechowuje logo, kraju, telefonu, e-maila, dat aktualizacji ani powiązań dokumentów GPSR. Nie tworzymy tych pól, dokumentów, statusu zgodności lub nazw producentów na podstawie obrazu. Monogram nie jest pobranym logo. Wersja rekordu nie udaje daty aktualizacji. Producent i PodmiotGPSR pozostają odrębnymi rolami. Dokumenty GPSR są jawnie niedostępne, a opis informuje o braku kontroli zgodności. Usuwanie i duplikowanie producentów nie zostało dodane; istniejącą dezaktywację wykonuje się w Edytuj.

## Technika i weryfikacja

Jeden odczyt agregujący `COUNT` po rzeczywistym `producent_id`, bez wczytywania całego katalogu Produktów, migracji, zapisów lub kopii bazy. GUI korzysta z portu przypadku użycia, bez SQL. Obecny model, identyfikatory i formularz zachowane. Jasny i ciemny motyw oraz węższy widok; natywne zrzuty na izolowanych danych. Testy obejmują puste dane, liczniki, nieaktywnych, brak przypisania, filtrowanie, przejście po ID, stare odpowiedzi/błędy, zachowanie wyboru i widoczność akcji po zmianie motywu. Odbiór Windows pozostaje do sprawdzenia na urządzeniu użytkownika.
