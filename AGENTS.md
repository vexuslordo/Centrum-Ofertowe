# VexLab — instrukcje dla agentów

**Aktualna dyspozycja właściciela (2026-12-07): nie tworzyć ani nie publikować nowych paczek podczas trwających edycji. Zmiany pozostają lokalne; jedną zbiorczą paczkę przygotować dopiero na polecenie właściciela. Ta dyspozycja zastępuje wcześniejszą zgodę na automatyczne publikacje. Właściciel polecił następnie „zrób paczkę”: zgoda na jedną zbiorczą paczkę 0.103.2; nie przywraca automatycznych wydań po kolejnych edycjach. Polecenie „a gdzie paczka?” z 2026-12-08 upoważnia do udostępnienia kolejnej paczki 0.103.3 z poprawionym układem. Kolejne polecenie „poproszę paczkę” upoważnia do zbiorczego wydania 0.103.4 z naprawami po audycie; nie przywraca automatycznych wydań po dalszych edycjach.**

Wersja pakietu: 0.18, 2026-11-06. Status: projekt do przeglądu; nie jest potwierdzeniem wdrożenia ani zatwierdzeniem nowych decyzji.

## 1. Zakres i moc instrukcji

Ten plik określa sposób pracy w przyszłym repozytorium VexLab. Polecenie kontynuowania tworzenia programu z 2026-11-02 rozszerza poprzednie etapy 1–2 o minimalny lokalny katalog Produktów i powłokę GUI. Właściciel wybrał obowiązkowe, unikalne SKU bez rozróżniania wielkości liter (ADR-019/020). Przyrost 0.3 dodaje Producenta i opcjonalne pojedyncze przypisanie wybrane przez właściciela (ADR-022), z migracją 1→2 i kopią. Przyrost 0.4 dodaje filtry, podgląd i eksport CSV istniejących pól (ADR-024), bez zmiany domeny i schematu 2. Przyrost 0.5 wdraża lokalny import XLSX/CSV i trwałe pozycje Do poprawy według ADR-026/027, z migracją do schematu 3. Przyrost 0.6 (ADR-029/030/031) dodaje źródłowe sugerowane ceny sprzedaży z walutą/netto-brutto, uzupełnianie ich braków po SKU, wielokrotny wybór i edycję producenta/opisu, potwierdzane usuwanie z kopią oraz zdjęcia po SKU w formularzu pojedynczego Produktu przez publiczny katalog Shopify. Schemat 4 z kopią. EAN i płatne AI nie są wdrożone; budżet OpenAI nie został zaakceptowany. Domeny i producenci wyłącznie danymi użytkownika, bez seedów. Integracje z ADR-023 są odłożone. Przyrost 0.7 (ADR-032) dodaje lokalną galerię istniejącego Produktu: pliki, podgląd, kolejność i usuwanie z kopią oraz kontrolą wersji, bez migracji schematu 4. Bieżące możliwości opisuje README; pozostałe propozycje modelowe nadal wymagają decyzji. Nie tworzyć instalatora Windows ani fikcyjnych integracji bez odrębnego zakresu.

Projekt jest planowany od zera. Nie szukać dawnych decyzji ani nie uzależniać pracy od poprzedniej dokumentacji. Nie traktować zdań oznaczonych jako propozycje jak zgody na zmianę modelu. Podczas przyszłej pracy w repozytorium zachowywać zmiany użytkownika.

## 2. Czytanie dokumentacji i rozstrzyganie rozbieżności

Kolejność analizy: ten plik, [README](README.md), [konstytucja](ARCHITECTURE_CONSTITUTION.md), [model](DOMAIN_MODEL.md), [rejestr decyzji](ADR_INDEX.md), [system UI](UI_UX_DESIGN_SYSTEM.md), [roadmapa](ROADMAP.md). Kolejność czytania nie nadaje nowej propozycji pierwszeństwa przed zatwierdzoną decyzją.

W całym pakiecie obowiązują statusy:

| Oznaczenie | Znaczenie | Skutek dla agenta |
|---|---|---|
| WYMAGANIE | Wynika bezpośrednio z polecenia i rozmowy źródłowej | Zachować; zgłaszać sprzeczności |
| PROPOZYCJA | Nowy szczegół projektowy, reguła lub parametr | Nie implementować jako zatwierdzony bez decyzji właściciela |
| NIEUSTALONE | Brak źródła lub potwierdzenia | Nie dopowiadać znaczenia |
| KONFLIKT | Dwie zasady wymagają rozstrzygnięcia | Opisać obie strony, wpływ i rekomendację |

Zatwierdzenie musi mieć wskazaną osobę, datę, zakres i odnośnik do decyzji. Samo wygenerowanie pliku, jego obecność w repozytorium lub zapis słowa „musi” nie stanowią dowodu zatwierdzenia propozycji. Nowy plan korzysta wyłącznie z własnego rejestru ADR-001 i kolejnych numerów; nie wymaga odtwarzania dawnych decyzji.

## 3. Obowiązkowa analiza przed kodowaniem

Przed zmianą ustalić:

1. Jaki scenariusz użytkownika ma się zmienić i po czym poznamy sukces.
2. Które z 16 pojęć domenowych biorą udział; kto jest właścicielem każdego zmienianego pola.
3. Które niezmienniki są potwierdzone, a które dopiero proponowane.
4. Jaka jest granica agregatu i transakcji; czy potrzebny jest efekt zewnętrzny.
5. Jakie porty przypadków użycia są potrzebne i jak odizolować zewnętrzne DTO.
6. Które warstwy zostaną zmienione i jakie importy pojawią się po zmianie.
7. Jakie są konsekwencje dla migracji, odtworzenia danych, testów i dostępności UI.
8. Czy zadanie wymaga decyzji z rejestru otwartych zagadnień.

Jeżeli zadanie dotyka niezatwierdzonego modelu, najpierw przygotować konkretną propozycję: scenariusz, zmieniane pojęcia, alternatywy, przykładowe dane syntetyczne, niezmienniki oraz kryteria akceptacji. Kontynuować niezależne prace, ale nie utrwalać spornej relacji w schemacie SQLite ani publicznym API.

## 4. Nienaruszalne wymagania

- Najpierw model domenowy, potem integracje. Produkt jest niezależny od Allegro, PrestaShop, Subiekt GT i innych dostawców.
- Oferta prezentuje Produkt. Nie jest drugim, konkurencyjnym katalogiem produktów.
- Producent, Dostawca i PodmiotGPSR są odrębnymi rolami. KanałSprzedaży i KontoSprzedażowe są odrębnymi pojęciami. Przewoźnik nie jest KanałemSprzedaży.
- W dokumentach i komunikatach stosować określenie „Środek komunikacji”.
- Python, PySide6, SQLite; Clean Architecture i DDD. Warstwy: `rdzen`, `domena`, `przypadki_uzycia`, `adaptery`, `kanaly`, `gui`.
- Domena nie importuje PySide6, SQLite, klientów HTTP ani modeli zewnętrznych API. GUI nie zawiera reguł biznesowych i nie wykonuje SQL.
- Integracja tłumaczy modele zewnętrzne na wspólny model; nie tworzy własnego Produktu, Klienta ani Zamówienia jako konkurencyjnego źródła prawdy.
- Nowa instalacja ma zero rekordów biznesowych. Testowe podmioty, konta i cenniki występują wyłącznie w izolowanych fixture'ach; żaden mechanizm startu nie zasila nimi produkcji.

## 5. Granice kodu i styl pracy

Dokładny kontrakt importów opisuje konstytucja; technicznie wdrożono go dla etapu 2 w [ADR-001](docs/adr/ADR-001-granice-warstw.md). Nie spłaszczać sześciu warstw do jednego łańcucha i nie dodawać importu infrastruktury do GUI dla wygody. Połączenie implementacji portów wykonuje wyłącznie zewnętrzny punkt składania aplikacji.

Nazwy modułów i identyfikatorów w kodzie: proponowane polskie nazwy bez znaków diakrytycznych, np. `KontoSprzedazowe`; terminy ekranowe i dokumentacyjne zachowują polską pisownię. Format identyfikatorów domenowych, biblioteka dostępu do bazy i instalator Windows pozostają otwarte. Wersje developerskie, uv i backend pakietu Python opisuje [ADR-011](docs/adr/ADR-011-srodowisko.md). Nie wprowadzać ich pod pretekstem formatowania.

Stosować małe, typowane funkcje i jawne zależności. Nie przechwytywać wszystkich wyjątków bez klasyfikacji. Nie używać globalnego połączenia SQLite, globalnego kontenera usług ani mutowalnego singletonu domeny. Nie przemycać reguł domenowych do `rdzen`, dekoratorów, sygnałów Qt lub mapperów ORM.

Zmiana powinna mieć jeden cel. Nie dołączać masowego formatowania niezwiązanych plików, wymiany stosu ani refaktoryzacji całego projektu. Przed edycją sprawdzić zastane zmiany użytkownika; zachować je. Nie usuwać plików i danych, by uzyskać zielone testy.

## 6. Standard testowania i kontroli

Konfiguracja etapów 1–2 już istnieje. Z katalogu repozytorium: `uv sync --frozen`, następnie `uv run --frozen python scripts/check.py` i osobno sieciowy `uv run --frozen python scripts/audit.py`. Pełne instrukcje zawiera README. Poszczególne narzędzia można również wywołać przez `uv run`:

```powershell
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m mypy src
lint-imports
python -m bandit -r src
python -m pip_audit
```

Nie przedstawiać testów fundamentu jako dowodu działania aplikacji biznesowej. `lint-imports` jest poleceniem narzędzia import-linter; wymaga zainstalowanego środowiska i kontraktów. Audyt środowiska musi odpowiadać zależnościom dystrybuowanego produktu; osobno sprawdzać zależności developerskie.

| Rodzaj zmiany | Wymagane dowody |
|---|---|
| Reguła domenowa | Test pozytywny, graniczny, odrzucenie niepoprawnego stanu; bez Qt i bazy |
| Przypadek użycia | Sukces, błąd portu, brak częściowego zapisu, współbieżna edycja, jeśli dotyczy |
| Repozytorium SQLite | Test na rzeczywistej tymczasowej bazie: mapowanie, transakcja, ograniczenia |
| Migracja | Przejście ze wspieranych wersji, przerwanie, kopia i odtworzenie |
| Integracja | Mapowanie, timeout, duplikat, limit wywołań, odmowa autoryzacji, nieznany wynik |
| GUI | Klawiatura, fokus, stany błędu i pustki, DPI i oba motywy |
| Granice warstw | Kontrakty import-linter oraz przegląd dynamicznych zależności |

Nie dodawać testów wyłącznie powtarzających implementację. Nie wyłączać globalnie ostrzeżeń ruff/mypy/bandit. Wyjątek wymaga lokalnego uzasadnienia, właściciela, zakresu i terminu ponownej oceny. Brak sieci dla pip-audit oznacza brak wyniku, a nie brak podatności.

## 7. Bezpieczeństwo i praca z danymi

Nie umieszczać tokenów, haseł, danych klientów i pełnych odpowiedzi API w kodzie, fixture'ach, logach, zrzutach ekranu i zgłoszeniach. Sekrety mają być dostarczane przez port magazynu sekretów; jego implementacja Windows pozostaje propozycją. Baza zawiera co najwyżej odwołanie do sekretu, nigdy domyślny token.

Przed zmianą schematu opisać kompatybilność, procedurę kopii i przywracania oraz zachowanie przy awarii. Nie zakładać, że migracja „w dół” zawsze jest możliwa bez utraty danych. Nie uruchamiać testów na bazie użytkownika. Nie wykonywać rzeczywistych publikacji ofert i wysyłki wiadomości w testach automatycznych.

## 8. Zakończenie zadania

Raport podaje: co się zmieniło, jakie wymagania spełniono, jakie sprawdzenia wykonano, czego nie udało się sprawdzić i jakie decyzje nadal blokują dalszy krok. Dokumentacja musi być aktualizowana razem z zachowaniem aplikacji. Nie deklarować „gotowe do produkcji” wyłącznie na podstawie lintowania.

Przegląd zmiany ma potwierdzić: brak nowego konkurencyjnego modelu, właściwego właściciela danych, kierunek zależności, test niezmiennika, bezpieczeństwo danych oraz zgodność z centralnym Design Systemem. Szczegóły, które nie mają potwierdzenia, pozostają jawnie oznaczone.

## 9. Obowiązujący wzorzec wyglądu UI-REF-01

WYMAGANIE użytkownika: program ma wyglądać jak [załączony ekran](assets/UI_REFERENCE.png). Dokładny kontrakt: [UI_UX_DESIGN_SYSTEM, sekcje 15–23](UI_UX_DESIGN_SYSTEM.md). Wzorzec określa ciemną granatową powłokę, niebieskie akcje, boczne menu, cztery KPI, tabelę produktów, ostatnie operacje, statystyki, szybkie akcje, dwie karty integracji i pasek stanu. Nie zastępować go dowolnym dashboardem ani klasycznym formularzem Qt.

Przed implementacją ekranu sporządzić mapę widocznych opcji do przypadków użycia i modeli odczytu. Zachować nazwy i kolejność menu. Wszystkie wymienione na wzorcu funkcje są zakresem planu: Cenniki, media, opisy AI, tworzenie i szkice ofert, masowa edycja, zmiana/synchronizacja cen, układy/szablony, Allegro, PrestaShop, synchronizacja, kolejka, raporty i historia.

Zrzut nie ustala nowych niezmienników domeny. Nie przypisywać ceny i stanu bezpośrednio Produktowi tylko dlatego, że są kolumnami tabeli. Nie zmieniać listy 16 głównych bytów bez osobnej decyzji. Profile, logotypy i wersje z obrazu nie ustanawiają tożsamości firmy, wersji Pythona, limitu API ani modelu licencji.

Wymagania kontroli:

- Ctrl+K otwiera globalne wyszukiwanie; wszystkie ikony mają nazwy dostępności.
- „Masowa edycja” i „Edycja masowa” uruchamiają wspólny proces; kreatory układu i szablonów współdzielą edytor.
- Import, ceny, publikacja, AI i synchronizacja nie wykonują się w wątku GUI; ich przebieg jest widoczny jako Operacja.
- AI generuje propozycję, którą użytkownik zatwierdza. Nie publikuje samodzielnie i nie otrzymuje sekretów ani danych klientów przez przypadek.
- Dane ekranowe, nazwy producentów, `vexlabs`, domena sklepu, statystyki i daty nie trafiają do produkcyjnych seedów. Dane demonstracyjne wyłącznie w testach wizualnych.
- Widoczne „Połączono” i sukces Operacji wymagają rzeczywistego dowodu stanu. Testować częściowe połączenie i nieznany wynik.
- Odbiór ma obejmować porównanie z UI-REF-01 przy 1536×1024, a następnie testy responsywności, obu motywów, DPI i pustej bazy. Sama obecność przycisków nie jest ukończeniem funkcjonalności.

Wdrożono pierwszą powłokę UI i lokalny katalog (ADR-020/021); pełny odbiór wzorca pozostaje otwarty. Zgodnie z [ADR-018](docs/adr/ADR-018-nazwa-i-uzytkownik.md) nazwa aplikacji to VexLab, a nagłówek profilu wyświetla nazwę użytkownika. Obraz nadal obowiązuje dla kompozycji i opcji; jego tekst marki i demonstracyjny profil zastępuje nowe polecenie.

Poprawka 0.7.1: Zdjęcia i media ma odrębny widok (miniatury i otwieranie galerii), bez aliasu do strony Produkty.

Przyrost 0.8: właściciel zaakceptował ADR-033 odpowiedzią „tak” 2026-11-03. Opcjonalne dopasowania zero–wiele są wartościami Produktu (marka/model, opcjonalne roczniki i wariant). Wdrożono edycję i podgląd oraz schemat 5 z kopią. Bez zgadywania z nazw i bez mapowań API platform. Istniejące migracje 1–4 i ich sumy zachować.

Przyrost 0.9 (ADR-034): jawne mapowanie kolumn motocykla w imporcie XLSX/CSV, jedno dopasowanie na wiersz. Surowe wartości zachowywane w Do poprawy (schemat 6 z kopią). Bez odgadywania z tytułów i scalania SKU. Migracje 1–5 i ich sumy zachować.

WYMAGANIE właściciela z 2026-11-03: przy kandydacie do wersji 1.0 wykonać szczegółowy audyt techniczny i audyt przyjazności/intuicyjności interfejsu z perspektywy użytkownika. Plan: [AUDYT_1_0_PLAN](docs/AUDYT_1_0_PLAN.md). Audyt jest zaplanowany, nie wykonany; testy przyrostów nie zastępują go. Wyniki, poprawki i ponowna weryfikacja wymagają odrębnych dowodów.

Poprawka 0.9.1: Masowa edycja ma własny widok wyboru produktów, licznik i akcję wspólnej zmiany. Nie zastępować osobnych obszarów pracy aliasem strony Produkty; wspólny proces może mieć różne wejścia. Zachować niezależne zaznaczenia i poprawkę zbiorczego odtwarzania wyboru z 0.6.1. Schemat 6 bez zmian.

WYMAGANIE właściciela 2026-11-03: poza cennikami obsłużyć paczki gotowych ofert w ZIP (ADR-036). Przed wdrożeniem ustalić strukturę na reprezentatywnej paczce; nie zgadywać formatu plików, SKU i mapowania Produkt/Oferta. Wymaganie nie upoważnia do publikacji ani wykonania treści archiwum. Funkcja niewdrożona.

Doprecyzowanie właściciela 2026-11-03: różne układy producentów oraz ustawienia ofert to dane użytkownika, nie kod. Paczka Evotech jest przykładem kontraktu, nie seedem/domysłem dla wszystkich paczek. Nie zaszywać banerów, URL-i, kategorii, nazw kont/cenników ani treści. Oddzielić profil odczytu, układ per oferta i konfigurację publikacji. Analiza: docs/ANALIZA_PACZKI_OFERT_EVOTECH.md.

Przyrost 0.10 (ADR-037): podgląd listy rekordów JSON w ZIP i zewnętrzne pliki profili użytkownika. Bez trwałego modelu Oferty, migracji lub publikacji. Pełny cel wskazany przez właściciela to ZIP → Allegro z wymaganymi ustawieniami pobieranymi/dobieranymi przez program i API; podgląd jest dopiero pierwszym etapem. Nie zaszywać producenta, nazw plików, struktury sekcji lub ustawień konta.

Jawne polecenie właściciela 2026-11-03 zastępuje wcześniejszą paletę niebieską: dostarczone logo VexLabs z transparentnym tłem, granat/turkus/fiolet i złote akcenty. Zachować układ i opcje UI-REF-01, nie zmieniać obrazu referencyjnego. Zasób logo w src/vexlab/gui/zasoby/vexlabs.png. Nazwa aplikacji i katalogu danych nadal VexLab.

Wymagania właściciela wdrożone w 0.10.1: gotowy ZIP z profilem użytkownika otwiera oferty automatycznie, bez ręcznego mapowania; mapowanie ukryte w konfiguracji zaawansowanej. Nie zaszywać producenta/plików w kodzie. Po podglądzie jednym przyciskiem można dodać Produkty (SKU, nazwa, tekst opisu, opcjonalny producent) do lokalnego katalogu istniejącym atomowym importerem; znane SKU bez nadpisania, błędne do Do poprawy. Zdjęcia/ceny/EAN/układ pozostają danymi oferty w paczce, nie są automatycznie polami Produktu. Schemat 6 bez zmian. Raport: docs/POPRAWKA_0_10_1.md.

Przyrost 0.11 (ADR-038): zaakceptowane zapamiętywanie układów w profile_paczek w katalogu danych użytkownika, rozpoznawanie po strukturze, nie producencie/nazwie pliku. Brak wymogu profilu w każdym ZIP po jednorazowym nauczeniu. Niejednoznaczność → wybór; bez zgadywania. Edytor techniczny jako osobne okno zaawansowane. Modernizacja wizualna wspólnych kontrolek przy zachowaniu układu/menu i palety logo, bez nowej biblioteki UI. Schemat 6 bez zmian.

Wymagania cenowe 2026-11-04 (ADR-039): Cena bazowa z aktualnego cennika producenta; Allegro i PrestaShop z rzeczywistych odczytów API właściwego konta/oferty. Kanał >= bazowej zielony, poniżej czerwony. Braki/stare/nieporównywalne dane neutralne; nie zgadywać walut/VAT. Odczyty i porównania nie są wdrożone w 0.11.

Doprecyzowanie 0.11: właściciel zlecił czyszczenie listy Do poprawy. Usuwanie wskazanych wersji wpisów import_robocze z potwierdzeniem, spójną kopią bazy i atomową transakcją; bez usuwania Produktów, plików źródłowych i historii importy. Bez migracji.


Przyrost 0.12: właściciel 2026-11-05 zatwierdził ADR-035 (zakres ZIP)
odpowiedzią „tak” i „działamy”. Jeden szkic wskazuje jeden Produkt,
Produkt ma wiele szkiców. Trwała treść użytkownika, brak seedów. Migracja
6→7 z kopią, zachować migracje 1–6 i sumy. Zapis Produktów i szkiców
atomowy; istniejące Produkty bez nadpisania. Usuwanie powiązanego Produktu
blokowane. Edycja tytułu/HTML szkicu nie zmienia Produktu lub sekcji.
Cel późniejszy: wysyłka do szkiców Allegro; publikacja osobno. API nadal
niewdrożone. Raport docs/PRZYROST_0_12.md.


Przyrost 0.13 — jawne polecenie właściciela zastępuje ograniczenie 0.12
o niezmienności sekcji: wizualny opis i przeciąganie układu (ADR-040).
Edycja zmienia pełny opis i sekcje jednego szkicu atomowo, bez zmiany
Produktu, metadanych i odcisku importu. Otwarcie/anulowanie bez przepisania
źródła. Treść i układ wyłącznie użytkownika. Schemat 7 bez migracji.
HTML nie pobiera zasobów. Galeria pokazuje adresy bez zdalnych miniatur.


Poprawka 0.13.1 na polecenie właściciela: usuwanie wielu lokalnych szkiców
oraz wszystkich wyników bieżącego filtra. Zakres uchwycony przed
potwierdzeniem, domyślnie Nie, jedna kopia i atomowy zapis z kontrolą
wersji wszystkich wskazanych wpisów. Produkty i zdalne szkice bez zmian.
Schemat 7 bez migracji. Raport docs/POPRAWKA_0_13_1.md.


Przyrost 0.14: właściciel 2026-11-05 wymaga wyglądu inspirowanego Windows
11 z zachowaniem układu i wszystkich funkcji. Wspólny QSS i paleta Qt,
spójne kontrolki, płaskie menu, nowa typografia i kolory ikon zależne od
motywu. Logo i brand granat/turkus/fiolet/złoto zachowane. Bez wymiany
stosu, natywnego Mica, zmian bazy/modelu i danych użytkownika. Schemat 7.
Raport docs/PRZYROST_0_14.md. Audyt kandydata 1.0 nadal zaplanowany.


Poprawka 0.14.1 — polecenie właściciela: kolorowe ikony funkcji menu
oraz znaki Allegro/PrestaShop, lokalne zasoby z licencją. Nazwy, kolejność,
zwijanie i działanie zachowane. Wyłącznie prezentacja, bez zmiany danych,
modelu i schematu 7. Raport docs/POPRAWKA_0_14_1.md.


Przyrost 0.15 — jawne polecenie właściciela zastępuje wielorzędowy pasek
Produktów: cztery główne przyciski, pozostałe akcje w Więcej akcji i pod
prawym przyciskiem myszy. Współdzielone QAction, warunki wyboru i te same
procesy zapisu/usuwania. PPM w grupie zachowuje wybór, poza grupą wybiera
kliknięty wiersz, na pustym miejscu usuwa zaznaczenie. Shift+F10/Menu
zachowuje bieżący wybór. Schemat 7 bez migracji, bez zmian modelu/danych.
Pozostały układ i funkcje zachowane. Raport docs/PRZYROST_0_15.md.


Poprawka 0.15.1: właściciel zlecił krótsze etykiety menu Produktów.
Tekst skrócony, zakres usuwania i eksportu wyjaśniany dymkami. Bez zmiany
sygnałów, przypadków użycia, bazy lub danych. Schemat 7 bez migracji.
Dystrybucja przez zatwierdzoną gałąź pobieranie/vexlab-0.15 na GitHub.
Raport docs/POPRAWKA_0_15_1.md.


Przyrost 0.16 — polecenia właściciela 2026-11-05: Cenniki mają własną
bibliotekę dokumentów z nazwą, producentem, rokiem i wydaniem. Zapis źródła
nie tworzy Produktów; wybrane pozycje dodawane z PPM → Dodaj do katalogu.
Usuwanie dokumentów po potwierdzeniu i kopii pozostawia Produkty. Schemat 8,
zachować definicje i sumy migracji 1–7 (ADR-041). Z Produktów usunięto
przycisk importu kierujący do Cenników. Zdjęcia HTTPS w edytorze szkicu oraz
podgląd całej oferty z układem sekcji, przez port i odczyt w tle (ADR-042).
To zastępuje wcześniejsze ograniczenie braku pobierania obrazów w edytorze;
pozostały HTML nadal nie pobiera zasobów. Bez udawania integracji Allegro.
Raport docs/PRZYROST_0_16.md.


Przyrost 0.17 — właściciel 2026-11-06 zaakceptował pięć usprawnień Cenników
(ADR-043): podgląd obok listy, statusy Nowy / W katalogu / Inna cena /
Do poprawy, porównanie ceny z zapisaną ceną bazową w Decimal i ustawienie
Aktualny/Archiwalny per producent. Trzy główne akcje i menu/PPM. Ustawienie
nie nadpisuje cen Produktów; nie zgadywać walut/VAT, bez producenta brak
aktualnego cennika. Schemat 9 z kopią, zachować migracje 1–8 i ich sumy.
Szczegóły i ograniczenia: docs/PRZYROST_0_17.md.


Poprawka 0.17.1 (ADR-044), zgłoszenie właściciela 2026-11-06: jawny
wariant usuwania Produktów z powiązanymi lokalnymi szkicami po dodatkowym
potwierdzeniu ich liczby, domyślnie Nie. Domyślna blokada pozostaje;
rozszerzony zapis tylko po drugim potwierdzeniu, w jednej transakcji
z kontrolą ID/wersji szkiców i Produktów oraz kopią. Bez operacji w
kanałach sprzedaży. Wyraźne ostrzeżenie przy błędzie. Schemat 9 bez migracji.
Raport docs/POPRAWKA_0_17_1.md.


Kierunek właściciela 2026-11-06: przyszły katalog z Subiekta tylko do
odczytu; ZIP ofert nie tworzy Produktów w Subiekcie ani lokalnym katalogu.
Rozdzielenie importu ofert i katalogu wymaga osobnego etapu/modelu powiązań;
nie jest wdrożone w 0.17.1. Obecne dane zachować. Plan zużycia dysku:
stronicowanie, zdjęcia na żądanie, limitowany/czyszczony cache i retencja
kopii do dopracowania; konkretne limity nieustalone. Szczegóły w ROADMAP.md.


Przyrost 0.18 (ADR-045), polecenie właściciela 2026-11-06: opcjonalny
EAN-8/EAN-13 w mapowaniu i zapisanym cenniku, Do poprawy, formularzu
Produktu, szczegółach i eksporcie CSV. Tekst, zachowane zera, kontrola
cyfry kontrolnej, bez generowania i unikalności EAN; SKU nadal kluczem.
Schemat 10 z kopią, zachować migracje 1–9. Brak EAN jest poprawny.
Przyszły odczyt katalogu z Subiekta i rozdzielenie ZIP pozostają osobnym
etapem bez zapisów w Subiekcie. Raport docs/PRZYROST_0_18.md.


WYMAGANIE właściciela 2026-11-06: w przyszłej integracji Allegro zakładka
Szkice ma pobierać rzeczywiste szkice z wybranego konta, pokazywać ich treść
oraz pozwalać na edycję i zapis przez API bez otwierania strony Allegro.
Rozróżnić lokalne i zdalne szkice, obsłużyć aktualność, konto i konflikty.
Zapis szkicu nie publikuje oferty. Zaplanowane w ROADMAP.md, niewdrożone.

WYMAGANIE właściciela 2026-11-06: zaplanować wspólny widok zamówień
Allegro i PrestaShop z rozwijanymi filtrami statusów i rzeczywistymi
licznikami według dostarczonego wzorca. Filtrowanie po kanale i koncie,
szczegóły oraz aktualność odczytu; mapowania statusów danymi użytkownika.
Nie zgadywać znaczenia Indywidualne ani reguły Po terminie. Ręczne tworzenie
zamówień wymaga doprecyzowania. Szczegóły w ROADMAP.md; niewdrożone.

Przyrost 0.18 uzupełnia ADR-046: bazowa z wybranego aktualnego cennika,
aktualizacja z historią poprzednika i atomowym przejęciem statusu, jawne Nowy,
kliknięcie przyczyny Do poprawy, reset kreatora, precyzja kwot XLSX,
szybkie akcje w preferencjach i seryjne zdjęcia zaznaczenia po SKU.
Adres producenta danymi użytkownika; publiczny Shopify, bez zaszytego Evotech.
Jedna kopia na serię, limit nowych zdjęć, anulowanie między żądaniami.
Audyt bieżącego kodu: docs/AUDYT_TECHNICZNY_0_18.md; audyt UX 1.0 nadal osobno.

Przyrost 0.19 (ADR-047), kontynuacja właściciela po 0.18: profile układów
cenników jako dane użytkownika w profile_cennikow, rozpoznawanie po pełnych
nagłówkach/kolejności, kilka dopasowań wymaga wyboru. Propozycje podstawowych
kolumn dla nowych układów, bez zgadywania ceny/VAT/waluty/producenta.
I/O w tle, walidacja mapowania wspólna z importerem. Producent widoczny,
mapowanie i próbka zwijane; zapisy profilu/cennika/katalogu rozdzielone.
Zgoda na cache formuł tylko dla bieżącego pliku. Schemat 10 bez zmian.
Raport docs/PRZYROST_0_19.md; nie oznacza wdrożenia integracji ani audytu UX.

Przyrost 0.20 (ADR-048) zastępuje obowiązkowe lokalne powiązanie szkicu
z Produktem z ADR-035/0.12. Nowe szkice ZIP mają brak produkt_id i wersji
Produktu; dawne relacje zachować. Nie tworzyć kartotek z paczki i nie
udostępniać dawnego przycisku dodawania Produktów z ZIP. Zapis atomowy,
deduplikacja i własna wersja szkicu pozostają. Schemat 11 z kopią;
opublikowane migracje 1–10 i sumy bez zmian. Starych danych nie usuwać.
Właściciel potwierdził 2026-11-06 **Subiekt GT**, wyłącznie odczyt katalogu.
Konektor nie jest wdrożony; plan docs/SUBIEKT_GT_ODCZYT_PLAN.md. Nie wybierać
mechanizmu dostępu/licencji/sekretów bez przygotowania. Raport docs/PRZYROST_0_20.md.

Poprawka 0.20.1 — bezpośrednie polecenie właściciela: grupy bocznego menu
są rozwijanymi belkami. Kliknięcie nie nawiguje; kolejność i ikony zachowane.
Ręczne rozwinięcie zapamiętywane w preferencjach, nawigacja odsłania aktywną
grupę. Globalny tryb ikon zachowuje poprzedni wybór grup. Schemat 11 bez zmian.
Raport docs/POPRAWKA_0_20_1.md; nie zmienia zakresu integracji.

Dodatkowy zakres 0.20.1 z polecenia właściciela: SzczegolyPaczki (także z listy
szkiców) pokazuje zdjęcia w galerii i sekcjach zamiast URL-i. Wspólny port
PodgladZdjec/ObrazyOferty, asynchroniczne odczyty, ograniczony cache w pamięci,
bez zapisu obrazów w bazie/dysku. Bezpieczny tekst przeniesiony do wspólnego
modułu tekst_podgladu; nadal blokuje zasoby HTML. Zamknięcie zatrzymuje kolejkę
podglądu i ignoruje spóźniony wynik. Dane użytkownika i schemat 11 bez zmian.

Poprawka 0.20.2 na polecenie właściciela: kolorowe belki nawigacji w palecie
logo, warianty jasne/ciemne i stany interakcji. Belki 13 px zaokrąglenia,
zakładki/Dashboard i przycisk zwijania 12 px. Tylko prezentacja; kolejność,
ikony, stan grup, baza i funkcje zachowane. Raport docs/POPRAWKA_0_20_2.md.

Poprawka 0.20.3 — właściciel zaakceptował dopracowanie menu: subtelne
zwinięte belki, silniejszy akcent po rozwinięciu, większe odstępy po grupie,
wspólne marginesy i brak wymuszania szerokości poza viewport nawigacji.
Nie przywracać poziomego przesuwania menu; zachować responsywne szerokości
belek i zakładek, tryb ikon i dotychczasowe funkcje. Schemat 11 bez zmian.
Raport docs/POPRAWKA_0_20_3.md.

Poprawka 0.20.4 — polecenie właściciela 2026-11-07: natywny pasek tytułu
ma podążać za motywem. Adapter DWM podłączony w bootstrapie, kolory z Design
Systemu; Windows 11 obsługuje kolor nagłówka, Windows 10 ciemny wariant
systemowy. Zachować systemowe przyciski, ramkę i obsługę okien. Bez zmian
danych, zależności lub schematu 11. Raport docs/POPRAWKA_0_20_4.md.

Przyrost 0.21 — kontynuacja roadmapy na polecenie właściciela 2026-11-07:
miniatury katalogu na żądanie, bez pełnego odczytu BLOB przy starcie GUI.
Port ograniczonej partii ID/wersja, osobna metadana ma_zdjecia w DTO,
odczyt w tle i ograniczony cache Qt (ADR-049). Zachować zakres zaznaczeń,
operacje masowe i pomijanie istniejących zdjęć w serii. Schemat 11 bez
migracji; stronicowanie samych rekordów i konektor GT nadal niewdrożone.

Przyrost 0.22 — kontynuacja roadmapy 2026-11-07: stronicowany odczyt
katalogu w SQLite (100/250/500), globalny filtr/sortowanie i liczniki.
Zaznaczenia według ID/wersji są niezależne od strony oraz widoku. Pełne
wyniki pobierane tylko na jawną akcję; odświeżenie dodatkowo aktualizuje
jawnie zaznaczone rekordy. Nie zawężać eksportu/usuwania wszystkich do strony.
Schemat 11 bez migracji. ADR-050 i docs/PRZYROST_0_22.md. Konektor GT nadal
niewdrożony; przygotowanie nie jest dowodem jego działania.

Przyrost 0.23 — kontynuacja roadmapy 2026-11-07: strony pozycji Cenników
100/250/500, lekki indeks globalnych ocen i ograniczony odczyt JSON SQLite.
Duplikaty wykrywać w całym dokumencie, nie tylko stronie. Wybór między
stronami i dodanie wyłącznie wskazanych indeksów zachowane; przeliczenie
wyboru przed zapisem pozwala wybrać jedną z duplikowanych pozycji.
Schemat 11 bez migracji. ADR-051 i docs/PRZYROST_0_23.md.
Właściciel potwierdził: baza GT na serwerze, klient GT na laptopie.
Nie zgadywać sposobu autoryzacji, instancji, schematu ani licencji Sfery.


Przyrost 0.24 (2026-11-07): port OdczytKatalogu i serwis przeglądania
wydzielone od lokalnych komend. Ustawienia → Subiekt GT — przygotowanie
połączenia → Sprawdź środowisko / Kopiuj raport: ręczny odczyt lokalnych
metadanych Windows w tle. Nie testuje serwera, Sfery ani licencji.
Brak konektora GT, migracji i nowych zależności. Licencja Sfery nieustalona.
ADR-052 i docs/PRZYROST_0_24.md. Zachować dotychczasową edycję lokalną;
przyszłe źródło GT wymaga zewnętrznej tożsamości i blokady komend zapisu.


2026-11-08 — właściciel potwierdził brak Sfery, wskazał S2S e-mo, następnie
wybrał docelową integrację bez pośredników i odłożenie GT. Nie uznawać
wcześniejszej propozycji bezpośredniego SQL za ostateczny wybór mechanizmu.
Teraz priorytet Allegro; właściciel ma aplikację produkcyjną.
Przyrost 0.25/ADR-053: sesja Device Flow wyłącznie w pamięci, /me i lista
szkiców INACTIVE. Edycja/zapis zdalnych szkiców nadal kolejny krok, bez
publikacji. Nie utrwalać sekretów pod pretekstem zapamiętywania sesji.
Raport i instrukcja: docs/PRZYROST_0_25.md.


Przyrost 0.26 — polecenie właściciela 2026-11-08: konfiguracja Allegro
w Ustawienia → Integracje, z zapamiętaniem na Windows. Zastępuje zakaz
utrwalania z sesji 0.25 w tym jawnym zakresie. ADR-054: port MagazynAllegro,
DPAPI bieżącego użytkownika, wyłącznie szyfrogram, odnowienie tokenu oraz /me
przed sukcesem. Rozłącz i zapomnij usuwa zapis; zamknięcie go zachowuje.
Schemat 11 i zależności bez zmian. Raport docs/PRZYROST_0_26.md.
Allegro jest docelowym wspólnym obszarem wszystkich operacji kanału: nowe
zamówienia i ich obsługa, szkice, aktywne oferty, ceny/stany i dalsze działania
udostępniane przez API. Tylko konfiguracja konta jest w Ustawieniach. Nie
utożsamiać panelu Allegro z samą listą szkiców. Te przyszłe procesy i wspólna
filtracja zamówień po Allegro/PrestaShop wymagają kolejnych implementacji;
nie dodawać udawanych statystyk lub działań w tym przyroście.


Poprawka 0.26.1 — polecenie właściciela 2026-11-08: Ustawienia → Integracje
to wspólne miejsce konfiguracji Allegro, Subiekta GT i przyszłych integracji.
Osobne zakładki, zachowana diagnostyka i zapamiętywanie Allegro. Skrót
z Allegro wybiera jego zakładkę. GT nadal odłożony; nie dodawać fikcyjnych
połączeń. Schemat 11 i zależności bez zmian. docs/POPRAWKA_0_26_1.md.


Przyrost 0.27 — polecenie właściciela 2026-11-08: przyciski jak na nowym
screenie referencyjnym. Niebieskie główne akcje, ciemne pomocnicze, ikony,
zaokrąglenia i karty szybkich akcji z opisem. To zastępuje złote wypełnienie
przycisków; logo, układ i grupy menu zachowane. Nie kopiować liczb/kont
z demonstracji. Nie włączać niewdrożonych funkcji. Menu nowej oferty oraz
odczyt Allegro prowadzą wyłącznie do już zaimplementowanych procesów.
Schemat 11 bez zmian. Szczegóły docs/PRZYROST_0_27.md.


Przyrost 0.28 — właściciel 2026-11-08 zaakceptował podział Ustawień:
Ogólne / Integracje / Dane i kopie / O programie. W Integracjach lista usług
ze stanem i konfiguracja obok; Dane aplikacji Allegro zwijane, akcje zależne
od rzeczywistego stanu połączenia. Nie zastępować obszarów pracy ustawieniami
konta. GT i PrestaShop nadal w przygotowaniu. Kopia dotychczasowa, diagnostyka
istniejącym przypadkiem użycia. Schemat 11 i zależności bez zmian.
Szczegóły docs/PRZYROST_0_28.md.


Przyrost 0.29 — polecenie właściciela 2026-11-08: kafelki KPI mają mieć
pełne białe ikony na kolorowych polach 56 px oraz jasne niebieskie/zielone/
pomarańczowe/fioletowe tła jak na dostarczonym wycinku. Paleta PALETA_KPI,
komponent KafelekKPI, lokalne SVG z licencjami i atrybucją. Nie przywracać
samych cienkich ikon. Nie kopiować demonstracyjnych metryk/procentów.
Schemat 11 i zależności bez zmian. docs/PRZYROST_0_29.md.


Przyrost 0.30 (2026-11-08): pasek producentów wyłącznie z rejestru użytkownika, bez stałych marek; wyszukiwanie nazwa/SKU/EAN, filtry zdjęcia/ceny, lista i kafelki ze wspólnym wyborem oraz akcje wierszy. Schemat 11 bez zmian. Szczegóły: docs/PRZYROST_0_30.md.


Przyrost 0.31: podgląd rzeczywistego szkicu Allegro (tytuł, cena, galeria, opis) z listy INACTIVE. Bez zapisu i publikacji; edycja pozostaje kolejnym etapem. Schemat 11 bez zmian. [Raport](docs/PRZYROST_0_31.md), [ADR-055](docs/adr/ADR-055-podglad-szkicu-allegro.md).


Poprawka 0.31.1 — właściciel zaakceptował spokojniejszą nawigację: jednolite granatowe nagłówki, bez kolorowych ramek; subtelne kolorowe strzałki, niebieska aktywna zakładka i mniejsze odstępy. Zastępuje kolorowe tła grup z 0.30.7; paleta KPI bez zmian. Szczegóły docs/POPRAWKA_0_31_1.md.


Przyrost 0.32: karta Integracje z dwiema kartami kanałów, logotypami i Zarządzaj oraz górny pasek z kanałami, statusem, ustawieniami i profilem według nowej referencji właściciela. Tylko potwierdzone dane sesji; brakujące liczniki/limit/wersja oznaczone —, PrestaShop nadal w przygotowaniu. [Opis](docs/PRZYROST_0_32.md).


Przyrost 0.33: ekran Allegro według referencji 2026-11-09 — nagłówek, KPI, zakładki, filtry, tabela i panel szczegółów. Odczyt INACTIVE działa; pozostałe stany, metryki i polecenia zapisu są jawnie niedostępne, bez danych demo. [Opis](docs/PRZYROST_0_33.md), [ADR-056](docs/adr/ADR-056-przestrzen-allegro.md).


Przyrost 0.34 — właściciel 2026-11-09: płaskie, kompaktowe przyciski w całym programie według wzoru, cienka ramka i promień 6 px. Nowy biało-srebrny znak VEX w nagłówku i ikonie programu zastępuje herb; nazwa VexLab bez zmian. Dane i działania bez zmian. [Opis](docs/PRZYROST_0_34.md).


Przyrost 0.35 — nowa referencja i prompt właściciela 2026-11-09 zastępują
stary układ głównego Dashboardu: siedem KPI, sprzedaż, statusy, alerty,
rankingi/zamówienia, magazyn, aktywność, AI i szybkie akcje. Tylko główny obszar;
sidebar/topbar/logo zachować. Agregaty lokalne, cache 30 s, konfigurator sekcji
w preferencjach; bez fikcyjnych metryk kanałów i wykresów. Integracje nadal
zgodnie z rzeczywistym wdrożeniem. [Opis](docs/PRZYROST_0_35.md).

Poprawka 0.35.1 — polecenie właściciela: AI Center jak nowy wycinek,
ciemne kafelki 2+2+1 z ikonami i „Otwórz kreatora” w nagłówku; bez dolnych
trzech akcji. Logo VEX bez dodawanego czarnego tła w rendererze. Nie kopiować
przykładowych statystyk/procentów. [Opis](docs/POPRAWKA_0_35_1.md).

Przyrost 0.36 — kontynuacja roadmapy 2026-11-09: Allegro obsługuje odczyt
wszystkich stanów listy oraz ACTIVE/INACTIVE/ACTIVATING/ENDED, podgląd szczegółów
i liczniki całego wyniku API. Dashboard ma rzeczywisty licznik ACTIVE.
Cache liczników 30 s, sesja/konto/środowisko, wyłącznie w pamięci i odczyty
w tle. Bez zapisu/publikacji/nowych uprawnień. Lista do 10 000, po 50 ofert;
nie utożsamiać tego limitu aplikacji z limitem API. ADR-058 i raport 0.36.

Poprawka 0.36.1 — większe, jednakowe pola miniatur Allegro 64×64, wiersze76,
kolumna80; proporcje zachowane, białe pola także dla braków, bez myślnika obok.
Tylko prezentacja. [Opis](docs/POPRAWKA_0_36_1.md).

Polecenie właściciela 2026-11-09 „wysyłaj za każdym razem”: każdą gotową,
sprawdzoną wersję ZIP publikować automatycznie na dotychczasowej gałęzi
pobieranie/vexlab-0.15 repozytorium vexuslordo/Centrum-Ofertowe, z SHA256
i sprawdzeniem pobranego pliku. To stała autoryzacja nowych gotowych paczek;
nie pytać ponownie przy każdym przyroście. Publikować wyłącznie ZIP+SHA,
nie commitować źródeł aplikacji i nie zmieniać main.

Aktualizacja właściciela 2026-12-09: zatwierdzono publikację przygotowanych
źródeł 0.103.4 oraz scalenie zmian organizacji repozytorium i źródeł do main.
Zmiany programu nadal rozwijać w osobnych gałęziach i przeglądać przez PR.
Zachować dotychczasowe paczki i historię dystrybucji.

Poprawka 0.36.2 — doprecyzowanie właściciela „Allegro jak Dashboard”:
pięć KPI Allegro ma ciemną bazę i delikatną kolorową poświatę, zamiast
pełnego wypełnienia; odpowiednik jasnego motywu. Dashboard i dane bez zmian.
[Opis](docs/POPRAWKA_0_36_2.md).

Poprawka 0.36.3 — właściciel przywrócił pionowe karty integracji na Dashboardzie:
logo u góry, status i dane poniżej. Ponownie użyć PanelIntegracji, zamiast
tabeli pięciu statusów. Allegro: potwierdzone konto i licznik „Aktywne”,
nie udawać łącznej liczby ofert lub limitu API. [Opis](docs/POPRAWKA_0_36_3.md).

Przyrost 0.37 — propozycje edycji szkicu INACTIVE: formularz tytułu/sekcji,
plik roboczy JSON, kontekst konta/środowiska/oferty, kontrola aktualności GET
z zachowaniem pracy. **Nie zapisuje zmian w Allegro.** Aktualny kontrakt
zapisu niepotwierdzony: developer.allegro.pl zablokowane w polityce środowiska.
Projekt dostępu do tej domeny zapisany (requires_publish=true), nie oznacza
zastosowania konfiguracji. Dopiero po faktycznym odblokowaniu potwierdzić
kontrakt i obsługę konfliktów; nie zakładać If-Match/ETag i nie udawać, że
sam preflight GET chroni atomowo. Nie rozszerzać OAuth/transportu w tym etapie.
Bez migracji, nowych zależności lub zapisu Produktów. ADR-059 i raport 0.37.


Przyrost 0.38 — kontynuacja roadmapy 2026-11-09: właściciel dostarczył
swagger.yaml, co zastępuje blokadę dokumentacji z 0.37. Potwierdzany PATCH
wyłącznie zmienionego tytułu/opisu INACTIVE, preflight z kontrolą kontekstu
oraz jawne ostrzeżenie o braku atomowego zapisu warunkowego. 200 wymaga
GET, 202 ręcznego sprawdzenia operacji/treści; bez automatycznych ponowień.
Trwały techniczny rejestr blokuje nieznany wynik po restarcie. Bez wymuszania
konfliktu, publikacji, zmian Produktów i migracji. Opcjonalna zgoda zapisu
wymaga offers:write i ponownego połączenia; stary odczyt zachowany.
ADR-060 i docs/PRZYROST_0_38.md. Dalsze etapy: inne pola i tworzenie szkiców,
zamówienia/metryki — osobne procesy, bez obchodzenia blokad tego zapisu.


## Przyrost 0.39 — ekran Allegro do oceny, 2026-11-10

Polecenie właściciela: spokojny, profesjonalny wzorzec najpierw tylko w Allegro,
z zachowaniem funkcji, logo i miniatur. Płaskie panele, spójna typografia,
odstępy i czytelniejsza tabela w obu motywach. Nieczynne przyszłe działania
zebrane w menu; nowego stylu nie przenosić na resztę bez oceny właściciela.
Zmiana zgody na zapis przez osobny Device Flow bez usuwania połączenia:
stara sesja/zapis zachowane do sukcesu, to samo konto/środowisko, obsługa
anulowania/odmowy. Schemat 11 i dane użytkownika bez zmian. Właściciel
potwierdził zapis tytułu/opisu w 0.38. Raport: docs/PRZYROST_0_39.md.
Następny etap: ZIP → nowe szkice Allegro, zdjęcia, walidacja i raport;
publikacja jako osobna potwierdzana akcja. W 0.39 niewdrożony.


Poprawka 0.39.1 — polecenie właściciela 2026-11-10: KPI Allegro mają
kolorystykę Dashboardu (granatowa baza i subtelna kolorowa poświata), zamiast
płaskich teł 0.39. Statusy tabeli i szczegółów: Aktywna zielona, Zakończona
czerwona, Szkic żółty; czytelne także po zaznaczeniu i w obu motywach.
Bez zmiany funkcji, układu, logo, miniatur, danych lub schematu 11.
Raport: docs/POPRAWKA_0_39_1.md.


## Przyrost 0.40 — nowe szkice Allegro z ZIP, 2026-11-12

Właściciel potwierdził 0.39.1 i zlecił kolejny etap. Wdrożono plan paczki,
dopasowanie istniejących produktów Katalogu Allegro, odczyt parametrów,
zdjęcia przez upload HTTPS i potwierdzane tworzenie wyłącznie INACTIVE.
Raport pozycji, bezpieczny CSV, anulowanie między żądaniami i trwały
rejestr zapobiegający ponawianiu nieznanych wyników. Produkty lokalne/GT
bez zmian; brak publikacji i tworzenia nowych kartotek Allegro.
Pierwszy zakres: obrazy podane linkami HTTPS, pojedyncze wartości parametrów;
warunkowe wymagania, dostawa i GPSR dodatkowo walidowane przez Allegro,
bez zgadywania ustawień. Nie utożsamiać INACTIVE z gotowością do sprzedaży.
Schemat 11, bez migracji i nowych zależności. ADR-061 i docs/PRZYROST_0_40.md.
Nie wykonywano testowych zapisów na koncie właściciela. Kolejny odbiór:
jedna rzeczywista pozycja i raport; rozszerzenie ustawień publikacji osobno.


## Poprawka 0.40.1 — rozpoznanie gotowych ofert, 2026-11-13

Właściciel dostarczył ZIP do reprodukcji nieznanego układu. Dodano jawny
kontrakt listy obiektów sku/title/html/images/sections, z opcjonalnymi
EAN/ceną/tekstem dopasowania. Bez reguł producenta lub nazw plików. Własne
profile nadrzędne, kilka zbiorów → wybór; błędy rekordów pozostają widoczne.
Rzeczywista paczka: 200 ofert, 800 sekcji, 201 zdjęć galerii; parser i GUI
sprawdzone na pustym katalogu profili, źródło bez zmian. Schemat 11.
Raport docs/POPRAWKA_0_40_1.md i ADR-062. Bez publikacji na Allegro.

Dalsze wymagania właściciela z rozmowy: Allegro jest całym obszarem obsługi
kanału — zamówienia i ich realizacja, oferty, rozliczenia oraz wnioski o zwrot
prowizji, zgodnie z API. Konfiguracja w Ustawienia → Integracje. Obowiązkowy
osobny formularz Allegro → Nowa oferta → Utwórz ręcznie, bez ZIP-a i bez
obowiązkowego lokalnego Produktu. Import ZIP jako druga ścieżka. Zapis szkicu
i osobno potwierdzana publikacja. Formularz ręczny i pozostałe nowe obszary
nie są wdrożone w 0.40.1; nie uznawać importera za całość modułu Allegro.


Poprawka 0.40.2 — pełny podgląd domyślnie z galerią i sekcjami oraz poprawne
podłączenie portu zdjęć bez zapisywania lokalnego szkicu. Oba motywy,
przewijanie długiej treści i maksymalizacja. Schemat 11, dane bez zmian.
Raport docs/POPRAWKA_0_40_2.md.
Właściciel zgłosił również nowe produkty nieobecne w Katalogu Allegro:
konieczna osobna ścieżka kategorii/parametrów i jawnego zgłoszenia produktu,
bez wymuszania dopasowania do cudzej kartoteki. To rozszerza wcześniejszy
zakres wyłącznie istniejących produktów; publikacja oferty nadal osobno.


Przyrost 0.41 — polecenie właściciela 2026-11-13 rozszerza dotychczasowy
zakres o nowe produkty nieobecne w Katalogu Allegro. Oddzielny, jawny tryb
kategorii/parametrów, wspólne szablony i źródła SKU/EAN. Jeden potwierdzany
POST definiuje produkt i szkic INACTIVE; potwierdzenie ujawnia skutek
katalogowy. GET oferty i produktu, trwała deduplikacja i blokada nieznanych
wyników. Bez publikacji sprzedaży, lokalnych Produktów/GT lub migracji.
ADR-063 i docs/PRZYROST_0_41.md. Formularz ręczny bez ZIP-a oraz zamówienia,
obsługa i zwroty prowizji pozostają wymaganym kolejnym zakresem.


Przyrost 0.42 — polecenia właściciela 2026-11-13: masowa edycja w oknie
przygotowania ZIP (wybór, tytuły/ceny/ilości, wspólne wybrane parametry),
automatyczne SKU/EAN z każdej pozycji oraz wyszukiwanie całego konta Allegro
przez API i lista Wszystkie. Źródłowe dane/ZIP i schemat 11 bez zmian.
Konto/środowisko i trwała blokada ponowień zachowane; publikacja osobno.
Wszystkie do 100 000 w pamięci, strony do kontraktowego offset+limit 10 mln,
bez cichego obcinania. ADR-064/065 i docs/PRZYROST_0_42.md. Nie zastępuje
ręcznego formularza bez ZIP-a ani przyszłej obsługi całego kanału Allegro.


Przyrost 0.43 — polecenia właściciela 2026-11-13: GPSR, dostawa/lokalizacja,
warunki i faktura w nowych szkicach, GET potwierdza zapis. sale:settings:read
w Device Flow, odnowienie zgody bez zmiany checkboxa. Producent kategorii
i GPSR odrębne. Bez generowania instrukcji/seedów lub nowych rejestrów.
Sygnatura nowych ofert = SKU. Potwierdzana naprawa dawnych sygnatur tylko
własnych zapisanych INACTIVE, osobny trwały rejestr PATCH/202. Bez cichego
przepisywania cen, treści lub GPSR dawnych ofert. Parametry Wymagane/Dodatkowe,
źródła zaawansowane, automatyczne SKU/EAN per pozycja. Schemat 11 bez zmian.
Publikacja osobno; komplet wymaga pozytywnej walidacji Allegro, bez obietnicy
przy braku dowodu. ADR-066 i docs/PRZYROST_0_43.md. Dalsze zakresy zachowane.


Poprawka 0.43.1 — zgłoszenie właściciela: GPSR/dostawa nie otwiera się.
Formularz pokazuje się przed żądaniami API, listy w tle, widoczny status
błędu i ponowienie. Odczyty częściowe nie blokują pozostałych zakładek;
błędy wybranych wymaganych danych nadal blokują wysyłkę przed uploadem.
Brak zapisu po błędzie lub zmianie sesji. Schemat i dane bez zmian.
Raport docs/POPRAWKA_0_43_1.md.


Poprawka 0.43.2 — właściciel 2026-11-13 usunął wymóg ręcznej lokalizacji:
domyślnie adres z konta Allegro przez pominięcie location w POST. Opcjonalna
inna lokalizacja nadal dostępna, jawnie wybierana i walidowana w całości.
Istniejące własne lokalizacje i odciski zachowane. Bez migracji i zmian
GPSR lub zgód. docs/POPRAWKA_0_43_2.md.

Doprecyzowanie 0.43.2: właściciel wymaga widocznego wyboru ręcznego numeru
katalogowego albo SKU każdej pozycji paczki, bez szukania w Zaawansowane.
Masowo ręczny kod jest wspólny tylko dla wskazanych pozycji; tryb paczki
pozostawia indywidualne kody i EAN. Zmiana trybu jawnie zaznacza parametr.


Przyrost 0.44 — VAT według krajów na polecenie właściciela. Jawny wybór
krajów i stawek, metadane kategorii GET /sale/tax-settings, opcjonalna kopia
z własnej oferty tej samej kategorii. Bez automatycznego rozpoznawania
aktywnych rynków lub przeliczania cen brutto. POST taxSettings i GET
potwierdzający, bez ponownego POST po niepewnym wyniku. Bez migracji,
nowych zgód i publikacji sprzedaży. ADR-067, docs/PRZYROST_0_44.md.


Poprawka 0.44.1 — zgłoszenie właściciela: pusta lista VAT. Pomijanie
value:null („Wybierz”) w metadanych; OUT_OF_SCOPE_OF_VAT → 0.00 przy
zachowaniu etykiety i wymogu zwolnienia. Nieznane kody nadal odrzucane.
Bez migracji, zmiany cen i publikacji sprzedaży. docs/POPRAWKA_0_44_1.md.


Przyrost 0.45 — właściciel wymaga prostszego i nowocześniejszego okna
nowych szkiców, zgodnego z Dashboardem. Jeden ekran do oceny: dwie sekcje,
edycja nad tabelą, walidacja/tworzenie na dole, rzadsze działania w menu.
Zachować funkcje i ich blokady, logo, miniatury i dane. ADR-068. Poprawka
VAT 0.44.1 włączona w ZIP 0.45, bez osobnej publikacji 0.44.1.


Poprawka 0.45.1 — zgłoszenie właściciela: wąskie okno GPSR/dostawy.
Minimalna geometria w jednostkach logicznych, rozmiar początkowy po
zbudowaniu formularza, ograniczone dostępnym ekranem. Okno nadal
rozszerzalne, zakładki i funkcje zachowane. docs/POPRAWKA_0_45_1.md.


Przyrost 0.46 — właściciel: miniatury 64×64 w planie Allegro, kolory
Dashboardu, znak zamiast Gotowa i informacja po wysyłce. Wspólne komponenty
obrazów/palety, odczyt w tle, podsumowanie tylko potwierdzonych ID, oddzielne
błędy/unknown. Stan DTO/raport bez zmian. ADR-069, docs/PRZYROST_0_46.md.


Przyrost 0.47 — właściciel wymaga kontroli opublikowanych ofert, aby nie
dublować. API całego konta po SKU oraz dokładnym tytule/EAN, bez filtra
statusu; wyniki Już na Allegro z ID, pominięcie przed nowym POST. Błędy
i niepełny odczyt blokują. ADR-070, docs/PRZYROST_0_47.md.

Kolejny etap właściciela: wspólne przygotowanie i wybór kanałów Allegro /
PrestaShop / oba, właściwy układ treści, równoległa obsługa wysyłek i wyniki
per kanał z ochroną przed duplikacją przy ponowieniu. Teraz bez wdrażania
publikacji PrestaShop. Dotychczasowa osobna publikacja Allegro zachowana.


Doprecyzowanie właściciela w 0.47: przycisk Parametry produktów przeniesiony
do lewego panelu Dane produktów; ten sam formularz masowy i zakres zaznaczenia.


Poprawka 0.47.1 — właściciel wymaga widocznego wskazania na listach wyboru.
QComboBox w trybie listy zamiast menu, kontrastowe niebieskie zaznaczenie
z białym tekstem i akcentem, bez zmiany wartości i obsługi parametrów.
Oba motywy, test renderowanego koloru i klawiatury. docs/POPRAWKA_0_47_1.md.


Przyrost 0.48 — właściciel: niepotwierdzone 43 pozycje nie oznaczają
przesłano0. Osobne liczniki, widoczny odczyt, zachowane ID i blokada tworzenia
niepotwierdzonych w UI. Panele jak operacyjne kafelki Dashboardu; miniatury
64×64 także w Ofertach z paczki, reset starych odczytów. ADR-071. Bez zmiany
bazy lub użytkowych danych, bez ponownego POST. docs/PRZYROST_0_48.md.


Przyrost 0.49 — właściciel zaakceptował uzupełnianie istniejących Produktów
z własnych ofert Allegro i wymaga nazwy Producenta w bazie. Parametr Producent/
Marka ze słownika kategorii, nigdy Producent GPSR. Nowy wpis rejestru albo
jednoznaczne aktywne dopasowanie po nazwie; zachowane lokalne przypisania.
Wspólny Produkt, osobne powiązania env/konto/ID; SKU wymagane, EAN nie scala.
Podgląd, jawny import do500 pozycji/partię, galerie do16 i64MiB, zachowane
ręczne pola, atomowy zapis z kopią. Ręczna dostępność niezależna od stanu
magazynu i publikacji, filtry i osobne potwierdzane kończenie aktywnych
ofert bieżącego konta. Unknown tylko GET, znacznik przed PATCH. Schemat11→12
z kopią/rollback i bez destrukcji starych danych. ADR-072, docs/PRZYROST_0_49.md.

Doprecyzowanie właściciela: sekcja Oferty (Nowe/Szkice/Aktywne) ma być miejscem
wspólnej pracy dla Allegro i PrestaShop, z osobnymi ustawieniami i wynikami
kanałów. Import Produktów przygotowuje powiązania; nie zastępuje tej sekcji.
Synchronizacja zmian i publikacja PrestaShop oraz Subiekt nadal kolejnymi etapami.


Poprawka 0.49.1 — krótkie liczniki wyniku wysyłki, Do wysłania zamiast Gotowe w walidacji. Import listy konta po100 z adaptacyjnym zmniejszeniem przy ROZMIAR; bez zmiany bazy i limitu HTTP. docs/POPRAWKA_0_49_1.md.


Poprawka 0.49.2 — pasek postępu i liczniki pobierania listy ofert, sprawdzania i przygotowania zdjęć; wynik zapisu i suma bieżącej listy. Błąd zachowuje ostatni postęp. Bez migracji. docs/POPRAWKA_0_49_2.md.


Przyrost 0.50 — właściciel wymaga nazwanych własnych informacji bezpieczeństwa i kodów taryfy jako danych użytkownika zachowanych przy aktualizacji. ADR-073. Port + atomowe pliki w szablony_ofert, bez seedów i migracji. Jawny wybór/zapis/usunięcie, taryfa także w edycji masowej. Zawiera pasek postępu importu 0.49.2 (nieopublikowany osobno). docs/PRZYROST_0_50.md.


Przyrost 0.51 — realizacja wymaganego formularza ręcznej oferty bez ZIP/Produktu oraz wejście z lokalnych Szkiców do istniejącego przygotowania Allegro. Właściciel dodatkowo wymaga zdjęć z dysku: normalizowane kopie JPEG w danych użytkownika, odwołania SHA256, podgląd i binarny upload /sale/images po potwierdzeniu. ADR-074. Bez migracji i publikacji sprzedaży. Dane zachowane. docs/PRZYROST_0_51.md.


Przyrost 0.52 — osobno potwierdzana publikacja INACTIVE przez komendy ACTIVATE, odczyt ACTIVE jako jedyny sukces, trwały dziennik i bez ponawiania PUT po nieznanym wyniku. Wybrane ID bieżącego konta, odcisk danych przed zleceniem, bez wznawiania ENDED. ADR-075. Równocześnie poprawka błędu pobierania produktów: do3 ponowień GET i wznowienie pełnych stron w pamięci po kontroli początku/licznika; brak częściowego importu. Schemat katalogu12 bez zmian. docs/PRZYROST_0_52.md.

Doprecyzowanie 0.52: QRunnable bez autoDelete, zwalnianie zadań/sygnałów w GUI po rzeczywistym zakończeniu pracy puli. Regresja: sygnał zakończenia przed wyjściem run nie umożliwia zamknięcia okna ani przedwczesnego usunięcia zadania.


Przyrost 0.53 — właściciel wymaga prostszej edycji jak w Allegro i drag & drop. Jeden przewijany ręczny formularz z edytowanymi bezpośrednio kartami, bez bocznej listy/zagnieżdżonych zakładek. Pliki do galerii/opisu (tylko kopiowanie), miniatury do opisu i sekcje za uchwyt; przyciski alternatywne. Zachowane układy, formatowanie, źródło bez zmian przy otwarciu, podgląd i istniejący zapis/API. Schemat12 bez zmian. ADR-076, docs/PRZYROST_0_53.md.

0.54: nowoczesny wygląd ręcznego edytora, bez zmian danych i funkcji. [ADR-077](docs/adr/ADR-077-nowoczesny-edytor-oferty.md).

0.55: wspólny edytor Nowych ofert i zapisanych Szkiców: SKU/EAN, cena, zdjęcia i opis. Aktualizacja tego samego ID z kontrolą wersji i kopią, bez zmian Produktu lub ofert na kanałach. Wspólne przygotowanie kanałów i PrestaShop pozostają kolejnym etapem. [ADR-078](docs/adr/ADR-078-wspolny-edytor-zapisanych-szkicow.md).

0.56: wdrożenie edycji INACTIVE/ACTIVE, pojedynczo i masowo, tytuł/SKU/EAN z podglądem i osobnym potwierdzeniem. EAN wymaga jednoznacznego istniejącego produktu tej samej kategorii; zestawy/TecDoc/dopasowania wymagają edycji EAN w Allegro. Wspólny rejestr prób z dawnym zapisem szkiców, GET-only po nieznanym wyniku. Brak migracji i zmian lokalnych Produktów/Szkiców. [ADR-079](docs/adr/ADR-079-edycja-zdalnych-ofert.md).

0.57 — właściciel wymaga automatycznych Produktów z paczki, zdjęcia/SKU/EAN/ceny, wyboru lub ręcznej nazwy Producenta i eksportu/importu danych użytkownika. Ten zakres zastępuje wcześniejszy brak tworzenia Produktów przez przygotowanie Allegro. Zapis przed POST, osobny wynik lokalny, powiązanie po potwierdzeniu Allegro. ZIP v1 przenosi dane i do5 zdjęć galerii lokalnej; import atomowy, braki uzupełniane po SKU bez nadpisywania własnych pól. Schemat12 bez zmian. [ADR-080](docs/adr/ADR-080-produkty-z-paczek-i-przenosny-katalog.md).

0.57.1 — na polecenie właściciela: natywna maksymalizacja okna przygotowania ofert Allegro, przywrócenie oraz dwuklik w pasek tytułu Windows. Zachowany modalny QDialog, rozciąganie tabeli i wybór pozycji. Bez zmian danych i API. [Poprawka](docs/POPRAWKA_0_57_1.md).

0.58 — zaakceptowany kolejny krok: oferta z jednego lokalnego Produktu, ten sam edytor, kopie zdjęć, SKU/EAN/cena i producent/waluta źródła; lokalny FK i wersja, metadane w istniejącym JSON, bez migracji. Netto/inne waluty wymagają świadomej ceny brutto. Dodatkowo praca w programie podczas wysyłki paczki: niemodalne okno, ukrycie bez zamknięcia i stały przycisk powrotu/postęp. Dotychczasowa ochrona QRunnable zachowana, wspólny timer sprzątania. [ADR-081](docs/adr/ADR-081-oferta-z-lokalnego-produktu.md).


0.59 — cenniki: domyślna opcja pełnego brutto, VAT 23% zgodnie z decyzją
właściciela. Źródłowe netto przeliczane przed zaokrągleniem HALF_UP do
jednostki; obok netto z zaokrąglonego brutto (dwa miejsca). Widoczny wybór
reguły w imporcie, zapamiętywany w profilu. Istniejące ceny bez przepisania.
Bez migracji. [ADR-082](docs/adr/ADR-082-pelne-brutto-cennikow.md).

0.59.1 — szczegóły powodów i poprawek ofert pod przyciskiem na dole okna,
bez dodatkowych kolumn. Powód zatrzymania serii i pełne komunikaty API.
[Poprawka](docs/POPRAWKA_0_59_1.md).

0.59.2 — kopiowanie pełnego SKU, EAN i wartości komórki pod PPM w cenniku.
[Poprawka](docs/POPRAWKA_0_59_2.md).

0.59.3 — niższe panele przygotowania Allegro i więcej miejsca na tabelę.
[Poprawka](docs/POPRAWKA_0_59_3.md).

## 0.60 — pierwszy odczyt PrestaShop 1.6.1.24

Wdrożono połączenie Webservice, wybór sklepu i języka, pobieranie oraz
wyszukiwanie kategorii i zapamiętanie kategorii docelowej. Klucz szyfrowany
DPAPI bieżącego użytkownika Windows, bez migracji katalogu lub seedów.
Konfiguracja w PrestaShop i ze skrótu Ustawienia → Integracje → PrestaShop.
Test połączenia tylko GET, bez używania adresów panelu administratora.
[ADR-083](docs/adr/ADR-083-polaczenie-prestashop-16.md),
[instrukcja](docs/PRZYROST_0_60.md).

Następny przyrost: przygotowanie oferty dla wybranej kategorii sklepu,
mapowanie producenta, waluty, podatków i układu opisu; podgląd różnic kanałów.
Następnie osobny kontrolowany zapis nieaktywnego produktu PrestaShop,
zdjęcia, identyfikacja po SKU i trwałe sprawdzanie nieznanego wyniku.
Wspólna wysyłka Allegro/PrestaShop, synchronizacja cen i zamówienia pozostają
w roadmapie. Odczyt kategorii nie oznacza wdrożenia publikacji PrestaShop.

0.60.1 — osobno potwierdzone utworzenie szkicu i niepotwierdzone ustawienia.
Status Utworzono — sprawdź ustawienia, dokładne nazwy pól, osobny licznik,
bez zatrzymywania kolejnych pozycji i bez ponownego POST. Konserwatywna
normalizacja odpowiedzi. [ADR-084](docs/adr/ADR-084-utworzony-szkic-i-potwierdzenie-ustawien.md),
[poprawka](docs/POPRAWKA_0_60_1.md).

0.61 — filtry wyników paczki, Popraw wybrane z powodami i wyborem pól,
ponowna walidacja i potwierdzana wysyłka poprawionych wierszy. Zachowane
wyniki/ID i plany utworzonych oraz niepewnych ofert. SKU/EAN niezależne
od numeru katalogowego. [ADR-085](docs/adr/ADR-085-filtrowanie-i-poprawianie-odrzuconych.md),
[instrukcja](docs/PRZYROST_0_61.md).

0.61.1 — konfiguracja PrestaShop bezpośrednio w Integracjach; główny widok
w stylu Allegro, rzeczywiste liczniki kategorii i szczegóły. Bez zmiany API
lub danych. [Poprawka](docs/POPRAWKA_0_61_1.md).

0.61.2 — mniejszy górny komunikat w edycji parametrów szkicu, pełna treść
przewijana i kopiowalna. Bez zmian danych/API. [Opis](docs/POPRAWKA_0_61_2.md).

0.62 — przelicznik kursowy Allegro CZ/SK/HU w przygotowaniu paczki.
Rzeczywista reguła konta EXCHANGE_RATE, zlecenie po potwierdzonym utworzeniu,
osobna trwała rezerwacja i wyłącznie GET po niepewnym wyniku. Bez publikacji,
zmian Produktu i migracji. [ADR-086](docs/adr/ADR-086-przelicznik-cen-rynkow-allegro.md).

0.62.1 — układ PrestaShop dosunięty do góry jak Allegro, zwarty nagłówek,
pasek narzędzi i więcej miejsca na tabelę. Bez zmian danych/API.
[Opis](docs/POPRAWKA_0_62_1.md).

0.63 — aktualny odczyt aktywnych ofert po SKU i zielone kropki w Produktach,
bez zmiany lokalnej dostępności/powiązań. Poprawiony nagłówek zaznaczania.
Jawna nowa próba po kontroli konta, ostrzeżeniu o duplikacie i potwierdzeniu
operatora, archiwum i ponownej walidacji. Bez automatycznego resetu unknown.
[ADR-087](docs/adr/ADR-087-statusy-allegro-w-katalogu.md),
[ADR-088](docs/adr/ADR-088-jawna-nowa-proba-szkicu.md).

0.63.1 — na polecenie właściciela 2026-11-18: masowa kontrola blokad SKU,
jeden podgląd i jawna zgoda na odblokowanie sprawdzonych pozycji. Wynik per
SKU, ponowna kontrola, archiwizacja, anulowanie; bez nowego POST w tym kroku.
[ADR-089](docs/adr/ADR-089-masowe-odblokowanie-nowych-prob.md).

0.64 — kolejny krok po odłożeniu PrestaShop: porównanie wybranego cennika
z cenami ofert Allegro po SKU, reguła pełnego brutto/VAT23, filtry i CSV.
Tylko odczyt i raport; następny krok to osobno zatwierdzana aktualizacja cen.
Polecenie 2026-11-18: w kolumnie Dostępność zielona Dostępny, szara Sprawdź,
czerwona Wycofano (ręcznie lub tylko ENDED). Bez zmiany ręcznych danych
i automatycznego kończenia ofert. [ADR-090](docs/adr/ADR-090-porownanie-cennika-z-allegro.md).


Przyrost 0.64.1 (2026-11-18, polecenie właściciela): kolorystyczna ocena cen w porównaniu Allegro, z tekstem i legendą. Bez zmiany obliczeń i ofert. Zobacz docs/POPRAWKA_0_64_1.md.


0.64.2 (2026-11-18, polecenie właściciela): osobne kolumny netto i brutto w porównaniu cen Allegro. Zobacz docs/POPRAWKA_0_64_2.md.


0.65 — kolejny krok roadmapy na polecenie właściciela 2026-11-18: zatwierdzana aktualizacja cen zaznaczonych ofert Allegro, podgląd przed/po, ponowne odczyty, trwały dziennik i sprawdzanie wyników bez ponawiania niepewnego zapisu. PrestaShop/Subiekt nadal odłożone. [ADR-091](docs/adr/ADR-091-aktualizacja-cen-allegro.md), [instrukcja](docs/PRZYROST_0_65.md).


0.65.1 (2026-11-18, polecenie właściciela): Zaznacz wszystkie w porównaniu cen obejmuje cały wynik filtra, licznik zaznaczenia i pominięcie pozycji bez różnicy podczas przygotowania. Limit zapisu 500 zachowany. Zobacz docs/POPRAWKA_0_65_1.md.


0.66 — polecenie właściciela 2026-11-18: własne pola i profile cennika jako dane użytkownika, bez wbudowanego typu Wydechy. Nazwa produktu osobna. Pola pozostają w dokumencie cennika, bez zmiany modelu Produktu/Allegro. [ADR-092](docs/adr/ADR-092-wlasne-pola-cennika.md), [instrukcja](docs/PRZYROST_0_66.md).


0.66.1 (2026-11-18): na polecenie właściciela pomijamy docs/screenshots w domyślnym ZIP, zachowując obraz referencyjny i wszystkie grafiki używane przez aplikację. Zrzuty pozostają w źródłach, pełny ZIP przez --include-screenshots. Bez zmian programu/danych. Zobacz docs/POPRAWKA_0_66_1.md.


0.67 — kolejny etap na polecenie właściciela 2026-11-18: GET zamówień Allegro, filtry po oddzielnych kodach zakupu/realizacji, szczegóły i liczniki. Opcjonalna zgoda orders:read; dane klientów wyłącznie w pamięci. Bez SQLite i zmian zamówień. PrestaShop/Subiekt odłożone. [ADR-093](docs/adr/ADR-093-odczyt-zamowien-allegro.md), [instrukcja](docs/PRZYROST_0_67.md).


0.67.1 — poprawka na polecenie właściciela 2026-11-18: prawidłowy scope allegro:api:orders:read w OAuth, GUI i instrukcjach, zgodny z OpenAPI. Wymagane ponowne zatwierdzenie zgody. Bez zmian danych użytkownika. Zobacz docs/POPRAWKA_0_67_1.md.


0.67.2 — polecenie właściciela 2026-11-18: zamówienia wewnątrz Allegro, podmenu Oferty/Zamówienia u góry, bez osobnej pozycji w lewym menu. Zastępuje trasę z ADR-093; logika, uprawnienia i ochrona danych bez zmian. Zobacz docs/POPRAWKA_0_67_2.md.


0.68 — polecenie właściciela 2026-11-18: zamówienia w stylu Ofert, polskie etykiety, karty, filtry, kolorowe płatności/realizacja, miniatury widocznych ofert w RAM. Bez zmiany statusów i zapisu danych klientów. [ADR-094](docs/adr/ADR-094-widok-zamowien-i-miniatury.md), [instrukcja](docs/PRZYROST_0_68.md).

0.68 — widok Zamówień według referencji: cztery kafelki, Tabela/Karty, dostawa i płatności, zaznaczanie wyników filtra oraz jawny eksport CSV do nowego pliku. Bez zapisu kontaktów do bazy i bez operacji nadawania przesyłek. Szczegóły: [PRZYROST_0_68](docs/PRZYROST_0_68.md).

0.73 — polecenie właściciela z 20.11.2026: jedna zakładka od ZIP po wysyłkę,
układ trzech paneli i kontynuacja po błędzie pojedynczego SKU. Osobny przypadek
użycia serii, wynik per SKU, częściowy zapis lokalny z jedną kopią i savepointami.
Niepewny POST / problem wspólnego dostępu i trwałości nadal wstrzymuje dalsze zapisy;
blokada ponowienia tego SKU bez zmian. [ADR-097](docs/adr/ADR-097-kontynuacja-serii-po-bledzie-oferty.md).


0.86 (01.12.2026, polecenie właściciela): niezależne ustawienia wszystkich obsługiwanych pól Allegro/PrestaShop, wspólna potwierdzana wysyłka; PrestaShop zawsze nieaktywne. Rozszerza wcześniejsze odłożenie zapisu sklepu. Bez aktualizacji istniejących produktów, migracji katalogu i automatycznej aktywacji. [ADR-109](docs/adr/ADR-109-wspolna-wysylka-allegro-presta.md), [instrukcja](docs/PRZYROST_0_86.md).


0.87 (01.12.2026): na polecenie właściciela karty Producentów, wspólny KafelekKPI i inspector z istniejących danych, COUNT powiązań i przejście do Produktów po ID. Bez zmiany modelu/migracji, sztucznych danych i deklarowania zgodności GPSR. [ADR-110](docs/adr/ADR-110-producenci-karty-i-inspector.md).


0.87.1 — na polecenie właściciela zwarty inspector Producenta według drugiej referencji, z ikonami i dolnymi akcjami. Kopia pełnego ID, brak fikcyjnych danych i zachowane nieaktywne nieobsługiwane akcje. KPI i model bez zmian. [Opis](docs/POPRAWKA_0_87_1.md).


0.88 — na polecenie właściciela 01.12.2026 opcjonalne kraj, e-mail, telefon i własne logo producenta oraz data rzeczywistego zapisu. Schemat 13 z jedną sprawdzoną kopią; mały raster w tej samej bazie i transakcji, bez nowego agregatu i bez mieszania z GPSR. Stare dane bez zgadywania. [ADR-111](docs/adr/ADR-111-dane-i-logo-producenta.md), [instrukcja](docs/PRZYROST_0_88.md).


0.89 (01.12.2026): lokalne załączniki GPSR istniejącego producenta, wewnętrzny podgląd PDF/obrazów, odwracalna archiwizacja, licznik i eksport ZIP z sumami. Osobna ograniczona biblioteka gpsr/dokumenty.sqlite3, bez migracji katalogu 13 i bez automatycznej certyfikacji. Kopia samego katalogu nie zawiera dokumentów. [ADR-112](docs/adr/ADR-112-lokalne-dokumenty-gpsr.md), [instrukcja](docs/PRZYROST_0_89.md).


0.90 (02.12.2026): kontynuacja Producentów — import eksportu ZIP dokumentów GPSR z podglądem i potwierdzeniem. Oryginały, daty i aktywność zachowane; nowe ID, duplikaty bez nadpisywania. Cała paczka atomowo, z walidacją i limitami. Schematy13/1 bez zmian, bez certyfikacji i kanałów. [ADR-113](docs/adr/ADR-113-import-archiwum-gpsr.md), [instrukcja](docs/PRZYROST_0_90.md).


0.91 (02.12.2026): dodatkowo na polecenie właściciela flaga przy nazwie kraju w inspectorze (lokalne SVG dla kodów ISO); kontynuacja Producentów — lokalne wyszukiwanie i filtr rodzaju dokumentów GPSR, licznik wyników i zapis jednego zweryfikowanego oryginału. Brak akcji na ukrytym zaznaczeniu, bez nadpisywania i zmian schematów13/1. Pełny eksport ZIP zachowany. [ADR-114](docs/adr/ADR-114-wyszukiwanie-i-zapis-dokumentu.md), [instrukcja](docs/PRZYROST_0_91.md).


0.91.1 (02.12.2026): zgłoszenia właściciela — rozdzielone błędy listy Allegro, jedno pełne ponowienie statusów po zmianie/lukach i timer po pierwszym błędzie. Odczytany szkic z niepotwierdzonym produktem/treścią liczony osobno od nieznanego zapisu, dokładniejsze powody. Porównania i blokada POST zachowane, bez migracji. [ADR-115](docs/adr/ADR-115-odczyt-listy-i-istnienie-szkicu.md), [opis](docs/POPRAWKA_0_91_1.md).


0.91.2 (02.12.2026): kontynuacja zgłoszeń właściciela — raport konkretnych różnic pól produktu, wartości wysłanej/odczytanej i miejsca w opisie. Podglądy ograniczone/tekstowe, porównanie pełnych wartości i rejestr bez zmian, bez dodatkowych żądań lub ponownegoPOST. [ADR-116](docs/adr/ADR-116-dokladne-roznice-weryfikacji.md), [opis](docs/POPRAWKA_0_91_2.md).


0.92 (02.12.2026): kontynuacja pracy właściciela — Szczegóły wysyłki z kolumną ID, wyszukiwaniem i kopiowaniem zaznaczonych oraz nawigacją do dokładnego indeksu w paczce. Niezmienny podgląd, bez API przy szukaniu/kopiowaniu; zachowana kontrola blokad. Schematy13/1 bez zmian. [ADR-117](docs/adr/ADR-117-praca-ze-szczegolami-wysylki.md), [instrukcja](docs/PRZYROST_0_92.md).


0.93 (03.12.2026): kontynuacja pracy właściciela — osobne Sprawdź zaznaczone w raporcie, port wyłącznie odczytu, zakres sprawdzony przed API, postęp względem wyboru i aktualizacje tylko wykonanych pozycji. Anulowanie/sesja/wspólny błąd zatrzymują pozostałe; znane ID i rejestr pozostają chronione. Bez PrestaShop, lokalnych zapisów i nowegoPOST. [ADR-118](docs/adr/ADR-118-odczyt-zaznaczonych-wynikow.md), [instrukcja](docs/PRZYROST_0_93.md).


0.94 (03.12.2026): poprawka zgłoszenia właściciela — Nowy produkt w Allegro korzysta z zaznaczonego zakresu także bez aktywnego wiersza, bez zmiany niezaznaczonych pozycji. Kontynuacja raportu: eksport wybranego podzbioru do nowego CSV przez osobny port i zadanie w tle. Bez migracji i dodatkowych żądań Allegro. [ADR-119](docs/adr/ADR-119-eksport-zaznaczonych-wynikow.md), [instrukcja](docs/PRZYROST_0_94.md).

0.94 — rozszerzenie na polecenie właściciela: prowadzenie GPSR/dostawy/warunków przez stan sekcji i pierwszy brak; automatyczny wybór zmienionych parametrów, SKU jednym kliknięciem i potwierdzenie zastosowania widoczne w paczce. Walidacja pozostaje w przypadkach użycia, bez zgadywania wartości. [ADR-120](docs/adr/ADR-120-prowadzenie-ustawien-szkicow.md).

0.94.1 (03.12.2026): na polecenie właściciela zielone nazwy/oznaczenia uzupełnionych sekcji i komunikaty gotowości GPSR/dostawy/warunków. Powrót do zwykłego koloru po brakach, dostosowany kontrast w obu motywach. Walidacja i dane bez zmian. [Opis](docs/POPRAWKA_0_94_1.md).

0.95 (03.12.2026): na polecenie właściciela zielone „Wysłane” dla potwierdzonych wyników Utworzono szkic/Szkic kompletny w oznaczeniu paczki. Niepewne wyniki, uwagi i blokady ponowienia bez zmian. [Opis](docs/PRZYROST_0_95.md).

0.95 (03.12.2026): na polecenie właściciela procentowy rabat całej paczki, zaznaczonych lub jednego produktu z podglądem, bez kumulacji i z przywracaniem ceny bazowej przez 0%. Niezależne ceny Allegro/PrestaShop, blokady wyników zachowane, bez migracji i automatycznej wysyłki. [ADR-121](docs/adr/ADR-121-rabaty-robocze-paczki.md), [instrukcja](docs/PRZYROST_0_95.md).

0.96 (03.12.2026): kontynuacja pracy nad paczkami — eksport zamrożonego podglądu rabatów z metadanymi kanału, cenami i pominięciami. Osobny port i zadanie lokalne, bez zatwierdzania rabatów, zapisów do kanałów lub migracji. [ADR-122](docs/adr/ADR-122-raport-podgladu-rabatow.md), [instrukcja](docs/PRZYROST_0_96.md).

0.97 (03.12.2026): kontynuacja pracy nad paczkami — lokalny podgląd zakresu i istniejących planów Allegro/PrestaShop, cen, ilości i zgodnych rabatów. Wyszukiwanie i uwagi na kopii bez API i zmian zakresu. Potwierdzenie i rejestry wysyłki zachowane. [ADR-123](docs/adr/ADR-123-podglad-planow-wysylki.md), [instrukcja](docs/PRZYROST_0_97.md).

0.98 (03.12.2026): właściciel wybrał Wiadomości, zwroty i reklamacje. Lokalne filtry statusu, sortowanie, terminy zgłoszonych reklamacji i KPI wczytanych spraw; wybór i spóźnione odczyty spójne z filtrem. Bez nowych uprawnień, zapisów do kanału lub migracji. [ADR-124](docs/adr/ADR-124-filtry-i-terminy-spraw.md), [instrukcja](docs/PRZYROST_0_98.md).

0.99 (03.12.2026): na polecenie właściciela sprawy w stylu Wiadomości, ciągła historia oraz trwałe lokalne powiązania rozmów z zamówieniami. Zgoda na trwałość: „Tak, zapamiętaj powiązanie”. Mały sidecar schemat1; katalog13 i GPSR1 bez zmian. [ADR-125](docs/adr/ADR-125-kontekst-zamowien-rozmowy.md), [instrukcja](docs/PRZYROST_0_99.md).

0.99.1 (04.12.2026): na polecenie właściciela karta powiązanego zamówienia bezpośrednio w panelu klienta Wiadomości, automatyczny odczyt wybranej pozycji i odświeżanie. Szczegóły tylko w RAM; schematy13/1/1 bez zmian. [ADR-126](docs/adr/ADR-126-zamowienie-w-panelu-klienta.md), [opis](docs/POPRAWKA_0_99_1.md).

0.99.2 (04.12.2026): zgłoszenie właściciela — Sprawdź wyniki zawężone do niepewnych wyników w bieżącym zakresie, przez istniejący port odczytu bez koordynowania PrestaShop. Raport domyślnie Do sprawdzenia; szersze widoki jawnie. Bez migracji i zmiany blokad. [ADR-127](docs/adr/ADR-127-zakres-sprawdzania-wynikow.md), [opis](docs/POPRAWKA_0_99_2.md).

0.99.2 — rozszerzenie w tym samym zadaniu: menu PPM dla jednego lub dowolnej liczby zaznaczonych produktów, zachowane checkboxy i uchwycony zakres. Odczyt wyników, kontrola blokad i szczegóły tylko wybranego zestawu. [ADR-127](docs/adr/ADR-127-zakres-sprawdzania-wynikow.md).

0.100 (04.12.2026): właściciel zlecił przebudowę GPSR/dostawy/warunków według pierwszego screena oraz usunięcie zieleni. Stepper i panel pól, karty, licznik 5000 i wstawki, sesyjny punkt roboczy dla wybranego zakresu; istniejąca walidacja i szablony zachowane. Schematy13/1/1 bez zmian. [ADR-128](docs/adr/ADR-128-kreator-gpsr-premium.md), [opis](docs/PRZYROST_0_100.md).

0.100.1 (04.12.2026): na polecenie właściciela natywna maksymalizacja/przywracanie i uchwyt zmiany rozmiaru okna GPSR. Dane, krok, walidacja i schematy bez zmian. [Opis](docs/POPRAWKA_0_100_1.md).

0.100.1 — doprecyzowanie właściciela: układ ze screena, stylistyka z wklejonego tekstu. Zachować stepper/panel/workflow i brak zieleni; lokalne Inter/Lucide oraz lifting typografii, palety, odstępów i kontrolek.

0.100.2 (04.12.2026): na polecenie właściciela lifting wyboru kategorii nowego produktu Allegro według pierwszego screena. Karty z Lucide/Inter, zakres, informacja i stopka; dotychczasowe wyszukiwanie oraz przypisywanie kategorii bez zmian. [Opis](docs/POPRAWKA_0_100_2.md).

0.100.3 (04.12.2026): właściciel wycofał powiększanie wyboru kategorii Allegro; stały dopasowany rozmiar i cały formularz bez przewijania. Dotyczy tylko tego dialogu, bez zmian danych i pozostałych okien. [Opis](docs/POPRAWKA_0_100_3.md).

0.100.4 (04.12.2026): na polecenie właściciela nowy wygląd danych szkicu: karta produktu, wymagane karty, prezentacyjne grupy dodatkowych parametrów i stała stopka. Parametry oraz źródła i zapis bez zmian, tylko rzeczywiste pola kategorii. [Opis](docs/POPRAWKA_0_100_4.md).

0.100.5 (04.12.2026): na polecenie właściciela tylko kontekst powiązanego zamówienia: domyślnie zwinięty, nad wiadomościami, rozwijane dane i produkty. Istniejące odczyty/powiązania i inne panele bez zmian, bez fikcyjnej historii/Smart/miniatur i nowych API. [Opis](docs/POPRAWKA_0_100_5.md).

0.101 (05.12.2026): na polecenie właściciela rozmowa otwiera osobną kartę klienta z pełnym odczytem zamówienia, produktami i szkicami. Skrzynka bez dawnych paneli środka; odczyt zamówień klienta także bez zapisanego powiązania. Wysyłka odłożona na życzenie właściciela. Bez migracji, szkice tylko w sesji. [ADR-129](docs/adr/ADR-129-karty-klientow.md), [instrukcja](docs/PRZYROST_0_101.md).

0.102 (05.12.2026): właściciel zlecił środkowy podgląd zamówienia z przejściem do karty oraz automatyczne powiązania; doprecyzował pełną kartę według nowego screena. Zweryfikowana strona zamówień zapisywana atomowo w dotychczasowym sidecarze, bez migracji i zapisów Allegro. Pełna karta: cztery wspólne KPI, trzy kolumny oraz podgląd wiadomości i osobny czat ze szkicem. [ADR-130](docs/adr/ADR-130-podglad-i-auto-powiazania.md), [instrukcja](docs/PRZYROST_0_102.md).

0.102.1 (05.12.2026): właściciel potwierdził „Wdróż wygląd w programie” dla wklejonego briefu szczegółów zamówienia. Lifting istniejących danych i trzech kolumn: proporcje25/50/25, Inter, kompaktowy wariant wspólnych KPI, karty i stopka, hover/focus. Menu i przycisk wiadomości delegują do istniejących akcji. Bez zmian procesów, odczytów, powiązań i schematów. [Opis](docs/POPRAWKA_0_102_1.md).

0.102.2 (07.12.2026): właściciel zlecił rozciągnięcie środkowego podglądu do końca panelu, by ograniczyć przewijanie. Tryb pełnej wysokości wyłącznie w podglądzie skrzynki; pozostałe karty zachowują dotychczasowe zwijanie i animację. Bez zmian danych, API i schematów. [Opis](docs/POPRAWKA_0_102_2.md).

0.103 (07.12.2026): właściciel zlecił reorganizację prezentacji zamówienia bez zmian funkcji i reguł. Produkty dominują (20/55/25), profil i podsumowania bez formularzy, KPI80px, dopasowanie długich nazw, odczytowa suma pozycji, historia/status bez wymyślonych dat oraz trzy ostatnie wiadomości. Niedostępne akcje referencji pozostają jawnie nieaktywne; dotychczasowe operacje w menu Więcej akcji. Schematy/API/zapis bez zmian. [ADR-131](docs/adr/ADR-131-hierarchia-karty-zamowienia.md), [instrukcja](docs/PRZYROST_0_103.md).

0.103.1 (07.12.2026): właściciel zgłosił dalsze przewijanie i polecił dopasować cały ekran. Usunięte przewijane kolumny; zwięzłe podsumowania i mini czat, strony produktów bez odczytów, pełne wartości dostępne w podglądzie, obsługa klawiatury. Test pełnego OknoVexLab z menu/belkami przy1366×768/1536×864/1920×1080, a nie samego dialogu. Dane i reguły bez zmian. [Opis](docs/POPRAWKA_0_103_1.md).


0.103.2 (2026-12-07): na polecenie „zrób paczkę” zbiorcze wydanie lokalnych poprawek. Większa Dostawa i minimalne marginesy Kupującego, lokalne znaki operatorów/kurierów; produkty z rzeczywistymi zdjęciami ofert i zwartymi kolumnami ceny/ilości/wartości. Wysokość panelu zależna od treści, przewijanie tylko po zapełnieniu; brak stron. Historia 104 px. Bez zmian schematów i operacji zapisu Allegro. docs/POPRAWKA_0_103_2.md. Kolejne edycje nadal bez automatycznych paczek.

2026-12-08 — lokalna korekta wykorzystania przestrzeni po uwagach właściciela do 0.103.2: ograniczenie pustych kart, marginesy i czytelniejsze produkty, adaptacyjne przeniesienie wiadomości pod produkty na dużym ekranie; na małym pozostają trzy kolumny. Bez nowej paczki do dalszego polecenia. Szczegóły: docs/ROBOCZE_ZMIANY_UI_ZAMOWIEN.md.

0.103.3 (2026-12-08): właściciel polecił udostępnić paczkę z adaptacyjnym układem, poprawionymi marginesami i wykorzystaniem przestrzeni. docs/POPRAWKA_0_103_3.md. Pozostałe zasady dystrybucji i danych bez zmian.

2026-12-08 — polecenie „Naprawiamy” po pogłębionym audycie: lokalne poprawki sześciu potwierdzonych problemów. Jeden właściciel pominięć relacji w przypadku użycia, ochrona odłączenia podczas odczytu, bezpieczne sprzątanie plików, dopasowanie Dostawy do rodzica, ponawianie błędów zdjęć i brak ponownego dekodowania, wspólny kontrakt kwot odczytu. Bez migracji i nowej paczki. Pominięcia dotyczą bieżącego uruchomienia programu; trwałe wyłączenia po restarcie i większa refaktoryzacja nie są częścią tej iteracji. docs/NAPRAWY_PO_AUDYCIE_2026_12_08.md.

Uzupełnienie napraw 2026-12-08: w logu końca procesu potwierdzono wcześniejszy wyjątek filtra Premium na usuniętym obiekcie Qt; dodano ochronę ważności/closingDown i dwa testy. Po poprawce dotknięte widoki i sam proces zamykają się bez tego wyjątku. Pełny przebieg 2047 testów dotyczy stanu przed dodatkową osłoną; końcowe kontrole i testy osłony opisuje raport napraw.

0.103.4 (2026-12-08): właściciel polecił udostępnić paczkę napraw po audycie. Wszystkie B1–B6 oraz osłona zamykania Qt; bez migracji i nowych zależności. Pominięcia relacji dotyczą bieżącego uruchomienia programu. docs/POPRAWKA_0_103_4.md. Publikacja wyłącznie ZIP+SHA256 na dotychczasowej gałęzi.

2026-12-10 — właściciel zlecił spójny styl wszystkich okien Ustawień Allegro i Masowej edycji według GPSR/parametrów, responsywne dopasowanie bez przewijania formularza i flagi krajów. Wspólny komponent prezentacyjny; zachować logikę, zakresy i nieaktywne opcje. Zmiany pozostają robocze bez nowej paczki. docs/ROBOCZE_USTAWIENIA_OFERT.md.

0.103.5 (2026-12-10): polecenie „zrób paczkę” zatwierdza jedno zbiorcze wydanie spójnych i responsywnych formularzy Allegro z flagami krajów. Nie przywraca automatycznych wydań po kolejnych edycjach. docs/POPRAWKA_0_103_5.md.

2026-12-10 — właściciel polecił otwierać Parametry w pełnym oknie i responsywnie, następnie rozszerzył to na GPSR/dostawę. Okna domyślnie zmaksymalizowane, adaptacyjne kolumny i kompaktowy wariant dla niższych ekranów, bez zmiany danych ani walidacji. docs/ROBOCZE_PELNE_OKNA_KONFIGURACJI.md. Bez nowej paczki do odrębnego polecenia.

2026-12-10 — właściciel zatwierdził konfigurator paczki krok po kroku, w stylistyce GPSR/parametrów i responsywnie. Osobna zakładka obok zachowanego trybu zaawansowanego, wspólny aktywny dialog i zakresy. Punkt roboczy jawnie w RAM, bez nowej trwałości; potwierdzenia, blokady i walidacja publikacji pozostają w dotychczasowym procesie. ADR-132 i docs/KONFIGURATOR_PACZKI.md. Zmiany lokalne, bez nowej paczki do polecenia właściciela.

0.103.6 (2026-12-10): „poproszę o paczkę” zatwierdza jedno zbiorcze wydanie konfiguratora paczki oraz pełnych responsywnych okien Parametrów i GPSR/dostawy. Zachować sesyjny charakter punktu roboczego i istniejące potwierdzenia wysyłki. Bez automatycznych wydań po dalszych edycjach. docs/POPRAWKA_0_103_6.md.

2026-12-10 — właściciel odrzucił jasny konfigurator w ciemnej aplikacji i polecił dopasować go do całości oraz przywrócić wygląd Trybu zaawansowanego. Źródłem motywu jest jawne ustawienie aplikacji, nie lokalna paleta widgetu. Zachować dawną paletę/panele/stopkę widoku zaawansowanego; bez przebudowy jego funkcji. docs/ROBOCZA_POPRAWKA_MOTYWU_KONFIGURATORA.md. Bez nowej paczki do polecenia właściciela.

0.103.7 (2026-12-10): „poproszę paczkę” zatwierdza jedno wydanie przywróconego wyglądu Trybu zaawansowanego, poprawnego źródła motywu oraz proporcji kart konfiguratora. Nie zmienia zasad kolejnych wydań. docs/POPRAWKA_0_103_7.md.

0.103.8 (2026-12-10): polecenie „paczka” zatwierdza jedno wydanie listy produktów konfiguratora zgodnej z trybem zaawansowanym i okna potwierdzenia szkiców we wspólnej stylistyce. Bez automatycznych wydań po dalszych edycjach. docs/POPRAWKA_0_103_8.md.

2026-12-10 — wymaganie właściciela zapisane na później: integracja PrestaShop ma umożliwić dodanie listy motocykli do X13 i uzupełnienie istniejącej listy o nowe pozycje. Szczegóły w ROADMAP.md, sekcja „PrestaShop / X13: lista motocykli”. Nie wdrażać ani nie wydawać paczki na podstawie samego zapisu wymagania.

2026-12-10 — właściciel wymaga prostych statusów produktów paczki: Wysłane, Błąd, Do poprawy. Wspólna prezentacja konfiguratora i trybu zaawansowanego: także Gotowe, Nie wysłano, W trakcie i Wstrzymano. Niepewny wynik zachowuje Sprawdź wynik oraz blokadę ponowienia; szczegóły pozostają w podpowiedzi. Bez nowej paczki do polecenia.

0.103.9 (2026-12-10): „zrób paczkę” zatwierdza jedno wydanie uproszczonych statusów. Bez automatycznych wydań po dalszych edycjach. docs/POPRAWKA_0_103_9.md.

2026-12-11 — właściciel wymaga statusu Opublikowane dla aktywnych ofert Allegro zamiast Sprawdź wynik. Odczyt ACTIVE wymaga zgodności zapisanego ID i SKU w bieżącym kontekście konta; nie potwierdza zgodności treści dawnego szkicu ani nie zezwala na ponowny POST. Niepewne wyniki pozostają Sprawdź wynik. Bez nowej paczki do osobnego polecenia.

0.103.10 (2026-12-11): „poproszę paczkę” zatwierdza jedno wydanie rozpoznawania opublikowanych ofert ACTIVE. Bez automatycznych wydań po dalszych edycjach. docs/POPRAWKA_0_103_10.md.

2026-12-11 — właściciel zlecił aktualizację istniejących ofert nową paczką, doprecyzowując Allegro. Osobna akcja konfiguratora/trybu zaawansowanego, dopasowanie i podgląd tytułu/opisu/zdjęć/ceny/ilości, zachowane ID i stan publikacji. ADR-133 i docs/AKTUALIZACJA_OFERT_Z_PACZKI.md. Wspólny rejestr niepewnego zapisu; brak nowego POST ofert, migracji i zależności. Parametry i pozostałe pola poza pierwszym zakresem. Zmiany lokalne; nie budować nowej paczki bez polecenia.

0.103.11 (2026-12-11): „porosze paczke” zatwierdza jedno wydanie aktualizacji istniejących ofert Allegro z paczki. Zachować wybór pól, jawny podgląd/zgodę i blokadę niepewnego zapisu. Bez automatycznych wydań po dalszych edycjach. docs/POPRAWKA_0_103_11.md.

2026-12-11 — uwagi właściciela po 0.103.11: poprawić klikalność wyboru, nie blokować dopasowanych pozycji przez brak dopasowania innych; wizualny podgląd rzeczywistych zdjęć i opisu Obecna/Po aktualizacji; EAN i sygnatury (SKU/external.id) osobno lub razem przez istniejący edytor i walidację produktu katalogowego. Paczka opisowa bez zdjęć zachowuje obecną galerię. Zachować potwierdzenie zakresu/pominięć i blokady niepewnego zapisu. Korekty lokalne bez nowej paczki do polecenia. docs/AKTUALIZACJA_OFERT_Z_PACZKI.md.

0.103.12 (2026-12-11): „paczka” zatwierdza jedno wydanie korekt aktualizacji: klikalny wybór, zakres częściowy, wizualny podgląd Obecna/Po aktualizacji, osobna edycja EAN i sygnatur oraz zachowanie galerii paczki opisowej. Bez automatycznych wydań po dalszych edycjach. docs/POPRAWKA_0_103_12.md.

2026-12-11 — właściciel wymaga wielu nowych produktów/ofert różnych kategorii w jednej paczce i automatycznego doboru kategorii przez Allegro. Osobna akcja GET per tytuł, jednoznaczne przypisania bez nadpisywania wcześniejszych wyborów, grupowanie parametrów według kategorii i trybu. ADR-134 i docs/KATEGORIE_PACZKI_ALLEGRO.md. Bez automatycznej publikacji ani nowej paczki do polecenia.

0.103.13 (2026-12-11): „poproszę paczkę” zatwierdza jedno wydanie doboru kategorii Allegro per produkt i grupowania parametrów mieszanej paczki. Bez automatycznych wydań po dalszych edycjach. docs/POPRAWKA_0_103_13.md.

0.103.14: polecenie „paczka” oraz rozszerzenie doboru na całość przygotowania nowych ofert zatwierdza jedno wydanie. Automat wybiera kategorię osobno dla każdego produktu również po wcześniejszym wspólnym przypisaniu; konfigurator i tryb zaawansowany korzystają z tej samej ścieżki. Jawnie wybrany produkt katalogowy pozostaje zachowany. Unikalny poprawny EAN dopasowuje istniejący katalog także przy ręcznej kategorii. Bez automatycznych wydań po kolejnych edycjach. docs/POPRAWKA_0_103_14.md.

Na polecenie „Wszystkie 3” wdrożono roboczo kontrolę danych/braków przed wysyłką, wyniki pozycji na żywo i bezpieczne ponawianie poprawionych pozycji Allegro. Zachować istniejące potwierdzenia, rejestr oraz blokady udanych/niepewnych wyników. Historia wskazań do ponowienia sesyjna. docs/USPRAWNIENIA_WYSYLKI_ROBOCZE.md. Bez nowej paczki do osobnego polecenia.

Na polecenie „Działamy” po rekomendacji dwóch usprawnień: trwałe wznawianie konfiguracji Allegro po normalnym zamknięciu i kontrola odczytu/dekodowania zdjęć przed wysyłką. ADR-135 i docs/WZNOWIENIE_PACZKI.md. Zastępuje wcześniejszy zakres punktu wyłącznie RAM w produkcyjnym konfiguratorze. Osobny JSON roboczy bez tokenów; rejestr tworzenia pozostaje źródłem blokad. Wznowienie nie odtwarza gotowości ani planów API, wymaga ponownej walidacji/odczytu. Bez migracji, nowych zależności i nowej paczki do polecenia właściciela.

Kolejne polecenie „rób dalej”: lokalne usprawnienie odczytów kategorii/parametrów Allegro (ograniczony cache RAM odseparowany per konto/środowisko/sesja/tytuł, obowiązkowa świeża walidacja przed zapisem) oraz przejście z jednoznacznego błędu do formularza/pola. Zachować listę przy wielu błędach lub edycji zbiorczej i blokady udanych/niepewnych wyników. docs/USPRAWNIENIA_WYSYLKI_ROBOCZE.md. Bez nowej paczki do osobnego polecenia.

Kolejne „dalej”: mała rzeczywista partia Allegro (1–10 gotowych pozycji, domyślnie do3), jawny podgląd i dotychczasowe końcowe potwierdzenie; osobne wysłanie pozostałych z pierwotnego zakresu dopiero po potwierdzonych wynikach pilota. Wspólna kwalifikacja i rejestr, bez drugiego kanału, automatycznej publikacji ani ponawiania udanych/niepewnych prób. Zakres pilota sesyjny. docs/MALA_PARTIA_ALLEGRO.md. Bez nowej paczki do polecenia.

Kolejne „dalej”: czytelna tabela grup kategorii/trybu katalogowego i opt-in „Uzupełnij tylko puste pola” w zbiorczych parametrach. Zachować własne wartości, źródła SKU/EAN i standardowe zachowanie zwykłej edycji. Zastosowanie atomowe w RAM po kontroli niezmienionego kontekstu. docs/PARAMETRY_MIESZANEJ_PACZKI.md. Bez migracji, zależności i nowej paczki do polecenia.

Na polecenie „działamy” po wskazaniu ostatniego brakującego usprawnienia: ograniczona równoległość odczytów przygotowania paczki Allegro (do3 zadań i3 oczekujących wyników), stabilne indeksy, wspólne zatrzymanie i kontekst transportu GET-only. Bez równoległych POST/PATCH i automatycznych ponowień. Adaptery bez deklaracji bezpiecznej współbieżności pozostają sekwencyjne. ADR-136 i docs/ROWNOLEGLE_ODCZYTY.md. Bez migracji, zależności i nowej paczki do osobnego polecenia.

Właściciel zlecił propozycję aktualizacji po wykryciu istniejącej własnej oferty Allegro. Pytanie domyślnie odmawia; zgoda otwiera istniejący edytor z podglądem i odrębnym potwierdzeniem zapisu, tylko dla wykrytych pozycji. Wieloznaczne cele wymagają wyboru; raportowe pierwsze ID nie jest zgodą na PATCH. Zachować rejestr niepewnego zapisu, ID i publikację oraz galerię przy braku zdjęć. docs/AKTUALIZACJA_OFERT_Z_PACZKI.md. Bez nowej paczki do osobnego polecenia.

0.103.15: polecenie „przygotuj paczkę” zatwierdza jedno zbiorcze wydanie usprawnień po 0.103.14 oraz propozycji aktualizacji wykrytych ofert. docs/POPRAWKA_0_103_15.md. Nie przywraca automatycznych wydań po dalszych edycjach.

Po zgłoszeniu limitu przy doborze kategorii: zachować częściowo odczytane propozycje i ręczne ustawienia wstrzymanych pozycji; kontynuować pozostałe po jawnym kliknięciu. Odczyty przygotowania respektują Retry-After HTTP429 w obrębie sesji/hosta (fallback60s), bez automatycznych ponowień i zapisów. docs/LIMIT_DOBORU_KATEGORII.md. Poprawka robocza po 0.103.15, bez nowej paczki do osobnego polecenia.

0.103.16: polecenie „poporszę paczkę” zatwierdza jedno wydanie poprawki limitu doboru kategorii, obejmujące całość 0.103.15. docs/POPRAWKA_0_103_16.md. Bez automatycznych wydań po kolejnych edycjach.

Po zgłoszeniu „sesja staje się szybko nieaktualna”: automatyczne odnowienie zapamiętanego połączenia Allegro nie może chwilowo odłączać konta i blokować konfiguratora. Odnowienie w tle z kontrolą konta/środowiska/aplikacji; osobny sygnał, token przejmowany po zakończeniu bieżącej pracy. Zachować blokadę rzeczywistej zmiany konta/rozłączenia, generacje i rejestr zapisów. docs/ODNOWIENIE_SESJI_KONFIGURATORA.md. Bez nowej paczki do osobnego polecenia.

0.103.17: polecenie „paczka” zatwierdza jedno wydanie odnowienia sesji bez blokowania konfiguratora. Zawiera całość 0.103.16; docs/POPRAWKA_0_103_17.md. Bez automatycznych wydań po dalszych edycjach.

Po zgłoszeniu pustych list GPSR z odrzuceniem autoryzacji: nie zamieniać HTTP401 w sześć pustych rejestrów. Zatrzymać odczyt, skorzystać z istniejącego odnowienia połączenia i raz ponowić GET list po przekazaniu nowej sesji. Zachować tekst/wybory formularza, blokadę zmiany konta oraz brak ponawiania zapisów. docs/GPSR_ODNOWIENIE_AUTORYZACJI.md. Poprawka robocza po 0.103.17, bez nowej paczki do polecenia.

0.103.18: polecenie „paczka” zatwierdza jedno wydanie poprawki autoryzacji list GPSR/dostawy/warunków. Zawiera całość 0.103.17; docs/POPRAWKA_0_103_18.md. Bez automatycznych wydań po dalszych edycjach.

Właściciel zlecił ustawienia domyślne ilości, VAT i przeliczników w Ustawieniach. Trwały port + atomowy JSON osobno per konto/środowisko, bez tokenów; nowe paczki dziedziczą początkowe wartości. Waluta paczki, ręczne zmiany i przywrócenie roboczego punktu mają pierwszeństwo. Zachować walidację kategorii VAT i reguł kursowych, potwierdzenia oraz rejestr zapisów. ADR-137 i docs/DOMYSLNE_OFERT.md. Bez migracji, zależności i nowej paczki do osobnego polecenia.

0.103.19: polecenie „paczka” zatwierdza jedno wydanie domyślnych ustawień nowych ofert, obejmujące całość 0.103.18. docs/POPRAWKA_0_103_19.md. Bez automatycznych wydań po dalszych edycjach.

Na „robimy” po propozycji intuicyjnej obsługi błędów: czytelne statusy, pełny powód i bezpośrednia poprawka, klikalne grupy podsumowania oraz „Sprawdź poprawione i wyślij pozostałe”. Zachować źródłowe stany, rejestr, zakres pierwotnych kandydatów i końcową zgodę; bez POST zapisanych/niepewnych wyników. Otwórz szkic jest odczytowym podglądem ID. Wynik PrestaShop pozostaje osobny. docs/INTUICYJNA_OBSLUGA_WYNIKOW.md. Bez nowej paczki do polecenia.

Nowsze polecenie właściciela po HTTP429: usunąć automatyczne dobieranie kategorii. Usunięta zbiorcza akcja/okno/usługa sugestii, przygotowanie nie odpytuje kategorii po tytułach. Zachować ręczne kategorie, jawny zakres, EAN-katalog i ochronę rejestru. Wcześniejsze przypisania zachować do ręcznej weryfikacji. ADR-138 i docs/RECZNE_KATEGORIE.md zastępują automatyczną część ADR-134/limitowanych propozycji. Bez nowej paczki do osobnego polecenia.

Nowsza prośba o automatyczną aktualizację wykrytych ofert: bez wstępnego pytania o przejście, od razu automatyczne dopasowanie i podgląd tytułu/opisu/zdjęć; końcowa zgoda przed PATCH z listą SKU/ID/pól. Braki opisu/zdjęć zachowują dane, cena/ilość opt-in. Niejednoznaczny cel wymaga wyboru. Zachować rejestry i blokady. docs/AKTUALIZACJA_OFERT_Z_PACZKI.md. Bez paczki do osobnego polecenia.

Po wyjaśnieniu dopisywania zdjęć katalogowych Allegro: istniejący produkt w nowym szkicu oraz zmiana produktu/EAN przekazują product.images=[] i własną główną galerię. Zachować kolejność paczki i własny opis. Definicja nowego produktu nadal wymaga zdjęć. Bez automatycznej zmiany opublikowanych ofert i bez paczki do osobnego polecenia. docs/AKTUALIZACJA_OFERT_Z_PACZKI.md.

0.103.20: polecenie „robimy paczke” zatwierdza jedno zbiorcze wydanie wszystkich zmian po 0.103.19: wyniki/pomoc wysyłki, ręczne kategorie, stan duplikatów, automatyczny podgląd aktualizacji, galeria bez zdjęć katalogowych. docs/POPRAWKA_0_103_20.md. Bez automatycznych wydań po dalszych edycjach.

Po wydaniu 0.103.20 właściciel zlecił osobny przycisk Zaktualizuj oferty: automatyczne dopasowanie i podgląd ACTIVE, tytuł/opis/zdjęcia/cena/ilość domyślnie zaznaczone, końcowa zgoda przed PATCH; braki zachowują dane, EAN/SKU osobno. Zachować ścisły zakres, wybór niejednoznacznych celów, świeży odczyt i rejestr. docs/AKTUALIZACJA_OFERT_Z_PACZKI.md. Bez nowej paczki do polecenia.

0.103.21: polecenie „poproszę paczkę” zatwierdza jedno wydanie przycisku Zaktualizuj oferty z dopasowaniem ACTIVE i pełnym podglądem pięciu pól, obejmujące całość 0.103.20. docs/POPRAWKA_0_103_21.md. Bez automatycznych wydań po dalszych edycjach.

Po zgłoszeniu niejasnej aktualizacji w 0.103.21: zachować podgląd po PATCH, wykonać do3 odczytów wyniku bez ponowienia zapisu, traktować PRZETWARZANIE/Retry-After jako oczekiwanie. Rozróżniać potwierdzony sukces, brak zmian, oczekiwanie, niepotwierdzone dane i błąd; liczniki i powód nad podglądem. Dolne podsumowanie domyślnie zwarte, szczegóły rozwijane. Rejestry i kontrola zgodności pozostają. docs/AKTUALIZACJA_OFERT_Z_PACZKI.md. Bez paczki do osobnego polecenia.

0.103.22: polecenie „paczka” zatwierdza jedno wydanie potwierdzania aktualizacji i zwartego dolnego panelu, obejmujące całość 0.103.21. docs/POPRAWKA_0_103_22.md. Bez automatycznych wydań po kolejnych edycjach.

Po „nie potwierdzono zmian” oraz „nie zaktualizowało”: weryfikacja nowych prób per pole z opcjonalnymi odciskami w JSON (ADR-139), brak automatycznego potwierdzenia starych blokad; obsłużyć HTTP422 operacji jako odmowę z powodem errors, nie ukrywać jej jako NIEZNANY. Zachować ścisłą kontrolę galerii, ID/publikacji/GPSR i rejestr. Nie twierdzić, że zapis nastąpił na realnym koncie. Bez paczki do osobnego polecenia.

0.103.23: polecenie „porpsze paczkę” zatwierdza jedno wydanie kontroli pól i obsługi odmów operacji Allegro, obejmujące całość 0.103.22. docs/POPRAWKA_0_103_23.md. Bez automatycznych wydań po dalszych edycjach.

Po kolejnym zgłoszeniu blokady starszego rejestru: nowa akcja Przygotuj nową aktualizację, ADR-140. Wyłącznie po potwierdzonym zakończeniu/odmowie operacji, świeżym odczycie, zgodzie i ponownej kontroli archiwizować oryginalny rejestr i przygotować nowy plan. Brak ID operacji/niepewny wynik/trwająca operacja pozostają zablokowane. Nie wysyłać PATCH przez odblokowanie; standardowe potwierdzenie osobno. Bez paczki do osobnego polecenia.

0.103.24: polecenie „paczka” zatwierdza jedno wydanie przygotowania nowej aktualizacji po zakończonej starej operacji, obejmujące całość 0.103.23. docs/POPRAWKA_0_103_24.md. Bez automatycznych wydań po dalszych edycjach.
