# 0.84 — zwroty, reklamacje, dyskusje oraz zakres i odświeżanie

## Nowe źródła w Wiadomościach

Przyciski **Zwroty**, **Reklamacje** i **Otwarte dyskusje** otwierają dane
rzeczywistego konta Allegro w tej samej zakładce. Listy doładowują wpisy,
pozwalają filtrować wczytane dane i odświeżać. Wybór sprawy odczytuje
szczegóły, w tym status, numer, kupującego i ID zamówienia.

- Zwroty: pozycje, ilości/ceny z walutą, podane powody oraz numery przesyłek.
- Reklamacje: status, termin decyzji, opis, oczekiwania, załączniki jako nazwy
  oraz korespondencja i wpisy systemowe.
- Otwarte dyskusje: dyskusje w toku i oznaczone jako nierozwiązane, z ich
  rzeczywistym statusem; zamknięte nie należą do tego filtra. Dostępna historia.

To odczyt: nie uruchamia zwrotów pieniędzy, akceptacji/odrzucenia reklamacji,
wysyłania odpowiedzi, pobierania plików ani zmiany statusu. Brakujące dane
pozostają brakujące, liczniki obejmują tylko wczytane wpisy.

## Uprawnienia

Dla zwrotów wystarcza **allegro:api:orders:read** — dotychczasowy odczyt
zamówień. Checkbox opisany teraz jako Odczyt zamówień i zwrotów.

Dla reklamacji i dyskusji:

1. W konfiguracji aplikacji Allegro udostępnij **allegro:api:disputes**.
2. VexLab → Integracje → Allegro: zaznacz **Odczyt reklamacji i dyskusji**.
3. Kliknij Zmień uprawnienia i ponownie zatwierdź zgodę w Allegro.

Allegro nadaje wspólny zakres odczytu/zapisu, VexLab używa tutaj wyłącznie
odczytu. API spraw jest w wersji beta Allegro. Dotychczasowe wiadomości
nie wymagają nowej zgody, jeśli nie uruchamiasz nowych źródeł.

## Zamówienia i KPI

Przy kafelkach jest **Zakres KPI i zamówień**. Dostępne 1, 3, 5, 7, 10, 30,
90 i 365 dni. Ten sam zakres jest widoczny także w dotychczasowym filtrze
listy. Wybór odczytuje zamówienia dla tego okresu; liczniki oraz obrót odnoszą
się do tego samego pełnego raportu. 1 dzień to ostatnie **24 godziny**.
Domyślny zakres 30 dni pozostaje bez zmian. Waluty nadal wybierane osobno,
bez przeliczeń, obrót przed potrąceniami i zwrotami, bez anulowanych zamówień.

## Odświeżanie czatu

W Wiadomościach wybierz **Auto: …**. Domyślnie odczyt co **10 minut**,
opcje: wyłączone, 1, 2, 5, 10, 15, 30, 60 minut. Wybór jest zapamiętywany.
Odświeżany jest widoczny i wybrany czat lub szczegóły sprawy. Bez wyboru,
w ukrytej zakładce i podczas trwającego odczytu timer nie dodaje żądania.
Szkic i notatka pozostają zachowane; automat niczego nie wysyła.

## Weryfikacja

Testy kontraktów beta, uprawnień, szyfrowanego zapisu zgody, statusów,
chronologii zakresu, błędnych odpowiedzi i braku częściowego/obcego wyniku.
Testy GUI kategorii, spóźnionych callbacków, zmiany konta, zakresu 1 dnia,
obrotu wybranego okresu oraz interwałów i zachowania szkicu. Renderowanie obu
motywów w czterech rozdzielczościach, pełne kontrole projektu, audyt i czysty
ZIP. Wyłącznie dane syntetyczne w testach; Windows/DPI i rzeczywiste zgody
pozostają do ręcznego sprawdzenia. Brak migracji bazy i zapisu danych klientów.
