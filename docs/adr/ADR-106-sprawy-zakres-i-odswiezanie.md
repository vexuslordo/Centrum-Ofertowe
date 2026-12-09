# ADR-106 — sprawy posprzedażowe, zakres zamówień i odświeżanie czatu

Polecenia właściciela z 23.11.2026: zwroty, reklamacje i otwarte dyskusje
w Wiadomościach; opcja 1 dnia i wybór zakresu przy KPI zamówień; automatyczne
odświeżanie czatu co 10 minut z konfigurowalnym interwałem.

## Read modele spraw

Nowy przypadek użycia OdczytajSprawyAllegro i port APISprawAllegro. Osobny
adapter tłumaczy beta v1 Allegro: GET /order/customer-returns i szczegóły,
GET /sale/issues i szczegóły oraz GET /sale/issues/{id}/chat.
Zakresy i kontrakty sprawdzono w oficjalnym OpenAPI Allegro. Nie zmieniamy
Accept dla dotychczasowych ofert ani centrum wiadomości public v1.

Zwroty wymagają istniejącego orders:read. Reklamacje i dyskusje opcjonalnego
allegro:api:disputes, domyślnie wyłączonego także w starych połączeniach.
Checkbox ma informację, że Allegro nadaje również uprawnienia zapisu, ale
VexLab korzysta tu wyłącznie z GET. Flaga jest zapamiętywana w dotychczasowym
szyfrowanym magazynie, bez zmiany jego wersji i z kontrolą typu.

Reklamacje: CLAIM_SUBMITTED, CLAIM_ACCEPTED, CLAIM_REJECTED. Otwarte dyskusje:
DISPUTE_ONGOING oraz DISPUTE_UNRESOLVED (oznaczone w interfejsie jako
nierozwiązane). Zamknięte dyskusje są wyłączone z tej kategorii. Filtry statusu
są wysyłane do Allegro i sprawdzane przy mapowaniu rodzaju sprawy.

Sprawy nie są klasyfikowane po tekście zwykłych wiadomości. Rzeczywiste ID
zamówienia, numer sprawy, statusy, terminy, pozycje i przesyłki pochodzą z API.
Nie tworzymy Klienta, lokalnego CRM ani domniemanego połączenia po loginie.
Korespondencja rozróżnia kupującego, sprzedawcę, Allegro, system i magazyn;
brak loginu wpisu systemowego jest obsługiwany jawnie. Nazwy załączników bez
pobierania plików. Dane bankowe, adresy i e-mail nie są potrzebne w tym widoku
ani utrwalane. DTO ukrywają dane klientów/treści w repr.

## GUI i prywatność

Osobny panel źródła wewnątrz tej samej zakładki Wiadomości, uruchamiany przez
Zwroty/Reklamacje/Otwarte dyskusje. Listy mają doładowywanie, filtr lokalny,
liczniki wczytanych wpisów i jawne ponowienie po błędzie. Szczegóły i historia
są pobierane dopiero po wyborze. Brak odczytu nie jest zamieniany w zero.

Własne generacje listy i szczegółów odrzucają spóźnione wyniki po zmianie
rodzaju, wyboru lub sesji. Zmiana konta/zamknięcie czyści treści i listy.
Dane tylko w RAM; brak SQLite, migracji lub nowego agregatu domenowego.
Brak decyzji o zwrocie pieniędzy, przyjęciu/odrzuceniu reklamacji, zamykaniu
dyskusji i wysyłaniu odpowiedzi w tym przyroście odczytu.

## Zakres KPI zamówień

Wspólny wybór 1, 3, 5, 7, 10, 30, 90, 365 dni przy KPI i na liście.
1 dzień oznacza ostatnie 24 godziny, zgodnie z dotychczasowym kroczącym
zakresem dni. Domyślnie nadal 30 dni. Zmiana przez użytkownika pobiera
odpowiedni raport, a obie kontrolki są zsynchronizowane. Tytuł obrotu i jego
okres są aktualizowane dopiero po udanym odczycie. Nie podpisujemy starego
raportu nowym zakresem podczas oczekiwania lub błędu.

Obrót ma opcjonalny parametr dni, domyślnie 30 dla zgodności. Wymaga pełnego
zakresu raportu. Bez anulowanych, bez potrąceń/zwrotów, bez mieszania walut
lub kursów; zachowuje dotychczasową regułę, zmienia się wyłącznie okres.

## Automatyczny odczyt

Domyślnie 10 minut. Dostępne Wyłączone, 1, 2, 5, 10, 15, 30, 60 minut.
Preferencja techniczna jest zapisywana przez PowlokaAplikacji i istniejący
port magazynu QSettings, z domyślną wartością 10 dla starych instalacji.
GUI nie wykonuje SQL ani zapisu ustawień bezpośrednio. Po błędzie zapisu
aktywny wybór wraca do poprzedniej wartości.

Timer odczytuje tylko widoczny, wybrany czat/sprawę, pomija trwające zadanie,
brak konta i wyłączony interwał. Nie wysyła odpowiedzi ani nie czyści edytora.
Pozostaje bieżąca strona historii. Zamknięcie zatrzymuje timer, zmiana sesji
czyści dane i wznawia plan dla aktualnego połączenia. Główna zakładka i okno
z zamówienia korzystają z tej samej zapamiętanej preferencji.
