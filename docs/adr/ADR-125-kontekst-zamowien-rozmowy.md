# ADR-125 — trwały kontekst zamówień rozmowy i spójny widok spraw

Status: zaakceptowane poleceniami właściciela, 03.12.2026.

Właściciel zlecił wygląd zwrotów/reklamacji/dyskusji jak Wiadomości,
ciągłą historię oraz uruchomienie przypisania zamówienia do klienta rozmowy.
Na pytanie o trwałość odpowiedział: „Tak, zapamiętaj powiązanie”.

## Scenariusz i granice

Operator wybiera rozmowę i zamówienie jej kupującego, zatwierdza i widzi
powiązanie po ponownym uruchomieniu. Jest to lokalny kontekst rozmowy kanału,
nie nowy agregat Klienta lub Zamówienia ani zmiana kupującego w Allegro.
Wiele zamówień może być przypisanych do jednej rozmowy. Statystyki zakupów
klienta pozostają nieznane — liczba ręcznych powiązań ich nie zastępuje.

Port API odczytuje listę checkout-forms z filtrem buyer.login, po 20 pozycji,
bez pełnego skanu konta. Przed zapisem ponownie odczytuje konkretny checkout-form.
Sprawdza login zgodny z rozmową, ID zamówienia i niepusty buyer.id. Wątek
messaging/threads udostępnia login, nie stały buyer.id: nie dopowiadamy go.
Pierwsze ręczne powiązanie opiera się więc na zgodności loginu z obu odczytów.
Kolejne powiązania i podglądy muszą również zgadzać się z zapamiętanym buyer.id.
Brak danych, odmienny kupujący, wygasła sesja lub brak zgody blokuje zapis.
Nie jest to niezależna weryfikacja tożsamości poza danymi Allegro.

## Trwałość i transakcja

Osobny plik wiadomosci/powiazania.sqlite3, schemat 1. Przechowuje wyłącznie
środowisko, ID konta i wątku, SHA-256 loginu, ID zamówienia i kupującego.
Brak tekstu rozmów, adresów, cen, tokenów i całych odpowiedzi API.
Klucz obejmuje środowisko/konto/wątek/skrót loginu/zamówienie. Zapis jest
idempotentny i atomowy; kontrola zgodności buyer.id także w transakcji,
żeby równoległe przypisania nie mieszały kupujących. Odłączenie usuwa tylko
lokalny rekord. Odczyt braku pliku zwraca pusty wynik, bez tworzenia bazy.
Uszkodzony lub nieznany schemat nie jest nadpisywany. Wyjątki nie ujawniają danych.

Katalog Produktów pozostaje w schemacie13, biblioteka GPSR w1. Nie zmieniamy
ich migracji, nie tworzymy wielkich automatycznych kopii. Kopia samego katalogu
nie obejmuje tej relacji; do przeniesienia trzeba zachować także powyższy plik
przy zamkniętym programie. Przywracanie: zamknąć program, odtworzyć własną kopię
pliku; program nie wykonuje migracji w dół ani automatycznego kasowania błędu.
Utrata sidecaru usuwa wyłącznie lokalny kontekst, nie zamówienia Allegro.

## Prezentacja i I/O

GUI komunikuje się przez przypadek użycia/porty, bez SQL lub HTTP. Bootstrap
składa adaptery dla głównej zakładki oraz okna otwieranego z zamówień.
Wybór, lista, zapis, podgląd i odłączenie poza wątkiem GUI; komunikat po
potwierdzonym zapisie. Callback jest sprawdzany względem sesji i rozmowy.
Zapis zlecony przez operatora może ukończyć się po przełączeniu widoku,
lecz trafia wyłącznie do uchwyconego kontekstu i nie zmienia nowego widoku.

Sprawy zachowują rzeczywiste statusy i KPI z ADR-124. Karty i dymki zastępują
surowy podział historii na strony. Historia jest scalana po ID w kolejności
odpowiedzi API (OpenAPI nie deklaruje sortowania), bez zgadywania dat.
Przewinięcie w dół pobiera następny zakres, nie usuwa wcześniejszych wpisów,
nie przeskakuje do końca. Przycisk doładowania jest dostępny również przy
krótkiej historii i błędzie. Nie ma przycisków Poprzednie/Następne.
Treść zdalna jest escapowana; HTML/załączniki nie pobierają zasobów.

## Weryfikacja

Testy na tymczasowym SQLite: ponowne otwarcie, idempotencja, izolacja
konta/środowiska/rozmowy, odmienny kupujący, uszkodzony plik i brak kopii PII.
Testy transportu GET i filtrowania po loginie; testy natywnego GUI wyboru,
potwierdzenia, trwałości, podglądu/odłączenia, spóźnionych odpowiedzi,
scalania historii, błędu dalszej strony i zachowania przewinięcia.
Bez rzeczywistych klientów, kont i operacji zapisu Allegro.
