# ADR-128 — nowy układ i prowadzenie konfiguracji GPSR

Status: zaakceptowane poleceniem właściciela, 04.12.2026.

Właściciel zlecił implementację według pierwszej referencji: premium SaaS,
nagłówek, stepper, dwie kolumny, karty formularza, szablony, licznik znaków,
szybkie fragmenty i czytelną stopkę. Następnie doprecyzował „usuń ten zielony”:
w nowym formularzu stany ukończenia mają niebieski akcent i znak ✓, nie zielony.
Ta decyzja nie zmienia kolorów KPI i wyników wysyłki w pozostałej aplikacji.

## Scenariusz i pola

Operator konfiguruje GPSR, dostawę i warunki dla uchwyconego zestawu ofert.
SKU, EAN, ceny i ilości zachowują indywidualne ustawienia. Producent GPSR,
osoba odpowiedzialna, treść bezpieczeństwa, cennik/czas/lokalizacja oraz
zwroty/reklamacje/gwarancja/faktura nadal należą do UstawieniaSprzedazy
istniejącej konfiguracji kanału, nie do lokalnego Producenta lub Produktu.
Nie powstaje nowy agregat ani konkurencyjny model oferty. Listy pochodzą
z konta Allegro; GPSR i parametr kategorii Producent pozostają odrębne.

Zachowano wszystkie pola i jawne wyjątki Nie dotyczy oraz Brak dodatkowej
gwarancji. Domyślna lokalizacja z konta i opcjonalne własne pola działają
jak wcześniej; wyłączenie opcji nie kasuje wpisanego tekstu, lecz pomija go
w stosowanych ustawieniach. Zapis nadal weryfikuje bledy_pol_ustawien i
sprawdz_slowniki, a rodzic zabezpiecza wybór/stan ofert przed edycją.

## Nawigacja i prezentacja

Trzy rzeczywiste kroki, bez przykładowego postępu 40% lub fikcyjnych pięciu
sekcji. Stepper i pasek wynikają z kompletności 3 grup. Boczny panel pokazuje
stan pól bieżącego kroku i kieruje do wybranego pola. Bieżący krok ma mocniejsze
niebieskie podświetlenie, ukończone ✓. Braki są opisane przy polach i w stanie
formularza. „Formularz GPSR jest kompletny” potwierdza wypełnienie formularza,
nie zgodność prawną produktu. Zastosuj nadal uruchamia ostateczną walidację.

Dalej wskazuje pierwszy brak bieżącego kroku. Stepper pozwala swobodnie
przeglądać inne kroki. Zastosuj jest główną akcją ostatniego kroku; Anuluj,
Wstecz i Zapisz roboczo mają odrębne role. Brak automatycznej wysyłki ofert.
Długie formularze i panel boczny przewijają się niezależnie, stopka pozostaje
widoczna. Karty producenta/osoby układają się pionowo na małej szerokości.

## Szybkie wstawki i szablony

Pięć przycisków dodaje tekst dopiero po kliknięciu, z obsługą cofnięcia.
Teksty są przykładowymi fragmentami do dopasowania, nie domyślnymi danymi
produktu i nie automatycznym poświadczeniem bezpieczeństwa. Bateria,
chemikalia i dzieci mają treść warunkową. Licznik pokazuje rzeczywistą długość.
Wstawka przekraczająca 5000 znaków nie ucina poprzednich danych. Własny tekst
przekraczający limit pozostaje do poprawy i jest blokowany przy Zastosuj.
Edytor pozostaje PlainText zgodnie z kontraktem API, bez pozornych narzędzi HTML.

Istniejąca biblioteka własnych szablonów zachowuje odczyt, potwierdzany zapis
lub zastąpienie i usuwanie. Tylko układ kontrolek GPSR jest pionowy; inne
wykorzystania WyborSzablonu zachowują dotychczasowy układ.

## Zapis roboczy

Zapisz roboczo zapisuje osobny punkt powrotu w RAM rodzica przygotowania.
Klucz: środowisko + konto + uporządkowany zestaw SKU wskazanych ofert.
Może być niekompletny. Ponowne otwarcie tego zakresu w tej samej sesji
odtwarza robocze pola. Nie zmienia aktywnych ustawień paczki i nie akceptuje
formularza. Zastosuj po walidacji aktualizuje tylko wybrane oferty oraz usuwa
punkt roboczy. Anuluj nie stosuje zmian. Zmiana sesji czyści roboczą pamięć.

To nie zapis paczki na dysku ani odtworzenie po zamknięciu programu — zakres
tej funkcji jest opisany w komunikacie i podpowiedzi przycisku. Nie dodajemy
bazy, migrowania i kopii wielkiego katalogu tylko dla widoku formularza.
Schematy katalogu13/GPSR1/powiązań1 pozostają bez zmian. Zapis własnego szablonu
jest nadal trwały, odrębny od roboczego punktu formularza i od Zastosuj.

## Granice i błędy

Warstwa GUI tylko prezentuje istniejące DTO/walidację; bez SQL/HTTP/reguł
prawnych. Pobieranie list nadal przez dostarczony przypadek użycia w zadaniu
poza wątkiem GUI. Przy błędzie zachowuje wartości i oferuje ponowienie.
Spóźnione odpowiedzi po zamknięciu lub zmianie konta nie aktualizują widoku.
Zastosuj i zapis roboczy kontrolują aktualność sesji. Zmiana motywu jest
odroczona do pętli Qt; timery mają kontekst QObject i nie ożywiają zamkniętego UI.

## Sprawdzenia

Testy postępu 0/33/67/100, steppera, pierwszego braku, wyboru pola, fragmentów
z cofnięciem i limitem, roboczego zapisu/ponownego otwarcia/izolacji zakresu,
anulowania, sesji, błędu i spóźnionego odczytu, szablonów oraz kolorów bez zieleni.
Natywne rendery wszystkich 3 kroków w obu motywach przy 1536×1024, 1366×768,
760×640. Zachowane testy integracji słowników i payloadu oraz dotychczasowej
edycji wyboru. Tylko syntetyczne dane, bez prywatnych kont lub zapisów Allegro.
