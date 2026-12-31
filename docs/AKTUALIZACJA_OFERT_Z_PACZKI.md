# Aktualizacja istniejących ofert Allegro z paczki

Wymaganie właściciela z 11.12.2026: paczka z nowymi danymi może aktualizować istniejącą ofertę Allegro, zamiast tworzyć kolejną.

## Korekty w 0.103.12

- Wybór pozycji przez pełny checkbox z nazwą SKU, przyciski zaznaczenia i filtr „Tylko dopasowane”.
- Brak dopasowania lub błąd części wierszy nie blokuje podglądu pozostałych. Zapis dotyczy tylko zaznaczonych ofert z gotowymi zmianami; podsumowanie i potwierdzenie podają także liczbę pominiętych.
- Podgląd ma zakładki Obecna oferta, Po aktualizacji i Lista zmian. Wykorzystuje rzeczywiste zdjęcia, galerię i sformatowane sekcje z GET/paczki; nie jest kopią całego serwisu Allegro. HTML podlega istniejącemu bezpiecznemu filtrowaniu, obrazy są pobierane asynchronicznie.
- Przycisk „Zmień EAN i sygnatury (SKU)…” otwiera istniejący edytor kodów dla zaznaczonych ID. Najpierw pobierz dane, potem wpisz nowe kody lub użyj przycisków kopiowania SKU/EAN/obu z paczki. Sygnatura Allegro oznacza external.id, czyli SKU oferty. Puste kody paczki nie kasują istniejących. Zmiana EAN wymaga dopasowania produktu katalogowego zgodnie z dotychczasowymi zabezpieczeniami.
- Paczka bez galerii zachowuje obecną galerię również przy zaznaczonych Zdjęciach. Można aktualizować sam opis.

Korekty udostępnione na polecenie właściciela w paczce 0.103.12.

## Użycie

1. Wczytaj ZIP i połącz konto Allegro. Ustaw walutę oraz ilość w ustawieniach paczki; indywidualne ceny i ilości są uwzględniane.
2. W konfiguratorze, w kroku Produkty Allegro, wybierz „Aktualizuj istniejące oferty z paczki…”. Ta sama akcja jest w menu Więcej działań trybu zaawansowanego. Obejmuje wybrany zakres, a w trybie zaawansowanym bez zaznaczenia — widoczne wiersze.
3. Wskaż pola: tytuł, opis, zdjęcia, cena, ilość. Żadne pole nie jest włączone domyślnie.
4. Dopasuj oferty na koncie. Automatyczny wybór wymaga jednego dokładnego SKU aktywnej oferty lub szkicu. Sam podobny tytuł nie wystarcza. Przy braku lub wielu dopasowaniach wybierz ofertę albo wpisz jej ID.
5. Pobierz podgląd; kliknięcie wiersza pokazuje wszystkie zmieniane wartości „teraz → po aktualizacji”. Wiersze z tym samym celem są pomijane do czasu poprawienia ID; pozostałe mogą mieć gotowy podgląd.
6. Zatwierdź aktualizację. Domyślna odpowiedź to Nie. Wynik jest raportowany dla każdej pozycji. Zatrzymanie lub zamknięcie podczas pracy nie rozpoczyna dalszych pozycji; bieżące żądanie może się zakończyć.

## Zakres danych i ograniczenia

- Cena pochodzi z bieżących danych paczki, ilość z ustawień przygotowania, ponieważ źródłowy model ZIP nie ma osobnego pola ilości. Aktualizacja ceny wymaga Kup teraz i tej samej waluty co oferta; nie przelicza walut automatycznie.
- Pusty opis lub galeria nie usuwa danych. Cena musi być dodatnia. Zero ilości jest świadomą zmianą po zaznaczeniu pola.
- Zdjęcia przesyłane dopiero po zatwierdzeniu. Zdjęcia używane w pozostawionym opisie pozostają w planowanej galerii i są widoczne w podglądzie. Nowy opis ze zdjęciami spoza obecnej galerii wymaga również wybrania Zdjęć. Łącznie najwyżej 16 zdjęć.
- Główna aktualizacja treści nie zmienia SKU, EAN, produktu katalogowego, parametrów, GPSR, dostawy, VAT ani statusu publikacji. Kody mają osobną potwierdzaną akcję opisaną powyżej. Nie są importowane z paczki automatycznie. Pierwszy zakres aktualizacji to pięć jawnie dostępnych pól.
- Operacja nie tworzy ani nie publikuje oferty; dotyczy istniejącego ID na bieżącym koncie i środowisku.

## Spójność i wynik niepewny

Podgląd jest w pamięci, związany z kontem i pełnym odczytanym stanem oferty (bez przejściowych pól validation/updatedAt). Zmiana wyboru pól lub celu unieważnia podgląd. Przed zapisem ponawiana jest walidacja źródła i odczyt; również po przesłaniu zdjęć. Współbieżna edycja wymaga nowego podglądu.

PATCH ma ścisłą listę dozwolonych pól i nie wysyła publication ani productSet. Istniejący trwały rejestr zapisów blokuje powtórzenie przy nieznanym wyniku i współdzieli klucz konta/środowiska/ID z wcześniejszą edycją. HTTP 202 i timeout wymagają jawnego sprawdzenia wyniku. Nie ma automatycznego ponowienia PATCH. „Sprawdź wyniki aktualizacji” wykonuje odczyt i zwalnia blokadę tylko po zgodnym wyniku. Niepewność nie oznacza cofnięcia zmian. Częściowy sukces serii jest raportowany per wiersz; nie ma fikcyjnej transakcji obejmującej wiele ofert.

Brak migracji i nowych zależności. Nie wykonywano rzeczywistych zapisów na koncie użytkownika. Próby są syntetyczne. Udostępnione na polecenie właściciela w paczce 0.103.11.

## Weryfikacja wdrożenia

Przeprowadzono pełny zakres lokalnych kontroli projektu z modułami GUI w osobnych procesach oraz ponowne kontrole zmienionych modułów. Ruff/format, mypy, Bandit i 7 kontraktów importów poprawne. W pełnym przebiegu zaktualizowano dwie stare asercje oczekujące „Już na Allegro” do obowiązującego statusu ACTIVE „Opublikowane”; ponowny przebieg modułu poprawny. Nowe testy obejmują weryfikację HTTP PATCH, zachowanie chronionych pól, zdjęcia/opis, kontekst konta, konflikt po przesłaniu zdjęć, timeout i HTTP 202, podrobiony plan, błędne dane i walutę, zakres, niejednoznaczność i dwa wiersze z jednym celem, zgodę i zamykanie podczas pracy. Sprawdzono okno w obu motywach przy 900×720, 1366×768 i 1920×1080. Testy Qt offscreen nie zastępują odbioru natywnego Windows/DPI.

Weryfikacja korekt po 0.103.11: testy kliknięcia w nazwę SKU, częściowego zakresu z jawnym pominięciem niedopasowanych pozycji, pól kodów osobno/razem i zachowania pustych kodów, przekazania ID do edytora, wizualnego podglądu z rzeczywistym QPixmap ze zdjęcia syntetycznego, obu motywów i trzech rozmiarów okna, aktualizacji samego opisu bez galerii. Kontrole integracji osadzonego przygotowania i istniejącego API edycji również poprawne. Ruff/format, mypy, Bandit i granice warstw poprawne. Bez rzeczywistych zapisów Allegro w testach.

## Propozycja po wykryciu istniejącej oferty

Sprawdzenie duplikatów oraz kontrola przed nowym POST proponują przejście do
aktualizacji znalezionych pozycji. Domyślna odpowiedź to Nie: oferta pozostaje
bez zmian. Tak otwiera istniejący edytor wyłącznie dla wykrytych pozycji;
użytkownik wybiera pola, pobiera wizualny podgląd i osobno zatwierdza zapis.
Nie powstaje drugi mechanizm PATCH. Zachowane są ID, status publikacji,
obecna galeria przy braku zdjęć i blokady niepewnych zapisów.

Pełna lista kandydatów ze sprawdzenia duplikatów jest przekazana edytorowi.
Przy wykryciu podczas serii raportowe pierwsze ID nie jest automatycznie
wybierane jako cel: należy użyć dopasowania w edytorze. Wieloznaczne wyniki
wymagają wyboru celu. Pytanie dla tego samego zestawu dopasowań pojawia się
raz na sesję; ponowne otwarcie pozostaje dostępne przez Aktualizuj z paczki.
Po zakończeniu bieżącej serii pytanie nie wstrzymuje innych nowych ofert.
Zmiana robocza bez nowej paczki. Testy na syntetycznych danych, bez zapisu na
rzeczywistym koncie Allegro.

## Uproszczone przygotowanie wykrytych ofert

Po nowszej prośbie właściciela o automatyczną aktualizację i czytelniejsze okno:
wykrycie istniejących ofert otwiera od razu przygotowanie podglądu, bez wstępnego
pytania o przejście. Jednoznaczne dopasowanie SKU wybiera cel; kilka celów nadal
wymaga wskazania. Domyślne pola to tytuł, opis i zdjęcia, a brak opisu lub galerii
zachowuje obecne dane. Cenę i ilość użytkownik może włączyć jawnie; domyślna ilość
nowych szkiców nie zastępuje automatycznie stanu oferty. Odczyty wykonują się
automatycznie, PATCH dopiero po przycisku i końcowym potwierdzeniu zawierającym
SKU, ID oraz listę zmienianych pól. Zachowane rejestry, kontrola sesji, zatrzymanie,
świeży odczyt przed zapisem i blokada niepewnego wyniku. Nie zmieniono logiki
ręcznej aktualizacji z menu. Bez migracji i zależności, bez nowej paczki.

Sprawdzenie: 45 testów GUI/integracyjnych aktualizacji i propozycji, Ruff, mypy,
siedem kontraktów importów. Testy wyłącznie na syntetycznych danych bez Allegro.

## Galeria bez zdjęć dopisywanych z katalogu

Oferty tworzone z istniejącego produktu przekazują teraz
`productSet[0].product.images: []` oraz własną uporządkowaną galerię w głównym
`images`. Dotyczy też produktu dopasowanego po EAN. Taką samą pustą listę
przekazujemy przy zmianie produktu/EAN istniejącej oferty, zachowując jej
własne zdjęcia i opis. Transport dopuszcza wyłącznie pustą listę dla referencji
produktu; nie rozszerzono go o dowolne zmiany katalogu.

Jawna definicja nowego produktu nadal wymaga własnych zdjęć produktu; nie
zastępujemy ich pustą listą. Aktualizacja samej galerii z paczki nadal wykonuje
PATCH własnego `images`, bez zmiany produktu. Nie zmieniono kolejności obrazów
ani sekcji ZIP, nie rozpoznajemy banerów po nazwie marki. Już wystawione galerie
nie zmienią się bez zatwierdzonej aktualizacji.

Źródło: [Allegro — własne zdjęcia i opis oferty](https://developer.allegro.pl/tutorials/jak-jednym-requestem-wystawic-oferte-powiazana-z-produktem-D7Kj9gw4xFA#wlasne-zdjecia-i-opis-oferty),
sekcja o pustej tablicy `product.images`. Allegro ostrzega, że bez własnego opisu
zdjęcia mogą zostać pobrane razem z opisem katalogowym; przygotowanie programu
wymaga własnego opisu. Weryfikacja obejmuje żądanie, transport i kolejność galerii
na syntetycznych danych, bez zapisu na rzeczywistym koncie.

## Przycisk Zaktualizuj oferty

Po nowszej prośbie właściciela osobny przycisk w pasku działań przygotowania
oraz krok Produkty Allegro w konfiguratorze uruchamiają automatyczny podgląd
aktualizacji opublikowanych ofert. Zakres: zaznaczone pozycje, a bez zaznaczenia
widoczne pozycje paczki. Dopasowanie po SKU ignoruje wielkość liter; wybiera
wyłącznie jednoznaczny ACTIVE. Szkic i zakończona oferta nie są automatycznym
celem tej akcji. Ręczne ID także przechodzi kontrolę ACTIVE w przypadku użycia.
Dwa aktywne dopasowania wymagają wyboru, dwa wiersze z jednym celem są blokowane.

Domyślnie zaznaczone: tytuł, opis, zdjęcia, cena i ilość; każde pole można wyłączyć.
Cena i ilość pochodzą z bieżących ustawień paczki (ilość może być wartością
ustawioną przez użytkownika lub jego domyślną). Puste opis/zdjęcia/cena są
pomijane. EAN i sygnatura nadal mają osobny formularz z odrębnymi kontrolami.
Produkt katalogowy, GPSR, dostawa, ID i publikacja nie są nadpisywane przez tę
akcję. Zapis po końcowym potwierdzeniu podglądu; brak automatycznego PATCH
po samym otwarciu, zachowane rejestry i świeży odczyt przed zapisem.

Bez nowej paczki do osobnego polecenia. Poprzedni tryb ręcznej aktualizacji
pozostaje dostępny w menu i nadal obejmuje także szkice.

Weryfikacja nowego przycisku: 49 testów aktualizacji i dopasowania, kontrole
Ruff/formatowania, mypy, siedem kontraktów importów i diagnostyka zaliczone.
Testy syntetyczne, bez zapisów na koncie Allegro.

## Potwierdzanie wyniku i czytelność po zapisie

Po zgłoszeniu 0.103.21 z samym „Sprawdź wynik”: odpowiedź asynchroniczna jest
sprawdzana od razu, a następnie GUI wykonuje do trzech zaplanowanych odczytów
wyniku (bez ponawiania PATCH). PRZETWARZANIE/Retry-After jest oczekiwaniem,
nie błędem zapisu; transport nadal egzekwuje odczekanie. Zatrzymanie, zamknięcie
lub zmiana konta blokują dalsze odczyty. Po limicie pozostaje jawne sprawdzenie.

Tabela i liczniki rozróżniają Zaktualizowano (potwierdzono odczytem), Bez zmian
(nic nie wysłano), Oczekiwanie na Allegro, Nie potwierdzono zmian i Błąd
aktualizacji. Podgląd zatwierdzonych danych pozostaje po wysłaniu, a wynik
wybranej pozycji i powód są widoczne nad podglądem bez zmiany zakładki.
Niewysłane plany nie są kasowane przy wysłaniu innego zaznaczenia.
Nieznanego wyniku nie można wysłać ponownie; rejestr pozostaje źródłem blokady.
Nie uznajemy sukcesu na podstawie samego HTTP202 ani braku wyjątku.
Usunięto podwójne checkboxy i podwójne teksty SKU w tabeli aktualizacji.

Dolne podsumowanie przygotowania jest domyślnie zwinięte do jednego wiersza.
Przycisk Rozwiń wyniki pokazuje grupy i akcję kontynuacji. Krótki komunikat
operacji nie rozciąga stopki na kolejne wiersze. Logika filtrowania/zgód bez zmian.

Weryfikacja: 76 testów aktualizacji i podsumowania oraz 15 regresji osadzonego
widoku/centrum, Ruff/format, mypy i siedem kontraktów importów. Syntetyczne
Linux/offscreen; bez testu rzeczywistego konta Allegro. Bez nowej paczki.

## Dlaczego nie potwierdzono i co, jeśli dane nie zmieniły się

Po kolejnym zgłoszeniu: potwierdzenie nowych prób porównuje odciski konkretnych
pól i chronionych powiązań zamiast całej odpowiedzi GET. Pomija techniczne
metadane, rozpoznaje format liczby i rendycję tego samego zdjęcia Allegro,
zachowując kontrolę treści, kolejności, liczby zdjęć, waluty i ilości.
Powód wymienia nazwy różniących się pól. Starsze próby bez odcisków pól nadal
wymagają pełnego historycznego porównania — nie uznajemy ich automatycznie za
sukces ani nie usuwamy blokad. ADR-139 opisuje techniczny format rejestru.

HTTP422 z odczytu operacji aktualizacji jest teraz odmową z konkretnym powodem
z `errors`, a nie ogólnym niepotwierdzonym wynikiem. Nie jest to dowód, że taki
błąd wystąpił w każdej zgłoszonej ofercie; rzeczywisty powód musi pochodzić
z odpowiedzi Allegro. Nie potwierdzono żadnego zapisu na koncie użytkownika.
Zmiany lokalne po 0.103.22, bez nowej paczki do osobnego polecenia.

Weryfikacja poprawki po 0.103.22: 1438 testów poza GUI zaliczone (DPAPI pominięty
na Linux), 27 testów GUI aktualizacji/propozycji zaliczone. Ruff, formatowanie,
mypy, import-linter i Bandit zaliczone. Testy obejmują zmianę metadanych,
rendycję zdjęcia, restart rejestru, błędne pole i rzeczywistą odpowiedź HTTP422
na odczyt operacji (na transporcie testowym), bez zapisów na koncie Allegro.

## Stara próba blokuje nową aktualizację

Komunikat o starszym rejestrze oznacza blokadę poprzedniej niepotwierdzonej
próby, a nie sam brak dopasowania czy zawsze odmowę Allegro. Nowy przycisk
„Przygotuj nową aktualizację…” sprawdza zaznaczone jednoznaczne ID.
Po potwierdzonym zakończeniu/odmowie operacji i odczycie obecnej oferty pokazuje
podsumowanie. Zgoda archiwizuje stary rejestr po powtórzeniu kontroli i daje
nowy podgląd; nie wysyła nic do Allegro. Dopiero Zatwierdź aktualizację wykonuje
nowy zapis z odrębnym potwierdzeniem. To nowa próba, nie uznanie starej za sukces.

Jeśli operacja nadal trwa, brakuje jej ID, trwa odczekanie lub serwer nie pozwala
ustalić stanu, rejestr pozostaje zablokowany. Nie usuwaj go ręcznie. Odmowa
Allegro może wymagać poprawienia wskazanych danych przed nowym zapisem.
Szczegóły: ADR-140. Poprawka lokalna poza 0.103.23, bez nowej paczki do polecenia.

Weryfikacja nowego przejścia: 109 testów kontroli blokad, aktualizacji, rejestru
i GUI zaliczone. Przypadki obejmują zgodę/odmowę, trwającą operację, zmianę danych
lub rejestru, wygaśnięcie kontroli, brak ID operacji i awarię archiwum. Potwierdzono
na transporcie testowym: kontrola i archiwizacja nie wykonują PATCH; osobno
zatwierdzony nowy zapis rzeczywiście zmienia dane fixture. Bez realnego konta.
