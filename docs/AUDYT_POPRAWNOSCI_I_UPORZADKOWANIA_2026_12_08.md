# Pogłębiony audyt poprawności i uporządkowania kodu VexLab

**Aktualizacja po audycie:** na polecenie „Naprawiamy” wykonano lokalne poprawki B1–B6. Ich zakres, granice i weryfikację opisuje [raport napraw](NAPRAWY_PO_AUDYCIE_2026_12_08.md). Poniższe ustalenia pozostają historycznym opisem wydanej wersji 0.103.3 sprzed napraw.

Data: 2026-12-08. Wersja badanego produktu: 0.103.3.dev0.

Audyt rozszerza `AUDYT_CZYSTEGO_KODU_2026_12_08.md`. Wcześniejszy raport ocenia głównie strukturę. Ten raport dodaje odtworzenie problemów, ocenę skutków, granice pewności i plan napraw bez zmiany funkcjonalności.

## 1. Wniosek

Kontrole techniczne i istniejące testy nie ujawniają awarii podstawowych scenariuszy, ale dodatkowe próby wykazały **sześć problemów poprawności lub wydajności**. Jeden dotyczy respektowania ręcznej decyzji użytkownika, jeden spójnej obsługi awarii zapisu, jeden dopasowania geometrii, dwa obsługi miniatur i jeden kontraktu kwot. Dwa z nich rozwijają zastrzeżenia wcześniejszego audytu, zamiast stanowić sześć całkowicie nowych odkryć.

Najpierw należy naprawić konkretne zachowania. Następnie uporządkować odpowiedzialności kart, zadań i układu. Masowe przenoszenie metod albo wyłącznie formatowanie nie rozwiąże tych przyczyn.

Nie wykazano utraty rekordów katalogu, pomieszania kont w trwałym kluczu powiązań ani podwójnego zapisu do Allegro. Brak takiego dowodu w przeprowadzonych testach nie jest gwarancją dla wszystkich warunków produkcyjnych.

### Poziomy dowodów

- **Potwierdzony:** zachowanie odtworzono na rzeczywistych komponentach programu, z syntetycznym wejściem i kontrolowanymi błędami.
- **Ryzyko:** wynika z konstrukcji kodu, lecz nie odtworzono awarii u użytkownika ani nie potwierdzono wykorzystania.
- **Usprawnienie:** ułatwia utrzymanie i testowanie, ale samo nie oznacza usterki.

P1 = pierwszy etap napraw; P2 = następny etap. Priorytety nie oznaczają stwierdzonego incydentu bezpieczeństwa.

## 2. Zakres i metody

### Co sprawdzono

1. Automatycznie wszystkie 257 modułów Python produktu: styl, formatowanie, typowanie, kontrakty importów, statyczne reguły bezpieczeństwa i dodatkowo złożoność C901.
2. Pełny istniejący zestaw testów uruchomiony ponownie, z modułami GUI w osobnych procesach Qt.
3. Pełne zależności runtime i developerskie z `uv.lock`, oddzielnie.
4. Ręcznie wybrane ścieżki: powiązania zamówień i automatyczne dopasowanie, karty klienta i skrzynka, pobieranie miniatur i zmiana sesji, geometria, zapis JSON, transakcje SQLite, import, eksport CSV, retencja kopii, rabaty, zmiana cen i publikacja ofert.
5. Dziewięć prób diagnostycznych: 29 kroków zmiany rozmiaru okna, błąd sieci i odświeżenie, respektowanie odłączenia, dwa warianty błędu sprzątania plików, dwa formaty kwot oraz ponowne dekodowanie obrazu.

### Ograniczenia

Nie wykonano ręcznego przeglądu każdej linii 59 737 linii źródeł. Testy integracji używają transportów i API testowych, bez rzeczywistych zapisów do Allegro lub PrestaShop. Środowisko to Linux i Qt offscreen. Nie testowano rzeczywistego Windows/DPAPI, wielu procesów na jednym katalogu danych, odcięcia zasilania ani awarii rzeczywistego dysku. Błędy I/O są wstrzykiwane; nie jest to obserwacja awarii na komputerze właściciela.

## 3. Potwierdzone problemy

| ID | Priorytet | Zachowanie | Pewność |
|---|---|---|---|
| B1 | P1 | Skrzynka odtwarza ręcznie odłączone powiązanie mimo pominięcia w otwartej karcie | Próba GUI i SQLite |
| B2 | P2 | Błąd sprzątania zasłania błąd zapisu lub zwraca błąd po udanym zapisie | Dwa testy wstrzyknięcia awarii |
| B3 | P2 | Karta Dostawa wychodzi poza kolumnę przy części rozmiarów okna | Macierz 29 kroków |
| B4 | P2 | Odświeżenie zamówienia nie ponawia zdjęcia po przejściowej awarii | Próba GUI z licznikiem odczytów |
| B5 | P2 | Format ceny przyjęty przez mapper nie jest obsługiwany przez obliczenie wartości pozycji | Dwa kontrolowane wejścia |
| B6 | P2 | Ponowne pokazanie gotowej miniatury ponownie dekoduje obraz | Pomiar liczby `loadFromData()` |

### B1. Ręczne odłączenie jest odwracane przez podgląd skrzynki

**Miejsca:** `src/vexlab/gui/karty_klientow_wiadomosci.py:173`, `:281`; `src/vexlab/gui/podglad_zamowien_skrzynki.py:181`; `src/vexlab/przypadki_uzycia/powiazania_rozmow.py:121`, `:144`.

**Przebieg:**

1. Otworzyć kartę klienta z automatycznie zapisanym zamówieniem.
2. Odłączyć zamówienie i odświeżyć lokalną listę powiązań karty. Baza nie ma relacji, a `card.pomin` zawiera jej identyfikator.
3. Wrócić do skrzynki i ponownie uruchomić podgląd tego samego klienta.
4. Podgląd wywołuje `dopasuj_automatycznie()` bez pominięć. Relacja wraca do SQLite, mimo że pierwotna karta nadal pamięta pominięcie.

**Przyczyna:** dwa miejsca inicjują automatyczne dopasowanie, ale tylko jedno przekazuje lokalny zestaw wyłączeń. Sam przypadek użycia zapisuje wszystkie zweryfikowane relacje poza jawnym `pomin`. Odłączenie usuwa relację, lecz nie tworzy trwałej decyzji „nie dopasowuj”.

**Skutek:** polecenie użytkownika jest krótkotrwałe i może zostać cofnięte samym oglądaniem skrzynki. To nie jest powiązanie z obcym klientem; kontrola tożsamości pozostaje aktywna.

**Naprawa:** jeden właściciel decyzji o automatycznym dopasowaniu i wyłączeniach. Minimum: wspólne pominięcia dla skrzynki i wszystkich otwartych kart. Jeżeli odłączenie ma przetrwać restart, trzeba osobno ustalić trwały zakres tej decyzji i zaplanować zmianę magazynu; audyt nie wprowadza migracji.

**Testy docelowe:** odłącz→skrzynka→karta nie odtwarza relacji; jawne ponowne powiązanie usuwa pominięcie; izolacja według konta, środowiska i klienta; zachowanie po zamknięciu karty i po restarcie zgodne z ustalonym wymaganiem.

**Odtworzenie:** `proby_gui.py::test_podglad_skrzynki_ignoruje_wykluczenie_otwartej_karty` oraz `proby_io.py::test_odlaczenie_jest_odwracane_przez_nastepne_auto_dopasowanie`.

### B2. Sprzątanie pliku zmienia wynik operacji zapisu

**Miejsce potwierdzenia:** `src/vexlab/adaptery/szablony_ofert_json.py:58` i `:74`. Podobny wzorzec występuje w `rejestr_tworzenia_allegro.py:79`, `sekrety_prestashop.py:35` i wymaga przeglądu, nie automatycznego uznania za osobny odtworzony błąd.

**Wariant A:** wstrzyknięta awaria `os.replace()` zostaje poprawnie przetłumaczona na `BladTechniczny`, lecz następująca odmowa `unlink()` w `finally` zastępuje ją surowym `PermissionError`. Stary szablon pozostaje nienaruszony.

**Wariant B:** `os.replace()` kończy się powodzeniem, po czym błąd sprzątania powoduje wyjątek zwrócony do wywołującego. Nowa treść jest już zapisana, mimo że wywołujący otrzymał błąd.

`missing_ok=True` usuwa wyłącznie problem nieistniejącego pliku. Nie wycisza odmowy dostępu ani innych awarii I/O. Próby symulują te warunki; nie zmieniają uprawnień katalogów użytkownika.

**Skutek:** utrata właściwej kategorii błędu i rozbieżność między wynikiem operacji a faktyczną treścią pliku. Nie wykazano tu utraty starej treści w wariancie A ani uszkodzenia JSON w wariancie B.

**Naprawa:** po udanej zamianie oznaczyć plik tymczasowy jako zużyty. Sprzątanie po niepowodzeniu nie może zasłaniać pierwotnej przyczyny. Obsłużyć osobno główny błąd i ewentualny pozostawiony plik tymczasowy, z bezpieczną diagnostyką. Wspólny helper powinien odróżniać „utwórz wyłącznie nowy” od „zastąp atomowo”; nie wolno zamienić rezerwacji `xb` na bezwarunkowe nadpisanie.

**Testy docelowe:** odmowa zamiany; odmowa sprzątania; sukces zamiany i późniejsza awaria; zachowanie starej treści; zachowanie właściwej klasy błędu. Brak surowego wyjątku wychodzącego z portu adaptera w tych scenariuszach.

**Odtworzenie:** dwa testy o nazwach zaczynających się od `test_awaria_sprzatania` i `test_blad_sprzatania` w `proby_io.py`.

### B3. Geometria nie jest poprawna dla całego zakresu rozmiarów

**Miejsca:** `src/vexlab/gui/dopasowane_podsumowania.py:205`, `src/vexlab/gui/pelna_karta_klienta.py:321`, `src/vexlab/gui/uklad_przestrzeni_zamowienia.py:50`.

**Wejście:** długa syntetyczna nazwa dostawy, punkt odbioru i wielowierszowy adres. Jedno rzeczywiste `OknoVexLab`, 29 kolejnych zmian rozmiaru, bez ponownego tworzenia okna pomiędzy krokami.

**Wynik:** cztery wystąpienia wyjścia karty Dostawa poza jej rodzica, przy dwóch rozmiarach: 1920×780 oraz 1920×768, również przy przejściu w odwrotną stronę. Przykład: `y=120`, wysokość karty 203, wysokość rodzica 312 — dolna krawędź wychodzi o 11 pikseli. Pełna lista znajduje się w `audyty/2026_12_08/wyniki_geometrii.json`.

**Przyczyna konstrukcyjna:** sztywne wysokości i ręczne odejmowanie wymiarów są rozdzielone między kartę, rozmowę i mechanizm zmiany kolumn. Obliczenia zależą od aktualnych rozmiarów rodzeństwa oraz kolejności zdarzeń Qt. Próba potwierdza naruszenie granic, ale nie dowodzi wszystkich możliwych błędów DPI.

**Skutek:** część danych może zostać ucięta lub kolidować z sąsiednią sekcją, mimo że główne testy popularnych rozdzielczości przechodzą.

**Naprawa:** jeden właściciel budżetu wysokości; jawne minimum i naturalny rozmiar kart. Reakcja na zmianę przestrzeni rodzica również bez zmiany trybu kolumn. Gdy pełna treść fizycznie się nie mieści, stosować przewidziany podgląd lub przewijanie, zamiast wypychać kartę poza rodzica.

**Testy docelowe:** nie tylko 1366×768 i 1920×1080; także niski szeroki ekran, długie wartości, kolejne kroki zmniejszania i powiększania oraz sąsiedztwo progów 430/1050 przestrzeni roboczej. Każda widoczna karta musi mieścić się w rodzicu i nie przecinać następnej.

### B4. Przejściowa awaria zdjęcia staje się wynikiem trwałym dla karty

**Miejsca:** `src/vexlab/gui/zdjecia_karty_klienta.py:82`, `:98`, `:107`; metoda `ustaw()` przy `:33`.

**Przebieg:** pierwsza próba miniatury zwraca kontrolowany błąd sieci. Kod zamienia błąd na `b''` i zapisuje go w cache. Po kliknięciu rzeczywistego „Odśwież” zamówienie jest ponownie wczytane, ale identyfikator nadal jest w cache. Druga próba pobrania obrazu nie następuje. Licznik źródła pozostaje równy 1, choć następny odczyt mógłby już zwrócić poprawny obraz.

**Skutek:** użytkownik nadal widzi ikonę zastępczą po usunięciu przyczyny awarii. W tej ścieżce nie odróżnia się „oferta nie ma zdjęcia” od „nie udało się odczytać zdjęcia”.

**Naprawa:** jawny wynik pobrania: obraz / potwierdzony brak / błąd przejściowy. Przejściowy błąd powinien mieć czas ponowienia albo być unieważniany przez ręczne odświeżenie. Nie dodawać nieograniczonej pętli ponowień, zwłaszcza dla HTTP 429.

**Testy docelowe:** timeout→odświeżenie→sukces; trwały brak zdjęcia bez ciągłego pobierania; limit prób; zmiana konta i usunięcie karty podczas zadania; zachowanie ochrony przed spóźnionym zdjęciem.

### B5. Mapper ceny i prezentacja wartości pozycji mają różne kontrakty

**Miejsca:** `src/vexlab/kanaly/zamowienia_allegro.py:35`, `src/vexlab/przypadki_uzycia/zamowienia_allegro.py:17`, `src/vexlab/gui/produkty_karty_zamowienia.py:12`.

Mapper przyjmuje skończoną kwotę przez `Decimal`, natomiast GUI ponownie parsuje gotowy tekst ograniczonym wyrażeniem regularnym. Kontrolowane wartości `1e2` i `0.1234567` przechodzą mapper, lecz wartość pozycji wynosi w GUI `—`.

**Granica wniosku:** potwierdzono niespójność wewnętrznych walidatorów. Nie wykazano, że Allegro obecnie zwraca te formaty, ani błędnego obciążenia klienta. Obliczenie w tym miejscu jest prezentacyjne.

**Naprawa:** ustalić jeden kontrakt kwoty w modelu odczytu. Niepoprawny format ma być odrzucony na wejściu albo znormalizowany do akceptowanej reprezentacji; GUI nie powinno odgadywać liczby z własnego sformatowanego tekstu. Zachować Decimal, walutę i właściwe reguły precyzji. Nie wprowadzać float ani zmieniać polityki zaokrągleń bez odrębnego wymagania.

**Testy docelowe:** każda cena dopuszczona do DTO daje poprawną wartość pozycji albo jawny, spójny wynik braku danych; zakresy, zera, precyzja i waluta są sprawdzane na tej samej granicy.

### B6. Ponowne dekodowanie już ustawionej miniatury

**Miejsce:** `src/vexlab/gui/zdjecia_karty_klienta.py:49`.

Potwierdzenie wcześniejszego audytu: `loadFromData()` jest przed sprawdzeniem, czy wszystkie etykiety już pokazują tę ofertę. Pięć kolejnych wywołań dla ustawionego obrazu dało pięć dodatkowych dekodowań.

**Skutek i granica:** zbędna praca w wątku GUI. Nie zmierzono liczby klatek na sekundę ani czasu na rzeczywistej dużej paczce. Nie są to dodatkowe żądania HTTP.

**Naprawa:** najpierw ustalić, czy jakakolwiek etykieta wymaga zmiany. Dopiero potem dekodować; gotowy obraz można przechować w pamięci GUI. Klucz powinien uwzględniać rozmiar i skalowanie, a po ewentualnym współdzieleniu pamięci także kontekst konta i środowiska. QPixmap nadal tworzyć i obsługiwać we właściwym wątku GUI.

**Test docelowy:** niezmieniona oferta i rozmiar nie wywołują ponownego dekodowania; zmiana oferty, sesji lub rozmiaru aktualizuje obraz.

## 4. Ryzyka wymagające dalszego sprawdzenia

### R1. Wieloprocesowy zapis profili JSON

`adaptery/profile_cennikow_json.py:150`: sprawdzenie istnienia docelowego pliku i późniejsze `os.replace()` nie stanowią jednej operacji warunkowej. Atomowość zastąpienia nie jest ochroną przed równoczesną zmianą. Nie odtworzono w audycie utraty profilu w dwóch rzeczywistych instancjach programu; GUI zwykle nadaje nowe UUID, co ogranicza prawdopodobieństwo kolizji.

Dalszy krok: ustalić, czy wiele instancji na wspólnych danych jest wspierane. Jeśli tak, test dwóch zapisujących procesów i jawny konflikt; jeśli nie, pojedyncza instancja lub blokada katalogu. Nie przedstawiać tego jako potwierdzonej awarii normalnego importu.

### R2. Publiczne źródła obrazów i dwa rozwiązywania DNS

`adaptery/zdjecia_shopify.py:34`, `:53`: kod sprawdza publiczność DNS, następnie biblioteka transportu samodzielnie zestawia połączenie. Nie ma tu jawnego przypięcia połączenia do sprawdzonego IP; dodatkowo obowiązuje konfiguracja proxy. To luka w dowodzie odporności na zmianę odpowiedzi DNS, nie dowód wykonanego ataku.

Dalszy krok: osobny model zagrożeń dla źródeł zdjęć, test kontrolowanego resolvera i proxy; w razie potrzeby powiązać walidację z rzeczywistym połączeniem, zachowując TLS/SNI. W tym audycie nie wykonywano żądań do adresów wewnętrznych ani prób wykorzystania.

### R3. Skala i zamykanie zadań GUI

`gui/okno.py:2144`, `gui/zadania.py:19`: zachowano ochronę QRunnable do rzeczywistego zakończenia puli. Callbacki otrzymują `object`, a kontrola aktualności jest powtarzana w wielu ekranach. Testy ochronne istnieją, lecz nie wykonano wielogodzinnego testu z tysiącami zadań i równoczesnym zamykaniem kart na Windows.

Dalszy krok: test obciążeniowy z wymuszaniem kolejności callbacków i kontrolą zwalniania obiektów. Nie usuwać timerów i referencji chroniących natywny cykl życia tylko po to, aby skrócić kod.

## 5. Co działa poprawnie w badanych ścieżkach

- **SQLite katalogu:** `BEGIN IMMEDIATE`, kontrola oczekiwanej wersji produktu, warunkowy UPDATE i transakcyjne powiązania. Testy obejmują awarię kopii i brak zapisu produktów po jej błędzie.
- **Powiązania:** klucz obejmuje konto, środowisko, wątek i skrót loginu. Identyfikator kupującego jest weryfikowany; paczka powiązań jest atomowa. Problem B1 nie oznacza pominięcia tych zabezpieczeń.
- **Publikacja Allegro:** rezerwacja komendy przed zewnętrznym zapisem, odczyt po nieznanym wyniku i brak ponownego PUT po restarcie. Testy kontrolują odcisk danych, status oferty, konto i warunkowe usunięcie rejestru. Nie wolno usuwać rejestrów „dla czystości”, obchodząc te gwarancje.
- **Aktualizacja cen:** rezerwacja, kontrola danych przed zapisem, rozpoznawanie nieznanego wyniku i potwierdzanie ceny odczytem. Są testy atomowej rezerwacji i błędu po przyjęciu operacji.
- **Retencja kopii:** odróżnia kopie od obcych plików, chroni najnowszą kopię również po cofnięciu zegara i nie usuwa starych przy błędzie nowej. Testowane są dowiązania, WAL i zmiana pliku podczas sprawdzania.
- **CSV:** zapis do nowego pliku bez nadpisywania i ochrona przed formułami arkusza. Testowane usuwanie niepełnego eksportu i błąd sprzątania w tej ścieżce; nie wszystkie adaptery mają problem B2.
- **Obrazy:** limity rozmiaru bajtów i pikseli, lista dopuszczonych formatów, brak HTML/SVG w tym dekoderze. Ochrona spóźnionego wyniku po zmianie zamówienia i sesji ma testy.
- **Rabaty:** Decimal, zakres procentu, kontrola ceny dodatniej po zaokrągleniu i zachowanie bazowej ceny dla kolejnego rabatu zamiast przypadkowej kumulacji. Nie wykazano w audycie błędu rachunkowego dla obsługiwanych wejść.

Te punkty dotyczą konkretnych przejrzanych ścieżek i testów, nie certyfikacji całego produktu.

## 6. Plan uporządkowania kodu

### 6.1. Najpierw testy zachowania, potem zmiany struktury

Każdy z B1–B6 powinien otrzymać docelowy test regresji przed poprawką. Próby audytowe obecnie **oczekują wadliwego zachowania**: ich zielony wynik jest dowodem odtworzenia. Nie kopiować ich bez zmiany oczekiwań do bramki wydania.

Kolejność zalecana: B1 → B2 → B3 → B4/B6 → B5. Dla B1 oddzielić pilne ujednolicenie zachowania w otwartej sesji od decyzji o trwałości wyłączeń po restarcie.

### 6.2. Jawny kontroler zamiast ukrytej kopii ekranu

`gui/pelna_karta_klienta.py:765` przebudowuje panel wiadomości, ukrywa istniejące layouty, przepina komponenty i wyszukuje przyciski po polskich napisach. To utrudnia lokalne zmiany i testowanie.

Proponowany podział:

- kontroler rozmowy: bieżący klient, zamówienie, szkic i aktualność sesji;
- widok szczegółów: renderowanie gotowych danych i emitowanie intencji użytkownika;
- publiczne komponenty Kupujący, Dostawa, Płatność, Produkty, Historia i Rozmowa;
- jedna usługa decyzji o automatycznym dopasowaniu, bez oddzielnej polityki w skrzynce i karcie.

Nie tworzyć nowego modelu zamówienia jako konkurencyjnego źródła prawdy. Przepływ danych ma nadal przechodzić przez istniejące przypadki użycia.

### 6.3. Jeden właściciel przestrzeni

Widok rodzica ustala podział miejsca. Karty zgłaszają minimum, naturalny rozmiar i możliwość przewijania. Wyeliminować liczenie wysokości rodzeństwa w kilku komponentach. Nazwać uzasadnione stałe i progi; korzystać z metryk tekstu i standardowych możliwości Qt. Nie zastępować całego systemu własnym silnikiem pikselowym.

Kryterium: zmiana marginesu w jednym miejscu nie wymaga korekty kilku odejmowanych stałych. Tryby 2/3 kolumn, długie dane i przesuwanie granic okna muszą pozostać deterministyczne.

### 6.4. Typowany wykonawca zadań i kontekst żądania

Wspólny alias `Uruchom` jest zdefiniowany w `gui/producenci.py:58`, a importuje go 37 innych modułów GUI. Przenieść kontrakt do neutralnego modułu obsługi zadań. Zachować powiązanie typu wyniku z callbackiem, a przejście przez `Signal(object)` zamknąć w adapterze Qt.

Kontekst zadania powinien jawnie obejmować sesję/konto i generację żądania. Stare wyniki nie mogą modyfikować nowego widoku. Wspólne rozwiązanie nie może usuwać miejscowych warunków bezpieczeństwa, dopóki testy nie wykażą równoważności.

### 6.5. Wspólna polityka miniatur

W `miniatury_zamowien.py` i `zdjecia_karty_klienta.py` powtarzają się wybór widocznych ofert, serie do czterech odczytów, limity, kontrola sesji i pamięć 128 pozycji. Wydzielić tę politykę, zachowując osobne adaptery widoków. Wynik powinien rozróżniać brak obrazu i błąd przejściowy. Pamięć współdzielona musi mieć granice konta i środowiska oraz limit pamięci, nie tylko liczbę pozycji.

### 6.6. Mniejsze scenariusze w dużych modułach

Stan: `okno.py` 3242 linie, `gui/nowe_szkice_allegro.py` 2660, `pelna_karta_klienta.py` 850. W źródłach jest 60 funkcji/metod ponad 100 linii i 11 modułów ponad 800. Nie każdy duży konstruktor jest błędem, ale złożone scenariusze wymagają wydzielenia.

Dodatkowe C901 Ruff wskazuje **115 funkcji o złożoności ponad 10**. Najwyższe wyniki:

| Miejsce | C901 |
|---|---:|
| `gui/nowe_szkice_allegro.py:2093` — `uzupelnij` | 39 |
| `adaptery/allegro_http.py:175` — `wyslij` | 37 |
| `adaptery/katalog_sqlite.py:273` — `_sprawdz_schemat` | 35 |
| `gui/walidacja_paczki_ui.py:41` — `oznacz_oferte` | 34 |
| `przypadki_uzycia/nowe_szkice_allegro.py:828` — `sprawdz` | 29 |
| `przypadki_uzycia/szkice_presta.py:191` — `wykonaj` | 29 |

C901 nie jest aktualną bramką projektu; dodatkowe polecenie zwraca zgłoszenia oczekiwane w tym audycie. Nie dodawać globalnego limitu 10 z jednoczesnym wyciszeniem 115 miejsc. Zacząć od funkcji modyfikowanych, ustalić poziom bazowy i blokować pogarszanie.

Podział: oddzielić dobór zakresu, walidację, konstrukcję formularza, zebranie danych, potwierdzenie i wykonanie. Dla transportu oddzielić walidatory dozwolonych operacji od mechaniki HTTP, zachowując kompletność allowlist. Migracje porządkować bez zmiany istniejących sum i kolejności.

### 6.7. Bezpieczne operacje plikowe i manifest paczki

Wspólny helper może zapewnić zapis tymczasowy, flush/fsync, atomową zamianę i nieszkodliwe sprzątanie. Nie scalać na siłę operacji o innej semantyce: rezerwacja nowej operacji musi odrzucać duplikat, a aktualizacja dopuszczać kontrolowane zastąpienie.

Skrypt pakowania ma 762 linie i historyczną listę setek wymaganych plików. Przenieść wymagania do jawnego manifestu, zostawić algorytm mały, zachować kontrolę struktury, zasobów i SHA256. Usunięcie dawnych wymagań nie jest automatycznie elementem refaktoryzacji.

### 6.8. Spójna reprezentacja kwot i wyników

Nie używać tego samego `str` jednocześnie jako liczby i gotowej etykiety. Przy projektowaniu zmiany DTO określić kwotę, walutę, precyzję oraz wynik braku danych. Analogicznie wyniki zadań powinny rozróżniać sukces, brak, błąd i nieznany stan zewnętrznego zapisu. Nie upraszczać „Do sprawdzenia” do „Błąd”, jeśli operacja mogła zostać przyjęta przez kanał.

## 7. Zalecana macierz regresji po naprawach

| Obszar | Minimalne scenariusze |
|---|---|
| Powiązania | ręczne odłączenie, podgląd skrzynki, otwarta karta, ponowne otwarcie, inne konto, inne środowisko |
| Zadania | stary wynik po nowym, błąd po zamknięciu karty, zmiana sesji, anulowanie, wygaśnięcie |
| Obrazy | sukces, brak obrazu, timeout→ponowienie, 429, zły format, limit danych, ponowne użycie bez dekodowania |
| Układ | krótki/długi tekst, wiele produktów, niski szeroki ekran, oba motywy, zmiana rozmiaru w obie strony i progi kolumn |
| Pliki | awaria zapisu, flush, zamiany i sprzątania; treść starego i nowego pliku; właściwy wynik operacji |
| SQLite | konflikt wersji, rollback całej paczki, blokada bazy, brak kopii, odtworzenie wspieranych migracji |
| Kanały | timeout po możliwym przyjęciu zapisu, restart, wyłącznie odczyt przy nieznanym wyniku, brak podwójnej komendy |
| Kwoty | cała domena akceptowanych reprezentacji, waluty, zera i granice, Decimal, precyzja |

## 8. Zakres zmian podczas audytu

Dodano wyłącznie dokumentację i odtwarzalne próby w `docs/audyty/2026_12_08/`. Nie zmieniono `src/`, `tests/`, `scripts/`, zależności ani wersji. Nie poprawiono jeszcze opisanych usterek. Nie utworzono ani nie opublikowano nowej paczki.

## 9. Wyniki bieżącej weryfikacji

- Ponownie wykonany `scripts/check.py --osobne-procesy-gui`: **2023 testy przeszły**, 1 pominięty test natywnego DPAPI na Linux. Diagnostyka techniczna poprawna.
- Ruff i formatowanie: poprawne dla 532 plików kodu, testów i skryptów.
- Mypy strict: bez błędów w 257 modułach źródłowych.
- Import-linter: 7 kontraktów zachowanych, 0 naruszonych.
- Bandit: bez zgłoszonych problemów; ostrzeżenia interpretacji komentarzy `nosec` nie są dowodem braku wszystkich ryzyk.
- Ponowny audyt pełnych zależności runtime i developerskich: brak znanych podatności w obu grupach.
- **9 dodatkowych prób diagnostycznych przeszło**, potwierdzając obecne zachowania opisane powyżej. Nie oznacza to naprawienia sześciu problemów. Próba geometrii gromadzi naruszenia i nie traktuje samego ukończenia przebiegu jako prawidłowej geometrii.
- Dodatkowe C901: 115 funkcji powyżej progu 10; to pomiar porządkujący, a nie niepowodzenie istniejącej bramki wydania.
- Porównanie zawartości `src/`, `tests/` i `scripts/` z ZIP 0.103.3 potwierdziło brak zmian implementacji w trakcie audytu.

Próby, instrukcja ich uruchomienia i dowody są w `docs/audyty/2026_12_08/`. Wyniki podsumowuje `wyniki_kontroli.json`. Pełne logi bieżącej sesji: `/workspace/work/deep-audit-check.log`, `deep-audit-dependencies.log` i `deep-audit-reproducible.log`.

Dokument jest raportem i planem prac, nie potwierdzeniem wykonania refaktoryzacji. Wszystkie opisane poprawki wymagają oddzielnej implementacji z testami regresji.
