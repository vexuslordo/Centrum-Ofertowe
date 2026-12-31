# VexLab — rejestr decyzji architektonicznych

Wersja 0.3 • 2026-11-02 • nowy rejestr decyzji samodzielnego projektu.

## 1. Zasady nowego rejestru

VexLab jest projektowane od zera. Ten rejestr nie dziedziczy dawnej numeracji i nie wymaga wyszukiwania ani uzupełniania wcześniejszych decyzji. Wymagania technologiczne i zakres domenowy wynikają z bieżącego zamówienia dokumentacji.

Nowe decyzje mają identyfikatory ADR-001 i kolejne. Propozycje P-xx, pytania Q-xx oraz konflikty K-xx pomagają przygotować decyzje; nie są automatycznie zaakceptowanymi ADR.

## 2. Początkowy rejestr nowych decyzji

| ID | Temat | Proponowane rozstrzygnięcie | Status |
|---|---|---|---|
| ADR-001 | Granice sześciu warstw | Graf importów z konstytucji i zewnętrzny bootstrap bez reguł biznesowych | Wdrożona decyzja techniczna etapu 2; [ADR-001](docs/adr/ADR-001-granice-warstw.md) |
| ADR-002 | Model domenowy | 16 bytów, konteksty i granice agregatów opisane w DOMAIN_MODEL | Proponowany; szczegóły P-02 |
| ADR-003 | Własność danych | Jawna macierz właścicieli pól i konfliktów synchronizacji | Proponowany; szczegóły P-03 |
| ADR-004 | Trwałość i migracje | Lokalna SQLite, jawne transakcje, wersjonowane migracje i odtwarzalne kopie | Proponowany; szczegóły P-04 |
| ADR-005 | Fluent UI | Wspólne tokeny i komponenty PySide6; QFluentWidgets warunkowo po ocenie licencji i zgodności | Proponowany; szczegóły P-05 |
| ADR-006 | Długotrwałe wykonanie | Trwałe Operacje, deduplikacja, uzgadnianie wyniku i outbox dla potrzebnych scenariuszy | Proponowany; szczegóły P-06 |
| ADR-007 | Sekrety | Magazyn Windows za portem; bez jawnych tokenów w bazie | Proponowany; szczegóły P-07 |
| ADR-008 | Typy podstawowe | Jawne ID, czas, pieniądze z walutą i wersja współbieżnej edycji | Proponowany; szczegóły P-08 |
| ADR-009 | Dystrybucja | Odtwarzalny pakiet Windows, kontrolowana aktualizacja i zachowanie danych | Proponowany; szczegóły P-09 |
| ADR-010 | Komunikacja | Wątek i Wiadomość z odrębnymi granicami zapisu po ocenie scenariuszy | Proponowany; szczegóły P-10 |
| ADR-011 | Środowisko | Wspierana wersja Pythona i przypięty, odtwarzalny zestaw zależności | Wdrożona decyzja developerska; [ADR-011](docs/adr/ADR-011-srodowisko.md) |

Każda pozycja ma temat, proponowany kierunek i powiązanie ze szczegółami poniżej. Status „proponowany” oznacza nową decyzję do przeglądu, nie brak dawnego dokumentu. Zatwierdzenie zapisać wraz z osobą, datą, uzasadnieniem i dowodami.
## 3. Wymagania potwierdzone w rozmowie

| ID robocze | Wymaganie | Miejsce rozwinięcia |
|---|---|---|
| W-01 | Windows, Python, PySide6, SQLite | Konstytucja, README |
| W-02 | Clean Architecture, DDD i sześć wskazanych warstw | Konstytucja |
| W-03 | Najpierw model; 16 głównych bytów | Model domenowy |
| W-04 | Produkt niezależny od platform; Oferta jest prezentacją | Model domenowy |
| W-05 | Rozdzielenie ról producent/dostawca/GPSR, kanał/konto/przewoźnik | Model domenowy |
| W-06 | Wspólny Fluent Design System, motywy, DPI, dostępność | System UI |
| W-07 | pytest, ruff, mypy, import-linter, bandit, pip-audit | AGENTS, konstytucja |
| W-08 | Brak danych biznesowych na nowej instalacji | Wszystkie moduły i roadmapa |
| W-09 | Bez implementacji funkcjonalności w tym zadaniu | AGENTS, README |
| W-10 | Nie nadpisywać zatwierdzonych dokumentów bez analizy; ZIP poza repo | README |

To śledzenie wymagań wejściowych; konkretne rozwiązania opisują nowe ADR powyżej.

## 4. Propozycje do decyzji

Właściciel decyzji we wszystkich wierszach: właściciel projektu — osoba nieustalona. Dla propozycji technicznych daty decyzji i odnośniki zatwierdzenia: brak. Wyjątek stanowi bezpośrednie wymaganie użytkownika dotyczące wyglądu UI-REF-01 i widocznych opcji, odnotowane w sekcji 9.

| ID | Temat i rekomendacja robocza | Alternatywy / konsekwencje | Bramka |
|---|---|---|---|
| P-01 | Graf importów i zewnętrzny bootstrap z konstytucji | Bootstrap w wyjątku warstwy; ryzyko zależności zwrotnych | Przed fundamentem |
| P-02 | Konteksty, agregaty i referencje z modelu | Inne granice po warsztacie; wpływ na transakcje | Przed schematem |
| P-03 | Macierz własności pól i konfliktów synchronizacji | Ręczne uzgadnianie lub jawne reguły per pole | Przed importem |
| P-04 | SQLite: lokalny plik, polityka zapisów, migracje i kopie | Dostęp bezpośredni lub biblioteka; WAL do pomiaru | Przed bazą |
| P-05 | UI: tokeny i komponenty, QFluentWidgets warunkowo | Własne komponenty PySide6 | Przed wyborem biblioteki |
| P-06 | Trwałe Operacje, outbox, deduplikacja i wznowienie | Prostsze wykonanie tylko dla lokalnych atomowych prac | Przed skutkami zewnętrznymi |
| P-07 | Magazyn sekretów Windows za portem | Inny zatwierdzony mechanizm; bez jawnych sekretów | Przed kontami |
| P-08 | Format ID, czasu, pieniędzy i wersji | Uzgodnić precyzję, strefy, jednostki i migracje | Przed utrwalaniem |
| P-09 | Pakowanie, aktualizacje i podpisywanie Windows | Narzędzia nieustalone; testy aktualizacji obowiązkowe | Przed dystrybucją |
| P-10 | Wątek i Wiadomość jako osobne granice zapisu | Jedna granica; koszt ładowania i blokad | Przed komunikacją |
| P-11 | Wersja Pythona i przypięty zestaw zależności | Wybrać na podstawie zgodności i cyklu wsparcia | Etap 1 |

## 5. Pytania otwarte

| ID | Pytanie | Ryzyko pozostawienia bez decyzji |
|---|---|---|
| Q-01 | Gdzie utworzyć repozytorium nowego projektu? | Brak wspólnego miejsca na kod i dokumentację |
| Q-02 | Jaki jest model licencji i dystrybucji aplikacji? | Nieuzgodnione warunki bibliotek i zasobów |
| Q-03 | Jaki zakres pierwszego przyrostu nowej aplikacji zatwierdzamy? | Rozbudowa wielu modułów przed ukończeniem podstawowego scenariusza |
| Q-04 | Które pola są własnością ERP, aplikacji i platform? | Ciche nadpisania danych |
| Q-05 | Warianty, zestawy, magazyn, płatności, zwroty — jaki zakres? | Ukryte rozszerzenie modelu |
| Q-06 | Jakie rodzaje Dokumentów i kto je wystawia? | Błędna numeracja i utrata historii |
| Q-07 | Jakie role GPSR, wymagane dane i odpowiedzialność weryfikacji? | Fałszywe zapewnienia zgodności |
| Q-08 | Jakie retencje, uprawnienia i zasady anonimizacji? | Niekontrolowane przechowywanie/usuwanie |
| Q-09 | Jedna instalacja czy wiele stanowisk/profili? | Nieodpowiednia topologia SQLite |
| Q-10 | Jaki sprzęt, wolumeny, wspierane wersje Windows i cele wydajności? | Niemożliwe do oceny kryteria odbioru |
| Q-11 | W jakiej kolejności wdrożyć wymagane Allegro i PrestaShop oraz jakie środowiska testowe wybrać? | Optymalizacja modelu pod przypadkowy konektor |

Pytania nie blokują przygotowania dokumentacji, lecz blokują zależne decyzje implementacyjne. Nie należy wypełniać ich losowymi danymi.

## 6. Konflikty i napięcia do rozstrzygnięcia

Poniższe pozycje to napięcia w nowym projekcie wymagające świadomego rozstrzygnięcia. Nie wynikają z wcześniejszej dokumentacji.

| ID | Strony zagadnienia | Propozycja rozstrzygnięcia | Status |
|---|---|---|---|
| K-01 | Sześć warstw i konieczność składania | Zewnętrzny bootstrap, bez reguł biznesowych | Wdrożone technicznie; ADR-001 |
| K-02 | Etap 6: moduły biznesowe przed etapem 7: przypadki użycia vs zakaz logiki w GUI | Etap 6 tylko układy i kontrakty; realizacja operacji dopiero przez etap 7; iteracja 6↔7 | Do zatwierdzenia |
| K-03 | Pusta instalacja vs chęć gotowego wyboru kanału | Techniczne konektory mogą istnieć w kodzie; rekordy biznesowe tworzy użytkownik | Do zatwierdzenia |
| K-04 | Szybka budowa Fluent UI vs nieustalone warunki QFluentWidgets | Prototyp za fasadą i decyzja licencyjna przed adopcją; alternatywa PySide6 | Do zatwierdzenia |
| K-05 | Prezentacja Produktu przez Ofertę vs konieczność historii transakcji | Referencja do Produktu w Ofercie; kontrolowany zapis historyczny w Zamówieniu nie jest konkurencyjną kartoteką | Do zatwierdzenia |

## 7. Weryfikacja QFluentWidgets

Stan sprawdzenia: 2026-11-01. [LICENSE gałęzi PySide6](https://raw.githubusercontent.com/zhiyiYo/PyQt-Fluent-Widgets/PySide6/LICENSE) zawiera GPL v3. [Producent](https://qfluentwidgets.com/pages/about/) i [oferta Pro](https://qfluentwidgets.com/pages/pro/) opisują wariant komercyjny. Nie ustalono umowy, kosztów, wersji docelowej i zgodności z planowaną dystrybucją. Decyzja P-05 pozostaje otwarta. Pełna bramka techniczno-licencyjna jest w [systemie UI](UI_UX_DESIGN_SYSTEM.md).

## 8. Cykl życia i szablon ADR

PROPOZYCJA statusów: proponowany → w przeglądzie → zaakceptowany / odrzucony; zaakceptowany może zostać zastąpiony lub wycofany z jawnym odnośnikiem.

Nowe pozycje ADR-012–ADR-016 opisano w sekcji 9. ADR-017 i ADR-018 dodano w sekcji 11. ADR-019–021 dodano w sekcji 12. ADR-022 dodano w sekcji 13. Kolejny wolny identyfikator to ADR-023. Numerów nie używać ponownie. Zaakceptowaną decyzję zmieniać przez nowy ADR z odnośnikiem do zastępowanej pozycji; zachować historię decyzji podejmowanych w tym projekcie.

```markdown
# [uzgodniony identyfikator] — [tytuł]

Status: proponowany
Data propozycji: [data]
Właściciel: [osoba/rola]
Źródła i wymagania: [odnośniki]

## Kontekst i problem
[konkretny scenariusz, ograniczenia i ryzyko]

## Rozważone warianty
[warianty z kosztami i konsekwencjami]

## Proponowana decyzja
[zakres, odpowiedzialności, wyjątki]

## Dowody i kryteria weryfikacji
[test, prototyp, pomiar lub dokument licencyjny]

## Migracja i odwracalność
[wpływ na dane, kompatybilność i powrót]

## Zatwierdzenie
[osoba, data i odnośnik; puste do decyzji]

## Powiązania
[zastępuje / zastąpiony przez / zależy od]
```

Przed zatwierdzeniem sprawdzić zgodność z modelem, grafem zależności, UI, migracjami i roadmapą. Po zatwierdzeniu uaktualnić dokumenty zależne i pozostawić ślad zmiany statusu.

## 9. Decyzje i zakres po przekazaniu wzorca UI-REF-01

Źródło: polecenie użytkownika „Zaktualizuj mi całość o wygląd i opcje które są na tem screenie. Program ma wyglądać tak” oraz [obraz referencyjny](assets/UI_REFERENCE.png). Nie poszukujemy dawnych decyzji. Wymagania wyglądu i widocznych funkcji są przyjęte bezpośrednio z tego polecenia; szczegółowe rozwiązania niewidoczne na obrazie pozostają propozycjami.

### ADR-012 — wygląd i mapa opcji UI-REF-01

**Status:** wymaganie użytkownika przyjęte do dokumentacji. **Źródło decyzji:** właściciel projektu w bieżącym poleceniu. **Zakres:** ciemny granatowy dashboard, menu, cztery KPI, pięć głównych akcji, tabela, ostatnie operacje, wykres, sześć szybkich akcji, integracje Allegro/PrestaShop i pasek stanu. Nie oznacza zatwierdzenia ceny, magazynu, dostawcy AI ani wersji środowiska ze zrzutu.

**Decyzja:** implementacja ma wiernie odtwarzać charakter i kompozycję referencji w PySide6. Zastępuje wcześniejszą dowolność układu i ogólną paletę UI. ADR-005 pozostaje propozycją technicznego sposobu realizacji, w szczególności wyboru QFluentWidgets; nie może podważać wymaganego wyglądu.

**Konsekwencje:** dodatkowe modele odczytu, komponenty i funkcje Cenników, mediów, AI, układów, edycji masowej, walidacji i kolejki; weryfikacja licencji zasobów; dane demonstracyjne nie trafiają do produkcji. **Dowód odbioru:** system UI, sekcja 23; porównanie przy 1536×1024 i testy interakcji. **Odwracalność:** zmiana kierunku wizualnego wymaga nowej instrukcji użytkownika, a nie lokalnej decyzji implementatora.

### ADR-013 — ceny, cenniki i dostępność

**Status:** proponowany. **Cel wymagany:** Cenniki, import, zmiana i synchronizacja cen oraz kolumna i masowa zmiana stanu. **Problem:** obraz nie definiuje właściciela danych, netto/brutto, walut ani źródła ilości.

**Propozycja:** macierz źródeł per pole i konto; cennik jako jawnie wersjonowane źródło po decyzji o agregacie; import → podgląd → akceptacja; tabela korzysta z projekcji określonego kontekstu. **Alternatywa:** cena wyłącznie na Ofercie, bez lokalnych Cenników — nie pokrywa pełnego wymaganego importu i wymaga uzasadnionego modelu cenników zewnętrznych. **Otwarte:** relacje Cennika, podatki, reguły marży i zaokrągleń, rezerwacje i magazyn. **Dowody:** model sekcja 9, testy duplikatów, konfliktu i walut. **Bramka:** przed utrwaleniem rozszerzeń cen/ilości.

### ADR-014 — media i wersjonowane układy ofert

**Status:** proponowany. **Cel wymagany:** galeria, miniatury, kreator, szablony i kopiowanie układu. **Propozycja:** referencje zasobów oddzielone od pliku; ograniczona struktura układu, wersja i podgląd; wspólny edytor dla wszystkich wejść. **Alternatywa:** dokument HTML jako układ — trudniejsza walidacja i izolacja niebezpiecznych treści; wymaga ograniczenia i sanitacji.

**Otwarte:** nowe agregaty zasobów/szablonów, przechowywanie, usuwanie nieużywanych plików, snapshot czy referencja wersji, ograniczenia platform. **Dowody:** kopiowanie bez ID/ceny/konta; zmiana szablonu nie aktualizuje bez ostrzeżenia aktywnych Ofert; test uszkodzonego pliku i niebezpiecznej treści. **Bramka:** przed migracją i edytorem układów.

### ADR-015 — opisy AI jako propozycja do akceptacji

**Status:** proponowany sposób realizacji wymaganej funkcji AI. **Propozycja:** port aplikacyjny i adapter dostawcy; wybrane fakty Produktu → propozycja tekstu → porównanie i akceptacja → aktualizacja wskazanego opisu. Bez bezpośredniej publikacji i bez sekretów w promptach. **Alternatywy:** model lokalny albo zewnętrzny; nie wybrano dostawcy.

**Otwarte:** model, koszty, limity, warunki przekazywania danych, retencja i możliwość działania offline. **Dowody:** odrzucenie nie zmienia domeny; brak AI daje czytelny stan konfiguracji; treść produktu udająca polecenie nie uruchamia narzędzi i publikacji; test niepotwierdzonych twierdzeń. **Bramka:** przed podłączeniem dostawcy i przesyłaniem danych.

### ADR-016 — dashboard jako spójne projekcje danych

**Status:** proponowany. **Cel wymagany:** KPI, wykres, ostatnie Produkty/Operacje i stany integracji. **Propozycja:** niezależne modele odczytu za portami przypadków użycia, z zakresem i czasem aktualizacji. Wielokontowy status Ofert jest projekcją, nie flagą Produktu. **Alternatywa:** jeden duży synchroniczny odczyt — zwiększa sprzężenie i ryzyko blokowania panelu.

**Otwarte:** metryka osi Y, zakres dat, znaczenie zmian procentowych, częstotliwość odświeżania i deduplikacja błędów. **Dowody:** brak danych nie udaje zera sprzedaży; brak mianownika nie daje procentu; awaria jednej platformy nie daje globalnego „Połączono”; nie mieszać walut; dostępna tabela pod wykresem. **Bramka:** przed funkcjonalnym odbiorem dashboardu i analityki.

## 10. Nowe napięcia i wymagania

| ID | Zagadnienie | Rozstrzygnięcie / dalszy krok |
|---|---|---|
| W-11 | Wygląd i opcje UI-REF-01 | Wymagane przez użytkownika; specyfikacja UI sekcje 15–23 |
| W-12 | Allegro i PrestaShop na ekranie | Obie integracje są w zakresie; kolejność wdrożenia nadal otwarta |
| K-06 | Pusta instalacja vs zapełniony dashboard wzorca | W produkcji pusto, test wizualny na izolowanych danych; układ pozostaje taki sam |
| K-07 | 16 bytów vs nowe pojęcia Cennika/mediów/szablonu | Zachować 16 głównych bytów; kandydatury nowych agregatów jawne w ADR-013/014 |
| K-08 | Dokładne menu wzorca vs dostęp do pozostałych bytów | Wymagane menu główne; proponowane zakładki drugiego poziomu, bez usuwania obszarów |
| K-09 | Etykiety 5.0, Python 3.10.12, 2 req/s i VexLabs vs realne metadane | Wzorzec położenia i stylu; wartości pochodzą z faktycznej konfiguracji, nie seedów |
| K-10 | Zielone kropki platform vs wiele kont i nieznany stan | Status zbiorczy z jawnymi szczegółami, stanem mieszanym/nieznanym |

K-06 i K-09 rozstrzygnięto dokumentacyjnie bez zmiany pustej instalacji i bez przejmowania danych z obrazu. Szczegółowy model K-07/08/10 jest propozycją powiązaną z odpowiednimi ADR. Brak tych rozstrzygnięć technicznych nie jest powodem do zastąpienia wymaganego wyglądu innym projektem.

## 11. Decyzje bieżącego przyrostu — 2026-11-02

| ID | Status i zakres | Pełna treść |
|---|---|---|
| ADR-001 / P-01 / K-01 | Odwracalna decyzja techniczna Codex na podstawie delegacji użytkownika; graf sześciu warstw i zewnętrzny bootstrap | [Granice](docs/adr/ADR-001-granice-warstw.md) |
| ADR-011 / P-11 | Lokalnie zweryfikowano 3.12.14/uv 0.12.23; rekomendacja dalsza: szereg 3.13, dokładny pin i Windows nadal otwarte | [Środowisko](docs/adr/ADR-011-srodowisko.md) |
| ADR-017 | Bezpośrednie polecenie właściciela: etapy 1–2, zastępujące dokumentacyjny zakres W-09 | [Zakres](docs/adr/ADR-017-zakres-pracy.md) |
| ADR-018 | Bezpośrednie polecenie właściciela: marka VexLab i nazwa użytkownika w profilu | [Nazwa](docs/adr/ADR-018-nazwa-i-uzytkownik.md) |

Q-01 jest spełnione przez istniejące repozytorium. Pozostałe modelowe P/Q/K
zachowują status propozycji; wdrożenie fundamentu nie stanowi ich akceptacji.
Nie wybrano właściciela cen, modelu magazynu, AI, zasad retencji ani licencji
produktu. Windows 11 x64 jest rekomendacją developerską; docelowa macierz
użytkowników wymaga uzgodnienia przed dystrybucją.

## 12. Przyrost lokalnego katalogu i GUI — 2026-11-02

| ID | Status i zakres | Treść |
|---|---|---|
| ADR-019 | Rozpatrzona konkretna propozycja pierwszego katalogu | [Scenariusz](docs/adr/ADR-019-pierwszy-katalog-propozycja.md) |
| ADR-020 | Wdrożony katalog; decyzje właściciela: SKU obowiązkowe, unikalne, ignoruje wielkość liter | [Katalog i SQLite](docs/adr/ADR-020-lokalny-katalog-i-sqlite.md) |
| ADR-021 | Wdrożona powłoka i odwracalne decyzje GUI; pełny odbiór UI otwarty | [Powłoka](docs/adr/ADR-021-powloka-vexlab.md) |

ADR-011 uaktualniono po rzeczywistej instalacji i testach Pythona 3.13.18,
PySide6 6.12.0 i uv 0.13.6. Odbiór na Windows pozostaje niewykonany.
P-04/P-08 są rozstrzygnięte technicznie tylko dla opisanego pierwszego
lokalnego Produktu i schematu 1; inne agregaty i relacje nie są zatwierdzone.

## 13. Producenci i opcjonalne przypisanie — 2026-11-02

[ADR-022](docs/adr/ADR-022-producenci-propozycja.md): właściciel wybrał
zero lub jednego producenta na Produkt. Wdrożono lokalny rejestr, edycję,
dezaktywację bez usuwania powiązań, wybór w Produkcie i migrację 1→2
z kopią. Nazwy nie stanowią globalnego klucza organizacji. Pozostałe relacje
Produktu i role Dostawca/GPSR nadal nie są rozstrzygnięte.

## 14. Kontynuacja 0.4 — 2026-11-02

- [ADR-023](docs/adr/ADR-023-przyszle-integracje.md): odłożone integracje, wspólny katalog i przyszłe przenoszenie Allegro → PrestaShop; kurierzy pozostają osobnym obszarem.
- [ADR-024](docs/adr/ADR-024-przeglad-i-eksport-katalogu.md): odwracalne decyzje techniczne przeglądu i CSV, bez nowych reguł modelu.

## 15. Przyszłe przekazywanie dokumentów — 2026-11-02

[ADR-025](docs/adr/ADR-025-dokumenty-subiekt-allegro.md): wymaganie właściciela
dotyczące łącznika Subiekt → Allegro po wydruku faktury/paragonu, bez trwałego
archiwum dokumentów. Wdrożenie odłożone; mechanizm wydruku, możliwości API
i zasady stanu technicznego wymagają weryfikacji przed realizacją.

## 16. Import paczki Produktów — 2026-11-02

[ADR-026](docs/adr/ADR-026-import-paczki-produktow-propozycja.md): właściciel
chce import wielu Produktów np. z cennika producenta, z wyborem Producenta.
Przygotowano konkretną propozycję procesu i bezpiecznego pierwszego zakresu;
przykładowy XLSX przeanalizowano, a właściciel zaakceptował jawne wykluczanie
konfliktów w podglądzie. Potwierdzono także uniwersalny zakres asortymentu;
dane cenowe i model dopasowań do pojazdów pozostają otwarte.
Minimalny zakres importu wdrożono w 0.5 zgodnie z ADR-027.

Właściciel uzupełnił ADR-026 o osobną listę „Do poprawy”: wykluczone wiersze
pozostają dostępne do późniejszej korekty i przypisania, także po restarcie.
Jest to etap importu, bez automatycznego nadpisywania gotowych Produktów.

Następny wolny numer: ADR-041.

Uzupełnienie ADR-023/026, 2026-11-02: właściciel wymaga przekazywania
lokalnych dopasowań do motocykli do PrestaShop i Allegro. Model szczegółowy
i mapowania pozostają do zaprojektowania; wymaganie nie oznacza wdrożenia.

Uzupełnienie ADR-023, 2026-11-02: właściciel zaakceptował pobieranie kategorii
z docelowego sklepu PrestaShop przy wysyłaniu ofert oraz rozdzielenie
kategorii sklepu i wspólnych dopasowań do motocykli. Funkcja niewdrożona.

## 17. Wdrożony import lokalny — 2026-11-02

[ADR-027](docs/adr/ADR-027-import-xlsx-i-bufor-korekt.md): przyrost 0.5,
XLSX/CSV, mapowanie kolumn, wybór producenta, atomowy zapis paczki, trwała
lista Do poprawy i jawne powiązanie zgodnego SKU bez nadpisywania Produktu.
Schemat 3 z kopią przed migracją. Nie wdraża cen ani dopasowań do pojazdów.

## 18. Katalogi partnerów przez API — 2026-11-02

[ADR-028](docs/adr/ADR-028-katalogi-api-dostawcow-i-producentow.md): wymaganie
właściciela pobierania baz produktów dostawców i producentów przez API.
Wdrożenie wymaga wskazania pierwszego partnera i jego kontraktu API;
nie rozszerza automatycznie zakresu o ceny i synchronizację magazynów.

## 19. Opisy, wielowalutowe ceny sugerowane i tłumaczenia — 2026-11-02

[ADR-029](docs/adr/ADR-029-opis-waluty-i-tlumaczenie.md): w 0.5.2 wdrożono
łączenie źródeł opisu i pełny podgląd. Właściciel potwierdził sugerowane
ceny sprzedaży oraz wskazał OpenAI API; koszt nie został zaakceptowany,
więc podłączenie płatnego API jest wstrzymane. Ceny nadal nie są importowane.

## 20. Przyrost 0.6 — 2026-11-02

- [ADR-030](docs/adr/ADR-030-ceny-sugerowane-i-czyszczenie.md): sugerowane ceny źródłowe,
  uzupełnianie braków po SKU, czyszczenie migawki z kopią i transakcją.
- [ADR-031](docs/adr/ADR-031-zdjecia-strony-producenta.md): adres jako dane użytkownika,
  kandydaci zdjęć po dokładnym SKU przez publiczny katalog Shopify, bez zaszytej domeny.
- Wielokrotny wybór i pierwsza masowa edycja producenta/opisu, z kopią i kontrolą wersji.

0.6 obejmuje również poprawkę opisu przygotowaną roboczo jako 0.5.2;
nie wydano jej osobno. AI nadal wstrzymane bez uzgodnionego kosztu.

## 21. Lokalna galeria — 2026-11-03

[ADR-032](docs/adr/ADR-032-lokalna-galeria-produktu.md): lokalne pliki,
podgląd, kolejność i usuwanie, z kopią oraz kontrolą wersji. Schemat 4 bez zmian.


## 22. Dopasowania do motocykli — zaakceptowane 2026-11-03

[ADR-033](docs/adr/ADR-033-dopasowania-motocykli-propozycja.md): opcjonalna
lista zero–wiele przy Produkcie, marka/model, roczniki i wariant.
Właściciel zaakceptował model odpowiedzią „tak” w rozmowie.
Wdrożenie 0.8: typ wartości Produktu, edytor, podgląd i migracja 4→5 z kopią.


## 23. Import dopasowań — 2026-11-03

[ADR-034](docs/adr/ADR-034-import-dopasowan.md): jawne mapowanie kolumn
modelu zatwierdzonego w ADR-033, podgląd i surowe dane w Do poprawy.
Schemat 6, bez nowych relacji modelowych lub automatycznego scalania SKU.


## 24. Lokalne szkice — propozycja

[ADR-035](docs/adr/ADR-035-lokalne-szkice-ofert-propozycja.md): konkretna
propozycja pierwszego zakresu Oferty, do decyzji właściciela. Bez zapisu
niezatwierdzonego modelu. Wymagany audyt 1.0 opisuje odrębny plan w roadmapie.


## 25. Gotowe oferty w ZIP — wymaganie właściciela

[ADR-036](docs/adr/ADR-036-paczki-gotowych-ofert-zip.md): osobny import
paczek gotowych ofert, format ZIP potwierdzony 2026-11-03. Struktura wewnętrzna
wymaga przykładu; funkcja niewdrożona. Nie utożsamiać z importem cennika.


## 26. Podgląd ZIP i profil użytkownika — 0.10

[ADR-037](docs/adr/ADR-037-podglad-zip-profile-i-logo.md): działający odczyt
i podgląd mapowanego JSON w ZIP, pliki profili użytkownika, bez migracji
i publikacji. Logo i paleta na jawne polecenie właściciela.
Docelowa wysyłka z ustawieniami wymaganymi przez API Allegro pozostaje
wymaganiem całego procesu (uzupełnienie ADR-036), nie wykonaniem tego wydania.


## 27. Zapamiętywanie układów — 0.11

[ADR-038](docs/adr/ADR-038-zapamietywanie-ukladow-paczek.md): uzgodnione
profile jako ustawienia użytkownika, rozpoznawanie po restarcie i uproszczony UI.
Bez zmiany schematu 6.

## 28. Cena odniesienia i kanały — wymagania 2026-11-04

[ADR-039](docs/adr/ADR-039-ceny-bazowe-i-kanalow.md): źródło bazowe wybrane
przez właściciela — aktualny cennik producenta. Ceny Allegro/PrestaShop
z API, kolory i różnice względem bazowej. Integracje nadal niewdrożone;
nie dodano pozornych odczytów lub cen.


## 29. Lokalna Oferta — zatwierdzenie 2026-11-05

[ADR-035](docs/adr/ADR-035-lokalne-szkice-ofert-propozycja.md) zatwierdzone
przez właściciela w zakresie 0.12 ZIP → trwałe szkice; relacja jeden
Produkt na szkic, wiele szkiców Produktu. Docelowo wysyłka do szkiców
Allegro, publikacja osobną akcją; integracja nadal przyszła.


## 30. Wizualny opis i sekcje — 0.13

[ADR-040](docs/adr/ADR-040-wizualny-edytor-opisu.md): polecenie właściciela
2026-11-05, opis z formatowaniem i edycja przez przeciąganie. Zapis w
istniejącym szkicu bez migracji schematu 7 i bez nadpisania Produktu.

- [ADR-041 — biblioteka cenników](docs/adr/ADR-041-biblioteka-cennikow.md).
- [ADR-042 — zdjęcia i podgląd oferty](docs/adr/ADR-042-podglad-oferty.md).

- [ADR-043 — porównanie i aktualność cenników](docs/adr/ADR-043-porownanie-i-status-cennikow.md).

- [ADR-044 — usuwanie Produktów ze szkicami](docs/adr/ADR-044-usuwanie-produktow-ze-szkicami.md).

- [ADR-045 — EAN w cenniku](docs/adr/ADR-045-ean-w-cenniku.md).

- [ADR-046 — aktualizacje cenników i preferencje](docs/adr/ADR-046-aktualizacje-cennikow-i-preferencje.md).

- [ADR-047 — profile układów cenników](docs/adr/ADR-047-profile-cennikow.md).

- [ADR-048 — szkice bez zakładania Produktów](docs/adr/ADR-048-szkice-bez-zakladania-produktow.md).

- [ADR-049 — miniatury katalogu na żądanie](docs/adr/ADR-049-miniatury-na-zadanie.md).

- [ADR-050 — stronicowany odczyt katalogu](docs/adr/ADR-050-strony-katalogu.md).

- [ADR-051 — strony pozycji Cennika](docs/adr/ADR-051-strony-cennika.md).

- [ADR-052 — przygotowanie odczytu GT](docs/adr/ADR-052-przygotowanie-odczytu-gt.md).

- [ADR-053 — sesja Allegro](docs/adr/ADR-053-sesja-allegro.md).

- [ADR-054 — pamięć połączenia Allegro](docs/adr/ADR-054-pamiec-polaczenia-allegro.md).

- [ADR-055 — podgląd szkicu Allegro](docs/adr/ADR-055-podglad-szkicu-allegro.md).

- [ADR-056 — przestrzeń Allegro](docs/adr/ADR-056-przestrzen-allegro.md).

- [ADR-057 — operacyjny Dashboard, agregaty i konfiguracja](docs/adr/ADR-057-dashboard-operacyjny.md) — 0.35, zakres istniejących odczytów.

- [ADR-058 — odczyt stanów ofert Allegro i liczniki konta](docs/adr/ADR-058-odczyt-ofert-allegro.md) — 0.36, bez operacji zapisu.

- [ADR-059 — lokalne propozycje edycji szkiców Allegro](docs/adr/ADR-059-propozycje-edycji-szkicow.md) — 0.37; zapis zdalny zablokowany brakiem potwierdzonego kontraktu.

- [ADR-060 — częściowy zapis szkicu Allegro](docs/adr/ADR-060-zapis-szkicu-allegro.md) — 0.38, kontrakt z przesłanego Swagger, bez publikacji.

- [ADR-061 — nowe szkice Allegro z ZIP](docs/adr/ADR-061-tworzenie-szkicow-z-zip.md) — 0.40, bez publikacji i zakładania Produktów.

- [ADR-062 — gotowe oferty JSON bez osobnego profilu](docs/adr/ADR-062-gotowe-oferty-json.md) — 0.40.1, odczyt bez zmian danych źródłowych.


ADR-063 — [Nowe produkty Katalogu Allegro](docs/adr/ADR-063-nowe-produkty-allegro.md),
wdrożenie polecenia właściciela 2026-11-13 w 0.41. Definicja produktu wraz
ze szkicem INACTIVE, jawny skutek katalogowy, wspólne parametry i deduplikacja.


ADR-064 — [Masowe przygotowanie Allegro](docs/adr/ADR-064-masowe-przygotowanie-allegro.md).
ADR-065 — [Wyszukiwanie konta i Wszystkie](docs/adr/ADR-065-wyszukiwanie-calego-konta.md).
Wdrożone na polecenie właściciela 2026-11-13, przyrost 0.42.


ADR-066 — [Kompletne dane szkicu, SKU i prostsze parametry](docs/adr/ADR-066-gotowy-szkic-allegro.md).
Wdrożenie poleceń właściciela 2026-11-13, przyrost 0.43.


ADR-067 — [VAT według krajów Allegro](docs/adr/ADR-067-vat-krajow-allegro.md).
Wdrożone w przyroście 0.44 na polecenie właściciela.


ADR-068 — [Prostsze przygotowanie ofert Allegro](docs/adr/ADR-068-uproszczone-przygotowanie-allegro.md).
Wdrożenie polecenia właściciela w 0.45; jeden ekran do oceny.


ADR-069 — [Miniatury i wynik wysyłki paczki Allegro](docs/adr/ADR-069-miniatury-i-wynik-paczki-allegro.md).
Wdrożenie poleceń właściciela w 0.46.


ADR-070 — [Kontrola istniejących ofert Allegro](docs/adr/ADR-070-sprawdzanie-duplikatow-allegro.md).
Wdrożenie polecenia właściciela w 0.47.


ADR-071 — [Niepotwierdzony wynik i podgląd paczki](docs/adr/ADR-071-niepotwierdzony-wynik-i-podglad-paczki.md).
Wdrożenie poleceń właściciela w 0.48.


ADR-072 — [Katalog z własnych ofert Allegro](docs/adr/ADR-072-katalog-z-ofert-allegro.md).
Wdrożenie poleceń właściciela w 0.49, z zapisem nazw Producentów.

- [ADR-073 — własne teksty bezpieczeństwa i taryfy](docs/adr/ADR-073-wlasne-teksty-bezpieczenstwa-i-taryfy.md).

- [ADR-074 — ręczne oferty i wysyłka lokalnych szkiców](docs/adr/ADR-074-reczne-oferty-i-wysylka-lokalnych-szkicow.md).

- [ADR-075 — potwierdzana publikacja i wznowienie odczytu](docs/adr/ADR-075-potwierdzana-publikacja-szkicow-allegro.md).

- [ADR-076 — bezpośrednia edycja i drag & drop](docs/adr/ADR-076-bezposrednia-edycja-i-drag-drop.md).

0.54: nowoczesny wygląd ręcznego edytora, bez zmian danych i funkcji. [ADR-077](docs/adr/ADR-077-nowoczesny-edytor-oferty.md).

0.55: wspólny edytor Nowych ofert i zapisanych Szkiców: SKU/EAN, cena, zdjęcia i opis. Aktualizacja tego samego ID z kontrolą wersji i kopią, bez zmian Produktu lub ofert na kanałach. Wspólne przygotowanie kanałów i PrestaShop pozostają kolejnym etapem. [ADR-078](docs/adr/ADR-078-wspolny-edytor-zapisanych-szkicow.md).

0.56: wdrożenie edycji INACTIVE/ACTIVE, pojedynczo i masowo, tytuł/SKU/EAN z podglądem i osobnym potwierdzeniem. EAN wymaga jednoznacznego istniejącego produktu tej samej kategorii; zestawy/TecDoc/dopasowania wymagają edycji EAN w Allegro. Wspólny rejestr prób z dawnym zapisem szkiców, GET-only po nieznanym wyniku. Brak migracji i zmian lokalnych Produktów/Szkiców. [ADR-079](docs/adr/ADR-079-edycja-zdalnych-ofert.md).

0.57 — właściciel wymaga automatycznych Produktów z paczki, zdjęcia/SKU/EAN/ceny, wyboru lub ręcznej nazwy Producenta i eksportu/importu danych użytkownika. Ten zakres zastępuje wcześniejszy brak tworzenia Produktów przez przygotowanie Allegro. Zapis przed POST, osobny wynik lokalny, powiązanie po potwierdzeniu Allegro. ZIP v1 przenosi dane i do5 zdjęć galerii lokalnej; import atomowy, braki uzupełniane po SKU bez nadpisywania własnych pól. Schemat12 bez zmian. [ADR-080](docs/adr/ADR-080-produkty-z-paczek-i-przenosny-katalog.md).

0.58 — zaakceptowany kolejny krok: oferta z jednego lokalnego Produktu, ten sam edytor, kopie zdjęć, SKU/EAN/cena i producent/waluta źródła; lokalny FK i wersja, metadane w istniejącym JSON, bez migracji. Netto/inne waluty wymagają świadomej ceny brutto. Dodatkowo praca w programie podczas wysyłki paczki: niemodalne okno, ukrycie bez zamknięcia i stały przycisk powrotu/postęp. Dotychczasowa ochrona QRunnable zachowana, wspólny timer sprzątania. [ADR-081](docs/adr/ADR-081-oferta-z-lokalnego-produktu.md).

- [ADR-082 — pełne brutto i netto w cennikach](docs/adr/ADR-082-pelne-brutto-cennikow.md).

- [ADR-083 — połączenie i kategorie PrestaShop 1.6](docs/adr/ADR-083-polaczenie-prestashop-16.md).

- [ADR-084 — utworzony szkic i potwierdzenie ustawień](docs/adr/ADR-084-utworzony-szkic-i-potwierdzenie-ustawien.md).

- [ADR-085 — filtrowanie i poprawianie odrzuconych](docs/adr/ADR-085-filtrowanie-i-poprawianie-odrzuconych.md).

- [ADR-086 — przelicznik cen rynków Allegro](docs/adr/ADR-086-przelicznik-cen-rynkow-allegro.md).

- [ADR-087 — statusy Allegro w Produktach](docs/adr/ADR-087-statusy-allegro-w-katalogu.md).
- [ADR-088 — jawna nowa próba szkicu](docs/adr/ADR-088-jawna-nowa-proba-szkicu.md).

- [ADR-089 — masowe odblokowanie nowych prób](docs/adr/ADR-089-masowe-odblokowanie-nowych-prob.md).

- [ADR-090 — porównanie cennika z Allegro](docs/adr/ADR-090-porownanie-cennika-z-allegro.md).

- [ADR-091 — zatwierdzana aktualizacja cen Allegro](docs/adr/ADR-091-aktualizacja-cen-allegro.md)

- [ADR-092 — własne pola cennika](docs/adr/ADR-092-wlasne-pola-cennika.md)

- [ADR-093 — odczyt zamówień Allegro](docs/adr/ADR-093-odczyt-zamowien-allegro.md)

- [ADR-094 — widok zamówień, płatności i miniatury](docs/adr/ADR-094-widok-zamowien-i-miniatury.md)

- [ADR-095 — przyszła realizacja w Subiekcie, skan kuriera i wiadomości](docs/adr/ADR-095-realizacja-subiekt-i-skan-kuriera.md)

- [ADR-096 — Dashboard zamówień kanałów i wybór waluty obrotu](docs/adr/ADR-096-dashboard-zamowien-kanalow.md)

- [ADR-097 — kontynuacja serii po błędzie pojedynczej oferty](docs/adr/ADR-097-kontynuacja-serii-po-bledzie-oferty.md)

- [ADR-098 — wspólny system wizualny premium](docs/adr/ADR-098-premium-system-wizualny.md)

- [ADR-099 — końcowa walidacja paczki i metadane edycji](docs/adr/ADR-099-koncowa-walidacja-paczki.md).

- [ADR-100 — wspólne powierzchnie paneli i kolorowe menu](docs/adr/ADR-100-wspolne-panele-modulow.md).

- [ADR-101 — separatory tabel i zgodność odczytu szkiców](docs/adr/ADR-101-linie-tabel-i-odczyt-szkicow.md).

- [ADR-102 — automatyczny dobór ścieżki produktu Allegro](docs/adr/ADR-102-automatyczny-dobor-produktu.md).

- [ADR-103 — odczyt wiadomości Allegro w programie](docs/adr/ADR-103-odczyt-wiadomosci-allegro.md).

- [ADR-104 — Wiadomości Premium 2.0 w natywnym GUI](docs/adr/ADR-104-wiadomosci-premium-2.md).

- [ADR-105 — doładowywanie rozmów i prezentacja encji](docs/adr/ADR-105-doladowywanie-rozmow.md).

- [ADR-106 — sprawy posprzedażowe, zakres zamówień i odświeżanie](docs/adr/ADR-106-sprawy-zakres-i-odswiezanie.md).

- [ADR-107 — limit automatycznych kopii bazy](docs/adr/ADR-107-limit-kopii-automatycznych.md).

- [ADR-108 — czytelny przebieg wysyłki szkiców](docs/adr/ADR-108-ux-wysylki-szkicow.md).

- [ADR-109 — wspólna wysyłka Allegro i PrestaShop](docs/adr/ADR-109-wspolna-wysylka-allegro-presta.md).

- [ADR-110 — Producenci: karty i inspector](docs/adr/ADR-110-producenci-karty-i-inspector.md).

- [ADR-111 — dane i logo Producenta](docs/adr/ADR-111-dane-i-logo-producenta.md).


0.89 (01.12.2026): lokalne załączniki GPSR istniejącego producenta, wewnętrzny podgląd PDF/obrazów, odwracalna archiwizacja, licznik i eksport ZIP z sumami. Osobna ograniczona biblioteka gpsr/dokumenty.sqlite3, bez migracji katalogu 13 i bez automatycznej certyfikacji. Kopia samego katalogu nie zawiera dokumentów. [ADR-112](docs/adr/ADR-112-lokalne-dokumenty-gpsr.md), [instrukcja](docs/PRZYROST_0_89.md).


0.90 (02.12.2026): kontynuacja Producentów — import eksportu ZIP dokumentów GPSR z podglądem i potwierdzeniem. Oryginały, daty i aktywność zachowane; nowe ID, duplikaty bez nadpisywania. Cała paczka atomowo, z walidacją i limitami. Schematy13/1 bez zmian, bez certyfikacji i kanałów. [ADR-113](docs/adr/ADR-113-import-archiwum-gpsr.md), [instrukcja](docs/PRZYROST_0_90.md).


0.91 (02.12.2026): dodatkowo na polecenie właściciela flaga przy nazwie kraju w inspectorze (lokalne SVG dla kodów ISO); kontynuacja Producentów — lokalne wyszukiwanie i filtr rodzaju dokumentów GPSR, licznik wyników i zapis jednego zweryfikowanego oryginału. Brak akcji na ukrytym zaznaczeniu, bez nadpisywania i zmian schematów13/1. Pełny eksport ZIP zachowany. [ADR-114](docs/adr/ADR-114-wyszukiwanie-i-zapis-dokumentu.md), [instrukcja](docs/PRZYROST_0_91.md).


0.91.1 (02.12.2026): zgłoszenia właściciela — rozdzielone błędy listy Allegro, jedno pełne ponowienie statusów po zmianie/lukach i timer po pierwszym błędzie. Odczytany szkic z niepotwierdzonym produktem/treścią liczony osobno od nieznanego zapisu, dokładniejsze powody. Porównania i blokada POST zachowane, bez migracji. [ADR-115](docs/adr/ADR-115-odczyt-listy-i-istnienie-szkicu.md), [opis](docs/POPRAWKA_0_91_1.md).


0.91.2 (02.12.2026): kontynuacja zgłoszeń właściciela — raport konkretnych różnic pól produktu, wartości wysłanej/odczytanej i miejsca w opisie. Podglądy ograniczone/tekstowe, porównanie pełnych wartości i rejestr bez zmian, bez dodatkowych żądań lub ponownegoPOST. [ADR-116](docs/adr/ADR-116-dokladne-roznice-weryfikacji.md), [opis](docs/POPRAWKA_0_91_2.md).


0.92 (02.12.2026): kontynuacja pracy właściciela — Szczegóły wysyłki z kolumną ID, wyszukiwaniem i kopiowaniem zaznaczonych oraz nawigacją do dokładnego indeksu w paczce. Niezmienny podgląd, bez API przy szukaniu/kopiowaniu; zachowana kontrola blokad. Schematy13/1 bez zmian. [ADR-117](docs/adr/ADR-117-praca-ze-szczegolami-wysylki.md), [instrukcja](docs/PRZYROST_0_92.md).


0.93 (03.12.2026): kontynuacja pracy właściciela — osobne Sprawdź zaznaczone w raporcie, port wyłącznie odczytu, zakres sprawdzony przed API, postęp względem wyboru i aktualizacje tylko wykonanych pozycji. Anulowanie/sesja/wspólny błąd zatrzymują pozostałe; znane ID i rejestr pozostają chronione. Bez PrestaShop, lokalnych zapisów i nowegoPOST. [ADR-118](docs/adr/ADR-118-odczyt-zaznaczonych-wynikow.md), [instrukcja](docs/PRZYROST_0_93.md).


0.94 (03.12.2026): poprawka zgłoszenia właściciela — Nowy produkt w Allegro korzysta z zaznaczonego zakresu także bez aktywnego wiersza, bez zmiany niezaznaczonych pozycji. Kontynuacja raportu: eksport wybranego podzbioru do nowego CSV przez osobny port i zadanie w tle. Bez migracji i dodatkowych żądań Allegro. [ADR-119](docs/adr/ADR-119-eksport-zaznaczonych-wynikow.md), [instrukcja](docs/PRZYROST_0_94.md).

0.94 — rozszerzenie na polecenie właściciela: prowadzenie GPSR/dostawy/warunków przez stan sekcji i pierwszy brak; automatyczny wybór zmienionych parametrów, SKU jednym kliknięciem i potwierdzenie zastosowania widoczne w paczce. Walidacja pozostaje w przypadkach użycia, bez zgadywania wartości. [ADR-120](docs/adr/ADR-120-prowadzenie-ustawien-szkicow.md).

0.95 (03.12.2026): na polecenie właściciela procentowy rabat całej paczki, zaznaczonych lub jednego produktu z podglądem, bez kumulacji i z przywracaniem ceny bazowej przez 0%. Niezależne ceny Allegro/PrestaShop, blokady wyników zachowane, bez migracji i automatycznej wysyłki. [ADR-121](docs/adr/ADR-121-rabaty-robocze-paczki.md), [instrukcja](docs/PRZYROST_0_95.md).

0.96 (03.12.2026): kontynuacja pracy nad paczkami — eksport zamrożonego podglądu rabatów z metadanymi kanału, cenami i pominięciami. Osobny port i zadanie lokalne, bez zatwierdzania rabatów, zapisów do kanałów lub migracji. [ADR-122](docs/adr/ADR-122-raport-podgladu-rabatow.md), [instrukcja](docs/PRZYROST_0_96.md).

0.97 (03.12.2026): kontynuacja pracy nad paczkami — lokalny podgląd zakresu i istniejących planów Allegro/PrestaShop, cen, ilości i zgodnych rabatów. Wyszukiwanie i uwagi na kopii bez API i zmian zakresu. Potwierdzenie i rejestry wysyłki zachowane. [ADR-123](docs/adr/ADR-123-podglad-planow-wysylki.md), [instrukcja](docs/PRZYROST_0_97.md).

0.98 (03.12.2026): właściciel wybrał Wiadomości, zwroty i reklamacje. Lokalne filtry statusu, sortowanie, terminy zgłoszonych reklamacji i KPI wczytanych spraw; wybór i spóźnione odczyty spójne z filtrem. Bez nowych uprawnień, zapisów do kanału lub migracji. [ADR-124](docs/adr/ADR-124-filtry-i-terminy-spraw.md), [instrukcja](docs/PRZYROST_0_98.md).

0.99 (03.12.2026): na polecenie właściciela sprawy w stylu Wiadomości, ciągła historia oraz trwałe lokalne powiązania rozmów z zamówieniami. Zgoda na trwałość: „Tak, zapamiętaj powiązanie”. Mały sidecar schemat1; katalog13 i GPSR1 bez zmian. [ADR-125](docs/adr/ADR-125-kontekst-zamowien-rozmowy.md), [instrukcja](docs/PRZYROST_0_99.md).

0.99.1 (04.12.2026): na polecenie właściciela karta powiązanego zamówienia bezpośrednio w panelu klienta Wiadomości, automatyczny odczyt wybranej pozycji i odświeżanie. Szczegóły tylko w RAM; schematy13/1/1 bez zmian. [ADR-126](docs/adr/ADR-126-zamowienie-w-panelu-klienta.md), [opis](docs/POPRAWKA_0_99_1.md).

0.99.2 (04.12.2026): zgłoszenie właściciela — Sprawdź wyniki zawężone do niepewnych wyników w bieżącym zakresie, przez istniejący port odczytu bez koordynowania PrestaShop. Raport domyślnie Do sprawdzenia; szersze widoki jawnie. Bez migracji i zmiany blokad. [ADR-127](docs/adr/ADR-127-zakres-sprawdzania-wynikow.md), [opis](docs/POPRAWKA_0_99_2.md).

0.99.2 — rozszerzenie w tym samym zadaniu: menu PPM dla jednego lub dowolnej liczby zaznaczonych produktów, zachowane checkboxy i uchwycony zakres. Odczyt wyników, kontrola blokad i szczegóły tylko wybranego zestawu. [ADR-127](docs/adr/ADR-127-zakres-sprawdzania-wynikow.md).

0.100 (04.12.2026): właściciel zlecił przebudowę GPSR/dostawy/warunków według pierwszego screena oraz usunięcie zieleni. Stepper i panel pól, karty, licznik 5000 i wstawki, sesyjny punkt roboczy dla wybranego zakresu; istniejąca walidacja i szablony zachowane. Schematy13/1/1 bez zmian. [ADR-128](docs/adr/ADR-128-kreator-gpsr-premium.md), [opis](docs/PRZYROST_0_100.md).

0.101 (05.12.2026): na polecenie właściciela rozmowa otwiera osobną kartę klienta z pełnym odczytem zamówienia, produktami i szkicami. Skrzynka bez dawnych paneli środka; odczyt zamówień klienta także bez zapisanego powiązania. Wysyłka odłożona na życzenie właściciela. Bez migracji, szkice tylko w sesji. [ADR-129](docs/adr/ADR-129-karty-klientow.md), [instrukcja](docs/PRZYROST_0_101.md).

0.102 (05.12.2026): właściciel zlecił środkowy podgląd zamówienia z przejściem do karty oraz automatyczne powiązania; doprecyzował pełną kartę według nowego screena. Zweryfikowana strona zamówień zapisywana atomowo w dotychczasowym sidecarze, bez migracji i zapisów Allegro. Pełna karta: cztery wspólne KPI, trzy kolumny oraz podgląd wiadomości i osobny czat ze szkicem. [ADR-130](docs/adr/ADR-130-podglad-i-auto-powiazania.md), [instrukcja](docs/PRZYROST_0_102.md).

0.103 (07.12.2026): właściciel zlecił reorganizację prezentacji zamówienia bez zmian funkcji i reguł. Produkty dominują (20/55/25), profil i podsumowania bez formularzy, KPI80px, dopasowanie długich nazw, odczytowa suma pozycji, historia/status bez wymyślonych dat oraz trzy ostatnie wiadomości. Niedostępne akcje referencji pozostają jawnie nieaktywne; dotychczasowe operacje w menu Więcej akcji. Schematy/API/zapis bez zmian. [ADR-131](docs/adr/ADR-131-hierarchia-karty-zamowienia.md), [instrukcja](docs/PRZYROST_0_103.md).

- [ADR-132 — Konfigurator paczki oparty na istniejącym przygotowaniu](docs/adr/ADR-132-konfigurator-paczki.md).

- [ADR-133 — Aktualizacja istniejących ofert Allegro z paczki](docs/adr/ADR-133-aktualizacja-ofert-z-paczki.md).

- [ADR-134 — Kategorie mieszanej paczki nowych ofert Allegro](docs/adr/ADR-134-kategorie-mieszanej-paczki.md).

- [ADR-135 — Wznowienie konfiguracji paczki i kontrola zdjęć](docs/adr/ADR-135-wznowienie-i-kontrola-zdjec.md).

- [ADR-136 — Ograniczone równoległe odczyty przygotowania paczki](docs/adr/ADR-136-rownolegle-odczyty-paczki.md).

- [ADR-137 — Domyślne ustawienia nowych ofert Allegro](docs/adr/ADR-137-domyslne-ofert.md).

- [ADR-138 — Ręczny wybór kategorii nowych produktów](docs/adr/ADR-138-reczne-kategorie.md), zastępuje automatyczne sugestie z ADR-134.

- [ADR-139 — Weryfikacja pól aktualizacji i odmowy operacji Allegro](docs/adr/ADR-139-weryfikacja-pol-aktualizacji.md)

- [ADR-140 — Nowa aktualizacja po zakończeniu poprzedniej operacji](docs/adr/ADR-140-ponowna-aktualizacja-po-blokadzie.md)
