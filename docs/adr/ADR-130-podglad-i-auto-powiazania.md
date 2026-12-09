# ADR-130 — podgląd i automatyczne powiązania zamówień klienta

Status: zatwierdzone poleceniem właściciela, 05.12.2026.

## Cel i zakres

Wybór rozmowy w lewej liście wyświetla podgląd zamówienia na środku skrzynki.
Przycisk podglądu otwiera pełną kartę klienta z wybranym zamówieniem. Podwójne
kliknięcie na liście także otwiera kartę. Właściciel zlecił automatyczne
powiązania i pełną kartę według nowej referencji: podsumowanie/KPI, kupujący,
dostawa, płatność, produkty i wiadomości. Wysyłka nadal odłożona: szkice w RAM.

## Model i porty

Dotychczasowe WatekAllegro, ZamowienieAllegro i lokalny KontekstRozmowy.
Nie powstaje konkurencyjna kartoteka klienta lub zamówienia. Nowy przypadek
użycia dopasuj_automatycznie pobiera stronę 20 zamówień przez istniejący port
filtrowany loginem, weryfikuje pełne szczegóły wszystkich zwróconych ID,
kanoniczność ID, login, obecność i zgodność identyfikatora kupującego oraz
zapamiętane powiązania. Po pełnej weryfikacji strona jest zapisywana atomowo
przez MagazynPowiazan.zapisz_wiele. Dodatkowo adapter odrzuca konflikt
identyfikatorów w transakcji, także przy współbieżnym zapisie.

Nie ma zapisu do Allegro ani nowych uprawnień, schematów lub migracji.
Katalog13/GPSR1/powiązania1 pozostają. Sidecar przechowuje te same minimalne
identyfikatory i hash loginu, bez kontaktów, treści zamówień i rozmów.
Zapis jest idempotentny, odizolowany według środowiska, konta, wątku i rozmówcy.
Błąd odczytu/weryfikacji/zapisu nie pozostawia częściowo dopasowanej strony.
Wygasła sesja i brak uprawnień blokują operację.

## UI i asynchroniczność

Nowy podgląd używa istniejącej karty kontekstu: kwota, statusy, produkty,
data i dostawa, lista zamówień, kolejne strony oraz ponowienie błędu.
Nie skanujemy całego konta ani nie dopasowujemy nazw, adresów lub e-maili.
Automatycznie zapisywana jest każda wczytana strona klienta; dalsze strony
są dostępne przez Więcej. Odpowiedzi starego wyboru/sesji nie zmieniają UI.
Szczegóły tylko w pamięci, czyszczenie po zmianie konta/sesji i filtrów.

Pełna karta ma wspólny komponent KafelekKPI, trzy kolumny i prawdziwe dane
odczytu. Podgląd wiadomości pokazuje tę samą historię co kontroler rozmowy;
przycisk otwiera większy czat i szkice tej karty. Niezależne szkice i sesyjny
powrót po zamknięciu karty zachowane. Zamknięcie karty zamyka jej czat.
Brak historii zdarzeń, zdjęć, EAN, dokumentów i analizy AI w aktualnym odczycie
nie jest zastępowany demonstracyjnymi danymi lub udawanymi akcjami.

Istniejące ręczne wiązanie/odłączanie zachowane. Ręcznie odłączone ID są
pomijane przez automatyczne odświeżenia otwartej karty do jej zamknięcia;
następny nowy odczyt podglądu może ponownie dopasować zamówienia zgodnie
z włączonym automatycznym procesem. Odczyt w tle i lokalny zapis dotyczą
uchwyconego kontekstu konta, nigdy aktualnie wybranego później klienta.

## Kontrole

Trwałość/idempotencja, konflikt tożsamości i brak częściowego zapisu,
rzeczywisty rollback SQLite, zmiana wyboru/sesji i późne odpowiedzi,
stronicowanie i przejście do dokładnie wybranego zamówienia, szkice,
kopiowanie ID, zamykanie czatu, obydwa motywy i 1366×768 / 1536×1024.
Wyniki końcowe w instrukcji przyrostu.
