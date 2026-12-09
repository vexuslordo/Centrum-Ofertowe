# Audyt czystego kodu VexLab 0.103.3

**Aktualizacja po audycie:** na polecenie „Naprawiamy” wykonano lokalne poprawki B1–B6. Ich zakres, granice i weryfikację opisuje [raport napraw](NAPRAWY_PO_AUDYCIE_2026_12_08.md). Poniższe ustalenia pozostają historycznym opisem wydanej wersji 0.103.3 sprzed napraw.

Data: 2026-12-08. Zakres: kod lokalny odpowiadający wydaniu 0.103.3.dev0. Audyt bez zmian implementacji, zależności, danych i numeru wersji; bez budowania lub publikowania paczki.

## Ocena

Projekt ma działające zabezpieczenia techniczne: typowanie, kontrolę stylu i sprawdzane granice warstw. Największy dług dotyczy struktury GUI: zbyt wiele odpowiedzialności w pojedynczych klasach, przebudowywanie istniejących widoków przez dostęp do ich wnętrza oraz rozproszone obliczanie układu. Utrudnia to bezpieczne zmiany wyglądu mimo zielonych testów.

Nie stwierdzono w przejrzanym zakresie problemu wymagającego awaryjnego wycofania programu. Nie jest to pełny audyt bezpieczeństwa ani potwierdzenie braku błędów w całych 59 tysiącach linii.

P1 = pierwszy etap porządkowania, ze względu na wpływ na dalsze zmiany; P2 = następny etap; P3 = usprawnienie narzędzi. Te priorytety dotyczą utrzymania kodu, nie oznaczają incydentu produkcyjnego.

## Metoda i zakres dowodów

- Analiza AST wszystkich 257 plików Python w `src/vexlab`: rozmiary modułów i funkcji, warstwy, szerokie wyjątki, identyczne ciała funkcji.
- Ręczny przegląd wybranych obszarów: powłoka, przygotowanie szkiców, wiadomości i karta klienta, układ adaptacyjny, miniatury, modele odczytu zamówień, wykonawca zadań, transport Allegro i pakowanie źródeł. Nie przeprowadzono przeglądu każdej linii wszystkich modułów.
- Bieżące kontrole: Ruff, formatowanie, mypy, import-linter i Bandit.
- Jeden dodatkowy eksperyment Qt na danych syntetycznych potwierdzający ponowne dekodowanie obrazu. Plik próby pozostał poza źródłami produktu: `/workspace/work/test_clean_code_probe.py`.
- Pełnych 2023 testów wydania nie powtarzano w audycie. Ich wcześniejszy wynik jest udokumentowany w `POPRAWKA_0_103_3.md`; nie należy go przedstawiać jako nowego wykonania podczas tego audytu.

### Metryki

| Miara | Wynik |
|---|---:|
| Pliki Python w `src/vexlab` | 257 |
| Linie źródeł, łącznie z komentarzami i pustymi liniami | 59 737 |
| Linie GUI | 39 251, około 65,7% źródeł |
| Pliki ponad 800 linii | 11 |
| Funkcje i metody ponad 100 linii, wraz z funkcjami zagnieżdżonymi | 60 |
| Największy moduł | `gui/okno.py`: 3242 linie |
| Kolejny największy moduł GUI | `gui/nowe_szkice_allegro.py`: 2660 linii |
| Karta klienta | `gui/pelna_karta_klienta.py`: 850 linii |

Progi 100/800 służą do wybrania miejsc do przeglądu. Sama długość nie dowodzi błędu ani nie uzasadnia automatycznego dzielenia kodu. Analiza identycznych ciał funkcji od 15 linii nie wykazała duplikatów; nie wyklucza to podobnych implementacji o różnych nazwach i strukturze.

## Ustalenia

### C1. P1 — powłoka i przygotowanie szkiców skupiają zbyt wiele odpowiedzialności

**Dowody:** `src/vexlab/gui/okno.py:301`, `:442`, `:1991`, `:2152`, `:2426`, `:2580`, `:3010`; `src/vexlab/gui/nowe_szkice_allegro.py:150`, `:2093`.

Powłoka obsługuje budowę widoków, nawigację, wybór produktów, formularze i zapis, eksport/import, zadania w tle oraz zamykanie aplikacji. Konstruktor okna przygotowania szkiców ma 416 linii; `uzupelnij()` ma 308 linii i łączy dobór zakresu, sprawdzanie danych, tworzenie formularza, odczyt pól i obsługę zastosowania zmian.

**Skutek:** modyfikacja jednej funkcji wymaga rozumienia stanu wielu innych ekranów. Rozdzielenie katalogów na warstwy nie rozwiązuje nadmiaru odpowiedzialności wewnątrz klasy GUI.

**Zalecenie:** pozostawić powłoce nawigację i składanie ekranów; wyodrębniać pojedyncze kontrolery scenariuszy, np. edycji produktu, eksportu oraz przygotowania parametrów szkicu. Rozdzielić budowanie formularza od zebrania wartości i wywołania istniejącego przypadku użycia. Nie dzielić pliku mechanicznie co określoną liczbę linii.

**Kryterium zakończenia:** zmiana formularza parametrów nie wymaga modyfikowania obsługi wysyłki, nawigacji ani wykonawcy zadań; testy istniejących scenariuszy pozostają zielone.

### C2. P1 — karta klienta powstaje przez ingerowanie we wnętrze innego widoku

**Dowody:** `src/vexlab/gui/pelna_karta_klienta.py:765`, w szczególności `:770`, `:794`, `:795`, `:824`, `:833`; `src/vexlab/gui/zdjecia_karty_klienta.py:71`.

`UkladPelnejKartyKlienta` usuwa elementy z istniejącego layoutu, zachowuje ukryte elementy, zmienia rodzica widżetów, ukrywa przyciski na podstawie ich polskich napisów oraz zastępuje `panel.stan`. Parametr jest zadeklarowany jako bazowy widok, a następnie rzutowany na `PanelWiadomosci`. Odczyt zdjęć korzysta z prywatnego `p._aktualne()` i przechodzi przez `p.powiazania.miniatury`.

**Skutek:** działanie zależy od niejawnej struktury innego ekranu. Zmiana tekstu przycisku może zmienić jego widoczność; refaktoryzacja panelu może uszkodzić kartę bez naruszenia kontraktu warstw. `cast()` nie sprawdza poprawności obiektu w czasie działania.

**Zalecenie:** budować kartę zamówienia z jawnych komponentów i jednego kontrolera rozmowy; udostępnić publiczne sygnały, akcje i dane zamiast przenoszenia ukrytego ekranu. Przekazywać obsługę miniatur i sprawdzenie kontekstu wprost. Zachować istniejące szkice i powiązania.

**Kryterium zakończenia:** karta nie przeszukuje przycisków po napisach i nie musi znać prywatnych pól panelu; ten sam kontroler może zasilać skrzynkę i kartę bez budowania niewidocznej kopii interfejsu.

### C3. P2 — kilka komponentów niezależnie wylicza ten sam budżet wysokości

**Dowody:** `src/vexlab/gui/pelna_karta_klienta.py:321`; `src/vexlab/gui/dopasowane_podsumowania.py:205`; `src/vexlab/gui/mini_czat_zamowienia.py:66`; `src/vexlab/gui/uklad_przestrzeni_zamowienia.py:50`.

Wysokość rozmowy zależy od odejmowania wysokości produktów i stałej 112. Dostawa sumuje linie, odejmuje wysokości rodzeństwa i ogranicza wynik do 320. Dymki stosują osobne budżety 18/20/22 pikseli, a przełączenie kolumn następuje przy 430/1050. Te wartości i odpowiedzialności nie mają jednego właściciela.

**Skutek:** zmiana marginesu lub wysokości nagłówka wymaga znalezienia powiązanych obliczeń w kilku plikach. Layout wpływa na wysokość tekstu, tekst na wysokość karty, a karta ponownie na dostępny layout. To ryzyko regresji przy zmianie treści i czcionek; nie jest to dowód, że każda konfiguracja DPI jest obecnie uszkodzona.

**Zalecenie:** jeden komponent powinien rozdzielać dostępną przestrzeń. Karty powinny zgłaszać naturalny rozmiar i minimalną czytelną wysokość; nie powinny przeglądać rodzeństwa. Spiąć uzasadnione stałe w nazwany zestaw wymiarów i korzystać z rzeczywistych metryk tekstu.

**Kryterium zakończenia:** zmiana marginesów nie wymaga poprawek w kalkulatorze wysokości rozmowy i dostawy. Utrzymać testy braku nakładania się sekcji, długich tekstów i przejść duże→małe→duże; dodać testy przy samych progach przełączenia, bez kopiowania każdej stałej implementacji do asercji.

### C4. P2 — miniatura jest dekodowana przed sprawdzeniem, czy już ją wyświetlono

**Dowody:** `src/vexlab/gui/zdjecia_karty_klienta.py:40`, `:49`, `:82`.

`_pokaz()` tworzy `QPixmap` i wykonuje `loadFromData()` przed sprawdzeniem właściwości `ofertaZdjecie`. Odczyt istniejącej miniatury z pamięci przy kolejnych zdarzeniach widoku ponownie przechodzi tą ścieżką.

**Potwierdzenie:** w eksperymencie po pierwszym ustawieniu obrazu pięć kolejnych wywołań `_pokaz()` spowodowało pięć kolejnych `loadFromData()`, mimo że obraz widniał już w etykiecie. Test przeszedł, potwierdzając obecne zachowanie. Nie zmierzono czasu ani obciążenia dużej rzeczywistej listy; nie stwierdzono tu pięciu dodatkowych żądań HTTP.

**Zalecenie:** sprawdzać, czy są etykiety wymagające aktualizacji, przed dekodowaniem; ewentualnie przechowywać gotową miniaturę po stronie GUI z kluczem obejmującym ofertę, rozmiar i sesję. Zachować istniejące ograniczenia rozmiaru danych i ochronę zmiany konta.

**Kryterium zakończenia:** ponowne pokazanie niezmienionej miniatury nie powoduje kolejnego dekodowania; zmiana oferty, sesji lub docelowego rozmiaru nadal aktualizuje zdjęcie.

### C5. P2 — podobna orkiestracja miniatur istnieje w dwóch miejscach

**Dowody:** `src/vexlab/gui/miniatury_zamowien.py:71`, `:83`, `:94`; `src/vexlab/gui/zdjecia_karty_klienta.py:66`, `:91`, `:102`.

Obie implementacje wybierają widoczne oferty, pobierają do czterech zdjęć, pilnują sesji, stosują limit 512 KiB, pamięć 128 pozycji i kolejne zadania. Nie jest to dosłownie identyczny kod, ale ta sama polityka jest utrzymywana osobno. Jeden widok przechowuje gotowe ikony, drugi bajty i ponownie je dekoduje.

**Skutek:** poprawka limitów, unieważniania wyników albo ponawiania może trafić tylko do jednego ekranu.

**Zalecenie:** wydzielić wspólną, małą obsługę kolejki i pamięci miniatur oraz pozostawić osobne adaptery widoków do wskazywania widocznych identyfikatorów i prezentacji wyniku. Nie łączyć obu ekranów w jedną dużą klasę.

**Kryterium zakończenia:** polityka sesji, limitów i obsługi niedostępnego zdjęcia ma jeden zestaw testów; oba widoki zachowują dotychczasowe zachowanie.

### C6. P2 — wspólny kontrakt zadań jest własnością modułu producentów

**Dowody:** `src/vexlab/gui/producenci.py:58`; importy `Uruchom` w 37 innych plikach GUI, m.in. `wiadomosci_allegro.py` i `karty_klientow_wiadomosci.py`.

Ogólny alias `Uruchom` znajduje się w ekranie producentów. Wyniki i callbacki są określone jako `object`, więc powiązanie konkretnego typu wyniku z odbiorcą odtwarzają ręczne rzutowania, np. w obsłudze zdjęć.

**Skutek:** niezwiązane ekrany zależą od modułu producentów; mypy nie sprawdza w pełni zgodności operacji i jej callbacku. Sam `Signal(object)` na granicy Qt jest uzasadniony, ale nie wymusza używania `object` we wszystkich kontraktach powyżej tej granicy.

**Zalecenie:** przenieść publiczny kontrakt do neutralnego modułu GUI obsługującego zadania. Zaproponować typowany kontrakt zachowujący typ wyniku operacji aż do callbacku, z konwersją w jednym adapterze Qt. Nie usuwać istniejących zabezpieczeń cyklu życia `QRunnable`.

**Kryterium zakończenia:** ekran wiadomości nie importuje modułu producentów tylko po alias; niezgodny typ wyniku i callbacku jest wykrywany przez mypy.

### C7. P2 — model odczytu przekazuje kwotę jako gotowy tekst

**Dowody:** `src/vexlab/przypadki_uzycia/zamowienia_allegro.py:17`, `:26`; `src/vexlab/gui/produkty_karty_zamowienia.py:12`.

Cena pozycji, suma zamówienia i wpłata są łańcuchami. GUI ponownie parsuje cenę wyrażeniem regularnym, aby obliczyć wyłącznie prezentacyjną wartość pozycji. Obecny parser stosuje Decimal i ograniczenia — nie stwierdzono tu błędu rachunkowego. Problemem jest połączenie danych liczbowych i sposobu ich wyświetlania.

**Skutek:** zmiana formatu ceny może uszkodzić prezentację wartości pozycji. Zlokalizowany tekst `279,00 PLN` nie odpowiada obecnemu kontraktowi parsera `279.00 PLN`; nie oznacza to, że aktualny mapper właśnie taki zlokalizowany tekst dostarcza.

**Zalecenie:** na granicy modelu odczytu rozdzielić kwotę i walutę albo przekazać przygotowane, typowane podsumowanie pozycji; formatować tekst dopiero przy prezentacji. To zalecenie do osobnego projektu zmiany DTO, nie zgoda na zmianę reguł pieniędzy, schematu bazy lub modelu domenowego podczas audytu.

**Kryterium zakończenia:** wygląd kwoty można zmienić bez parsowania własnego tekstu GUI i bez zmiany wartości liczbowej.

### C8. P3 — skrypt pakowania zawiera narastający katalog historii projektu

**Dowody:** `scripts/package_source.py:64` do końca listy przy `:752`; cały plik ma 762 linie.

Po spakowaniu drzew katalogów skrypt sprawdza ręcznie utrzymywaną listę setek plików z kolejnych wydań, obejmującą dokumenty i wcześniejsze poprawki. Sprawdzanie kompletności jest potrzebne, ale historia wydań dominuje nad samą procedurą pakowania.

**Skutek:** każde wydanie dopisuje kod narzędziowy; łatwo pominąć nowy zasób, a samo potwierdzenie obecności dawnych dokumentów nie dowodzi działania nowej funkcji.

**Zalecenie:** oddzielić deklaratywny manifest od algorytmu pakowania. Walidować wymagane punkty wejścia, kompletność bieżących zasobów, bezpieczną strukturę ZIP i sumy; zachować obowiązujące wymagania historyczne jawnie w manifeście, zamiast usuwać je przy porządkowaniu.

**Kryterium zakończenia:** dodanie dokumentu wydania nie wymaga rozbudowy funkcji `main()`; testy wykrywają brak aktualnego modułu lub zasobu.

## Co działa dobrze

- Import-linter potwierdził 7 kontraktów warstw. Nie wykryto w tych kontraktach zależności centrum od Qt, SQL czy konkretnych klientów HTTP.
- Ruff i formatowanie przechodzą dla 532 plików kodu, testów i skryptów; mypy strict przechodzi dla 257 modułów źródeł.
- Bandit zakończył się bez zgłoszonych problemów. Wypisał ostrzeżenia dotyczące tekstu komentarzy `nosec`; nie jest to audyt wszystkich zagrożeń bezpieczeństwa.
- Jedyny szeroki `except Exception` znaleziony analizą AST jest na granicy wykonawcy zadań (`gui/zadania.py:37`), po rozróżnieniu znanych błędów. Nie należy go mechanicznie usuwać: chroni proces przed nieoczekiwanym wyjątkiem i ma osobną kategorię wyniku.
- Są znaczące testy zachowania: niepełna płatność, zmiana konta, spóźnione zdjęcie, zachowanie danych, pełny tekst, geometria po zmianie rozmiaru i dostęp do kolejnych produktów. Nie wszystkie testy są wyłącznie odbiciem implementacji.
- Do obliczania prezentacyjnej wartości pozycji użyto Decimal, a nie float. Zdjęcia mają limity i są odczytywane asynchronicznie.

## Proponowana kolejność prac

1. Mała poprawka C4 z testem liczby dekodowań, bez łączenia jej z przebudową całego GUI.
2. Usunięcie zależności karty od ukrytego ekranu i napisów przycisków (C2), z zachowaniem szkiców, powiązań i publicznych zachowań.
3. Jeden właściciel podziału przestrzeni (C3). Na tym etapie utrwalić obecnie oczekiwany wygląd i badać zakres rozmiarów okna, zamiast wielokrotnie poprawiać pojedyncze stałe.
4. Wydzielenie scenariuszy z dużych modułów (C1), po jednym scenariuszu na zmianę. Zacząć od obszarów, które faktycznie są dalej rozwijane.
5. Wspólny kontrakt zadań i polityka miniatur (C6/C5), potem osobno DTO kwot i manifest wydania (C7/C8).

Każda refaktoryzacja powinna mieć jeden cel i zachować funkcjonalność. Nie proponuję przepisywania aplikacji od zera ani zmiany stosu. W audycie nie wykonano tych zmian; jedynym nowym plikiem produktu jest ten raport.

## Powtarzalność

Z katalogu projektu:

```bash
.venv/bin/ruff check src tests scripts
.venv/bin/ruff format --check src tests scripts
.venv/bin/mypy src
.venv/bin/lint-imports --no-cache
.venv/bin/bandit -r src -q
QT_QPA_PLATFORM=offscreen .venv/bin/python -m pytest -qs /workspace/work/test_clean_code_probe.py
```

Artefakty robocze audytu: `/workspace/work/clean-audit-metrics.json`, `clean-audit-lint.log`, `clean-audit-types.log`, `clean-audit-imports.log`, `clean-audit-bandit.log`, `clean-audit-probe.log`. Ostatnia próba wymaga środowiska Qt i pomocniczych fixture'ów testowych; nie pobiera zdjęć rzeczywistych klientów ani nie wykonuje zapisów do Allegro.
