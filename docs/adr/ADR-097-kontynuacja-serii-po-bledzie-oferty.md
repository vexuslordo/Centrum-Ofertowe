# ADR-097 — kontynuacja serii po błędzie pojedynczej oferty

Status: zaakceptowane wymaganie właściciela, 20.11.2026.
Źródło: „jeśli pojawi się jakiś błąd podczas przesyłania jednej oferty to wrzuć ją
 do odpowiedniej kategorii i kontynuuj dalej”. Towarzyszy poleceniu jednego widoku
Nowych ofert i zachowania Clean Code.

## Decyzja

Przebieg partii jest osobnym przypadkiem użycia, bez Qt. Każdy SKU otrzymuje wynik.
Błąd danych/zdjęcia/planu trafia do Do poprawy, odrzucenie Allegro do Odrzucono,
niepotwierdzony odczyt lub konflikt wcześniejszej próby do Wymaga sprawdzenia
albo Wynik nieznany. Następne niezależne SKU są obsługiwane dalej.
Kontrola duplikatów odbywa się przed tworzeniem dla konkretnej oferty;
błąd odczytu jednego kandydata nie gubi wyników całej partii.

Wcześniejszy niepewny wynik nadal blokuje ponowne utworzenie TEGO SKU.
Nie usuwa się rezerwacji, nie ponawia POST i nie odblokowuje niczego automatycznie.
Sprawdź wyniki wysyłki pozostaje wyłącznie odczytem.

Błąd wspólnego połączenia/autoryzacji/uprawnień, limit konta, awaria Allegro,
brak trwałego rejestru, niepewna odpowiedź na nowy POST lub awaria lokalnej bazy
wstrzymuje dalsze zapisy. Pozostałe pozycje otrzymują Wstrzymano z przyczyną.
Zatrzymanie przez operatora i zmiana konta zachowują dotychczasowe zabezpieczenia.

Przygotowanie katalogu lokalnego zbiera błędy poszczególnych zdjęć/danych.
Poprawne produkty zapisuje się z jedną kopią bezpieczeństwa i jedną transakcją.
Savepoint cofa wyłącznie wiersz z rozpoznanym błędem danych; awaria techniczna
wycofuje całą transakcję i blokuje POST. Zwykły import katalogu nadal jest atomowy.
Nie zmienia się schematu bazy, limitu 500 produktów i 128 MiB na lokalną partię.
Nie nadpisuje się istniejących danych z innym EAN.

## Walidacja

Testy: kontynuacja po HTTP 422, błędzie zdjęcia, konflikcie odczytu duplikatu
oraz niepewnym odczycie z zachowaniem rejestru i bez ponowienia POST;
wstrzymanie po błędzie wspólnego dostępu/trwałości; pojedyncza kopia,
częściowy zapis prawidłowych produktów, rollback wiersza i całej transakcji.
Wysyłka nadal wymaga dotychczasowego potwierdzenia konta i zakresu.
