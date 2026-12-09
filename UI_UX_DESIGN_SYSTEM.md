# VexLab — system projektowania UI i UX

Wersja 0.3 • 2026-11-02 • specyfikacja do przeglądu.

## 1. Cel i status

WYMAGANIE: nowoczesna aplikacja PySide6 inspirowana Microsoft Fluent Design i Windows 11. Spójny system współdzielonych komponentów, nawigacja boczna, nowoczesne tabele, formularze, dialogi, powiadomienia, postęp, obsługa motywów, DPI, klawiatury i technologii wspomagających. Efekty wizualne nie mogą pogarszać użyteczności ani wydajności.

WYMAGANIE UI-REF-01: załączony przez użytkownika ekran jest obowiązującym wzorcem wyglądu i widocznych opcji. Jego ciemna granatowa kolorystyka, kompozycja dashboardu, menu i hierarchia wizualna zastępują wcześniejszą ogólną propozycję UI. Szczegółowe zachowania niewidoczne na obrazie, tokeny odtworzone przybliżeniowo i rozwiązania techniczne pozostają PROPOZYCJAMI. Nie istnieje jeszcze implementacja interfejsu; jest fundament techniczny etapów 1–2. Pełna specyfikacja wzorca i kryteria odbioru znajdują się w sekcjach 15–23.

## 2. Architektura prezentacji — propozycja

Podział `gui`: `design_system` (tokeny i wspólne komponenty), `shell` (okno, nawigacja, kontekst), `views` (strony), `viewmodels` (stan i intencje), `models` (modele Qt list/tabel) oraz `resources` (ikony i tłumaczenia). Dokładne katalogi są propozycją, mieszczą się w warstwie `gui`.

Widok posiada układ, wiązanie kontrolek i kolejność fokusu. Model widoku posiada stan ekranu, aktywne filtry, walidację formatu i wywołanie przypadku użycia. Przypadek użycia rozstrzyga proces, a domena legalność zmiany. Model tabeli Qt adaptuje wynik zapytania; nie jest repozytorium ani encją domenową.

Nie przekazywać `QWidget`, `QObject`, sygnału, `QModelIndex` ani `QVariant` do przypadków użycia. Zwracać zwykłe DTO. Ewentualny `QObject` modelu widoku należy do GUI. Błędy domenowe mapować na komunikaty i pola za pośrednictwem stabilnych kodów, nie przez analizowanie tekstu wyjątku.

Warstwa komponentów ma ukrywać zależność od QFluentWidgets, jeśli zostanie wybrana. Publiczne API ekranów nie powinno wymagać klas tej biblioteki. Wymiana komponentu wizualnego nie zmienia Produktu ani przypadku publikacji Oferty.

## 3. Tokeny i motywy — propozycja

Token semantyczny opisuje rolę, np. `surface.card`, zamiast lokalnego koloru `gray_17`. Kontrolki korzystają z tokenów i wariantów; nie mają własnej palety QSS na każdej stronie. Właścicielem tokenów jest Design System, a zmianę sprawdza się w galerii komponentów dla obu motywów i wszystkich stanów.

| Token | Jasny | Ciemny | Zastosowanie |
|---|---|---|---|
| `surface.window` | `#F3F6FA` | `#0B1420` | Tło okna |
| `surface.card` | `#FFFFFF` | `#101C29` | Karty i formularze |
| `surface.raised` | `#FFFFFF` | `#1E2B3C` | Menu i dialogi |
| `text.primary` | `#172235` | `#F4F7FC` | Główna treść |
| `text.secondary` | `#52647A` | `#A4B2C5` | Opisy |
| `accent.fill` | `#0068D7` | `#0078F5` | Główna akcja |
| `accent.on_fill` | `#FFFFFF` | `#FFFFFF` | Tekst na akcencie |
| `border.decorative` | `#D6DFEB` | `#26384B` | Delikatne podziały |
| `border.control` | `#707070` | `#A0A0A0` | Istotna granica pola |
| `state.error` | `#B42318` | `#FFB4AB` | Błędy |
| `state.success` | `#146C2E` | `#8FE0A4` | Powodzenie |
| `state.warning` | `#7A4B00` | `#FFD58A` | Ostrzeżenia |

Wartości są przybliżeniem wzorca UI-REF-01, nie wynikiem pomiaru pikseli ani audytu kontrastu. Jasny motyw jest wariantem pochodnym. Biały tekst na niebieskim przycisku wymaga pomiaru i w razie potrzeby przyciemnienia tła bez zmiany charakteru wzorca. Dla każdego rzeczywistego zestawienia tekst/tło i stanu hover/disabled/selected trzeba zmierzyć kontrast. Proponowane kryteria produktu: 4,5:1 dla zwykłego tekstu, 3:1 dla dużego tekstu i istotnych elementów graficznych; mają charakter kryteriów projektu, nie deklaracji certyfikacji dostępności.

Motywy: jasny, ciemny i systemowy. Preferencję zapisywać technicznie, bez tworzenia danych biznesowych. Tryb systemowy reaguje na zmianę Windows podczas pracy; jawny wybór użytkownika ma pierwszeństwo. Motyw wysokiego kontrastu powinien używać kolorów systemowych i widocznego fokusu zamiast przezroczystości. Nie polegać na samym kolorze: status ma nazwę i ikonę.

## 4. Typografia, miary i głębia — propozycja

Rodzina: Segoe UI Variable, jeśli dostępna, następnie Segoe UI i font systemowy. Nie dołączać plików fontu bez sprawdzenia praw redystrybucji. Dla tekstu skalowalnego preferować jednostki punktowe; geometria w logicznych jednostkach Qt, nigdy mnożona ręcznie ponownie przez współczynnik DPI.

| Rola | Rozmiar | Waga | Użycie |
|---|---|---|---|
| Nagłówek strony | 22 pt | Semibold | Jeden główny tytuł |
| Nagłówek sekcji | 16 pt | Semibold | Grupy treści |
| Tekst podstawowy | 10,5 pt | Regular | Formularze i tabele |
| Etykieta | 10,5 pt | Semibold | Krótkie nazwy pól |
| Pomocniczy | 9,5 pt | Regular | Opisy i metadane |

Skala odstępów: 4, 8, 12, 16, 24, 32, 48 logicznych jednostek. Margines strony 16, karty 16, odstęp etykieta–pole 8, odstęp między polami 16. Promienie: 4 dla drobnych elementów, 8 dla kontrolek i kart, 12 dla dialogów. Wysokość standardowej kontrolki 36, wiersza tabeli 48; to wartości minimalne przy domyślnym foncie, nie sztywne ograniczenie przy większym tekście.

Cienie stosować jedynie dla elementów ponad treścią: menu, flyout i dialog. Karty zwykle rozdzielać tłem i obramowaniem. Mica/Acrylic są opcjonalne i wymagają oceny technicznej; przy braku wsparcia używać pełnego tła. Czytelność nie może zależeć od obrazu pulpitu.

## 5. Powłoka i nawigacja — propozycja

Okno: pasek tytułu z nazwą aplikacji i standardową obsługą Windows, lewa nawigacja, obszar roboczy, lokalny nagłówek strony i miejsce na status długiej pracy. Zachować minimalizację, maksymalizację, przeciąganie, układ wielu monitorów i systemowe skróty. Niestandardowa ramka wymaga osobnego prototypu dostępności i zachowania Windows.

WYMAGANIE: menu główne ma zachować grupy i pozycje widoczne na UI-REF-01: Dashboard; PRODUKTY; OFERTY; SPRZEDAŻ; ANALITYKA; NARZĘDZIA. Dokładna lista i kolejność są w sekcji 17. Dodatkowe moduły pierwotnego modelu są dostępne przez nawigację drugiego poziomu opisaną tamże, bez samowolnej przebudowy menu wzorca.

Nawigacja ma ikonę, nazwę i jednoznaczne zaznaczenie aktywnej strony. W zwinięciu ikony otrzymują etykiety dostępności i podpowiedzi. Filtry i pozycję listy zachowywać przy wejściu w szczegóły i powrocie. Zmiana aktywnego konta musi być widoczna i nie może po cichu przepinać edytowanej Oferty.

Proponowane zachowanie szerokości: od 1280 — pełna nawigacja i panel szczegółów; 960–1279 — zwinięta nawigacja, panel opcjonalny; poniżej 960 — nakładana nawigacja i szczegóły w osobnym widoku. Progi mierzone w jednostkach logicznych, do weryfikacji przy dużym tekście. Nie ustalono minimalnej wspieranej rozdzielczości.

## 6. Standard strony i stanów

Każda strona ma tytuł, krótką informację o zakresie danych, jedną wyraźną akcję główną i przewidywalne akcje pomocnicze. Filtry są oddzielone od narzędzi edycji. Liczba zaznaczonych rekordów jest widoczna przy akcjach masowych.

| Stan P | Prezentacja | Dostępna reakcja |
|---|---|---|
| Pierwsze użycie | Brak danych, opis celu modułu | Dodaj pierwszy rekord; import tylko jeśli wdrożony |
| Brak wyników | Aktywne warunki wyszukiwania | Wyczyść filtry |
| Ładowanie | Stabilny układ, wskaźnik i opis | Anuluj oczekiwanie, jeśli obsługiwane |
| Brak połączenia | Dane z czasem ostatniego odczytu | Ponów lub pracuj lokalnie w dozwolonym zakresie |
| Błąd | Zrozumiały opis i zachowanie danych formularza | Napraw, ponów, pokaż identyfikator diagnostyczny |
| Konflikt | Wersja lokalna i źródłowa z opisem różnic | Porównaj i świadomie rozstrzygnij |
| Ograniczone uprawnienia | Wyjaśnienie przy niedostępnej akcji | Instrukcja uzyskania dostępu |

Nie zastępować błędu pustą tabelą. Nie wyświetlać fałszywych statystyk demonstracyjnych w nowej instalacji. Szkielety ładowania nie powinny migać przy krótkich odczytach.

## 7. Katalog komponentów — propozycja

| Komponent | Kontrakt i wymagane stany |
|---|---|
| `AppButton` | Primary/secondary/subtle/danger, normal/hover/pressed/focus/disabled/busy; stan busy blokuje duplikat |
| `FormField` | Etykieta, pole, pomoc, wymaganie, błąd; identyczny odstęp i dostępna nazwa |
| `SearchBox` | Szukanie, czyszczenie, opis zakresu, stan wykonywania |
| `FilterBar` | Aktywne filtry, reset, zapis zestawu tylko jeśli zatwierdzony |
| `DataTable` | Model Qt, sortowanie, zaznaczenie, paginacja, komunikat pustki |
| `StatusBadge` | Tekst i ikona, znaczenie niezależne od koloru |
| `SectionCard` | Tytuł, treść i opcjonalna akcja; bez lokalnego stylowania |
| `InlineMessage` | Informacja/warning/error/success, akcja i dostępna etykieta |
| `OperationPanel` | Stan, postęp, próby, żądanie anulowania i wynik |
| `ConfirmDialog` | Konkretny skutek, zakres i przyciski opisujące czynność |
| `EmptyState` | Cel strony i możliwy następny krok bez fikcyjnych danych |

Każdy komponent ma galerię stanów w jasnym i ciemnym motywie, test klawiatury, dużego tekstu, długich polskich etykiet i błędu. Nowa strona składa istniejące komponenty; nowy wariant trafia do galerii przed powieleniem go w kilku miejscach.

## 8. Tabele danych

WYMAGANIE: sortowanie, filtrowanie i wyszukiwanie. PROPOZYCJA: `QTableView` i wyspecjalizowany `QAbstractTableModel`, delegaty do renderowania statusów; bez osobnego widżetu w każdej komórce. `QSortFilterProxyModel` tylko gdy cały przeszukiwany zbiór faktycznie jest lokalnie w modelu. Przy stronicowaniu sortowanie i filtr muszą obejmować cały wynik zapytania, a nie wyłącznie widoczną stronę.

Nagłówki mają nazwę i kierunek sortowania. Sortowanie jest deterministyczne z dodatkowym stabilnym kluczem. Kwoty wyrównane do prawej, liczby z jednostką i walutą, daty z jawnym znaczeniem. Długi tekst skracany wizualnie z możliwością odczytu całości. Nie ukrywać istotnego błędu wyłącznie w tooltipie.

Wiersz ma stan focus, hover, zaznaczenie i błąd. Zaznaczenie masowe jawnie określa „bieżąca strona” lub „wszystkie wyniki”. Akcja masowa pokazuje zakres i częściowe wyniki; jeden błąd nie może zniknąć w zbiorczym komunikacie „gotowe”.

Zapytania uruchamiać po proponowanym opóźnieniu 300 ms od wpisywania, z możliwością natychmiastowego Enter. Starsza odpowiedź nie nadpisuje nowszego zapytania. Filtry opisują operator i zakres, np. daty od–do wraz ze strefą. Rozmiar strony, indeksy i strategia wirtualizacji wynikają z pomiarów.

## 9. Formularze i walidacja

Etykieta jest nad polem lub w spójnym układzie dwukolumnowym przy odpowiedniej szerokości. Placeholder jest przykładem, nie zastępuje etykiety. Pola wymagane mają zrozumiałe oznaczenie i wyjaśnienie. Pomoc pojawia się przy polu, zanim wystąpi błąd.

GUI waliduje format i kompletność wejścia dla wygody. Ostateczna walidacja reguł następuje w przypadku użycia/domenie. Komunikat wskazuje, co poprawić; formularz zachowuje wpisane dane. Błędy wielu pól mają podsumowanie z przejściem do pierwszego błędu. Nie zgadywać wartości brakujących w imporcie.

„Zapisz” zapisuje lokalną zmianę. „Opublikuj” lub „Wyślij” uruchamia odrębny skutek zewnętrzny. Jeśli proces łączy oba kroki, nazwa przycisku i potwierdzenie muszą pokazywać oba skutki. Wyjście z niezapisanymi zmianami oferuje zapisz/porzuć/wróć; nie tracić danych przy błędzie sieci.

Współbieżna edycja nie kończy się cichym nadpisaniem. Ekran porównania pokazuje pola zmienione lokalnie i w źródle. Wrażliwych danych nie kopiować automatycznie do schowka.

## 10. Dialogi, powiadomienia i błędy

Modalność stosować dla decyzji blokującej bieżący proces. Informacje i postęp mają panel w kontekście pracy. Dialog potwierdzenia opisuje obiekt, zakres i skutek, np. „Zakończ publikację 12 ofert”, zamiast „Czy na pewno?”. Domyślny fokus dla ryzykownej czynności powinien pozostać na bezpiecznej akcji.

Powiadomienie o sukcesie jest krótkie i nie przejmuje fokusu. Błąd wymagający działania pozostaje dostępny po zniknięciu powiadomienia. Czasowe komunikaty muszą być możliwe do odnalezienia w centrum Operacji, jeśli dotyczą trwałej pracy.

Komunikat błędu: co nie zadziałało, czy dane zostały zapisane, co można zrobić, identyfikator diagnostyczny. Bez tracebacku, tokenów i surowego payloadu. Przykład P: „Nie potwierdzono publikacji oferty. Sprawdzamy wynik po stronie serwisu. Nie zlecaj jej ponownie.” — tylko jeśli aplikacja faktycznie uruchamia takie sprawdzenie.

## 11. Postęp, animacje i wydajność

Znany postęp pokazuje licznik i procent oparty na rzeczywistej pracy. Nieznany używa wskaźnika nieokreślonego. Wieloetapowa Operacja pokazuje etap, nie pozornie precyzyjny procent. Kliknięcie „Anuluj” zmienia stan na „Zażądano anulowania”, dopóki wykonawca nie potwierdzi wyniku.

Proponowane animacje 100–200 ms: łagodne przejścia stanów, bez animowania dużych tabel przy każdym odświeżeniu. Preferencja ograniczenia animacji wyłącza zbędny ruch. Nie opierać informacji wyłącznie na animacji i nie stosować błysków.

Proponowane cele do pomiaru: reakcja wizualna na lokalny przycisk do 100 ms; informacja o trwaniu pracy do 300 ms; brak ciągłego blokowania pętli UI powyżej 50 ms podczas zwykłej interakcji. To cele, nie gwarancje ani wyniki testów. Sprzęt referencyjny i wolumeny danych trzeba ustalić w etapie 5.

Kosztowne I/O i obliczenia poza wątkiem GUI, porcjowanie wyników, ograniczanie lawiny sygnałów, miniatury w cache o limicie pamięci. Nigdy nie używać `sleep` ani synchronicznego żądania HTTP w obsłudze kliknięcia. Strategia zadań i integracji z asyncio jest N.

## 12. Dostępność i DPI

WYMAGANIE: pełna nawigacja klawiaturą, widoczne stany, skalowanie systemowe, technologie wspomagające, ograniczanie ruchu. PROPOZYCJA testów: Tab/Shift+Tab, Enter, Escape, strzałki w listach, przewidywalny powrót fokusu po zamknięciu dialogu. Nie tworzyć pułapek fokusu w panelu ani wymagać myszy do akcji wiersza.

Każda kontrolka ma dostępną nazwę, rolę i stan. Ikona bez tekstu ma nazwę czynności. Informacje błędów są powiązane z polami i sprawdzane z Narratorem Windows; samo ustawienie `accessibleName` nie kończy testu. Wymagany Ctrl+K otwiera wyszukiwanie globalne zgodnie ze wzorcem. Proponowane pozostałe skróty: Ctrl+F do szukania na bieżącej stronie, Ctrl+S do lokalnego zapisu; wymagają kontroli konfliktów.

Macierz wizualna obejmuje 100%, 125%, 150%, 200% skalowania, dwa monitory o różnym DPI, jasny/ciemny/wysoki kontrast, długie etykiety oraz powiększony tekst. Po przeniesieniu okna nie może być uciętych przycisków ani rozmazanych ikon. Używać skalowalnych zasobów ikon; stała wysokość pola nie może przycinać tekstu.

## 13. QFluentWidgets — sprawdzenie i bramka wyboru

Sprawdzono 2026-11-01 źródła pierwotne: [LICENSE gałęzi PySide6](https://raw.githubusercontent.com/zhiyiYo/PyQt-Fluent-Widgets/PySide6/LICENSE), [informacje producenta](https://qfluentwidgets.com/pages/about/), [oferta Pro](https://qfluentwidgets.com/pages/pro/) i [README wariantu PySide6](https://github.com/zhiyiYo/PyQt-Fluent-Widgets/tree/PySide6).

Plik LICENSE wskazuje GNU GPL v3. Producent przedstawia także wariant komercyjny. To nie jest biblioteka na domyślnie liberalnej licencji. Nie wybrano wersji ani modelu dystrybucji aplikacji, więc nie zatwierdzono podstawy jej użycia. Zasady użycia komercyjnego trzeba odnieść do konkretnej umowy; GPL sama w sobie nie jest ogólnym zakazem działalności komercyjnej. Niniejszy zapis jest kontrolą źródeł, nie opinią prawną.

README ostrzega przed jednoczesną instalacją wariantów PyQt/PySide używających tej samej nazwy importu `qfluentwidgets`. Wybór powinien dotyczyć wyłącznie wariantu PySide6. Nie przeprowadzono testu zgodności z żadną przypiętą wersją PySide6 ani audytu zależności przechodnich.

Przed dopuszczeniem biblioteki wymagany pakiet dowodów P: wersja/tag i hash, kopia warunków z datą, zgodność planowanej dystrybucji i modyfikacji, warunki aktualizacji/wsparcia, lista zależności i ich licencji, test motywów/DPI/Narratora, test wydajności tabel, próbna wymiana komponentu i ocena utrzymania. Ceny, zakres licencji komercyjnej i kompatybilność pozostają N.

Alternatywa P: PySide6 Widgets z własną cienką warstwą tokenów i komponentów Fluent. Zachowuje ten sam model aplikacyjny. Nie uruchamiać automatycznego zakupu ani nie dodawać zależności QFluentWidgets przed decyzją.

## 14. Kryteria odbioru strony

Przegląd potwierdza: wspólne tokeny, wszystkie stany danych, brak SQL i reguł biznesowych w GUI, pełną obsługę klawiatury, komunikaty technologii wspomagających, brak ucięć przy DPI, zachowanie formularza po błędzie, prawdziwy postęp i jawny zakres skutków zewnętrznych. Do odbioru dołączyć zrzuty obu motywów i wynik scenariuszy; zrzuty nie zastępują testu interakcji.

## 15. UI-REF-01 — obowiązujący wzorzec wizualny

Użytkownik wskazał obraz „to wygeneruj.png” poleceniem „Program ma wyglądać tak”. Kopia referencyjna jest częścią pakietu:

![UI-REF-01 — docelowy wygląd VexLab](assets/UI_REFERENCE.png)

**WYMAGANIE:** odtworzyć charakter, kompozycję i opcje tego ekranu w natywnej aplikacji PySide6. To nie jest luźna inspiracja i nie wolno zastąpić go standardowym jasnoszarym formularzem Qt ani innym układem dashboardu. Główny wariant odbioru to ciemny interfejs granatowo-grafitowy, nasycony niebieski akcent, subtelne obramowania, kolorowe karty KPI i gęsty, uporządkowany panel zarządzania.

Obraz jest wzorcem wyglądu i widocznego zakresu, nie dowodem działania API ani źródłem danych konfiguracyjnych. Nazwy firm, konta, adres sklepu, produkty, producenci, ceny, liczby, daty, limity i wersje na nim są demonstracyjne. Nie tworzyć na ich podstawie rekordów biznesowych ani twardo wpisanej konfiguracji. Widoczna nazwa „VexLab 5.0” określa wzorzec nagłówka; wersję uruchomionej aplikacji pobierać z metadanych wydania. Nie ogłaszać ukończonego wydania 5.0 na podstawie makiety.

Wymiary widocznego obrazu: 1536 × 1024 piksele. Współczynnik DPI jego środowiska jest nieznany. Poniższe wartości geometrii są przybliżeniem projektowym przy 100% skali, nie pomiarem Qt ani wymogiem sztywnych współrzędnych. Responsywny układ i dostępność mają zachować hierarchię wzorca.

## 16. Geometria i oprawa dashboardu

| Obszar | Przybliżenie wzorca | Reguła implementacyjna |
|---|---|---|
| Górny pasek | Pełna szerokość, wysokość ok. 76 | Logo i marka po lewej, globalne szukanie, stan integracji, ustawienia i profil po prawej |
| Boczne menu | Szerokość ok. 203, od nagłówka do stopki | Własny przewijany obszar; „Zwiń menu” przy dolnej krawędzi |
| Obszar główny | Od x≈219; odstępy 14–16 | Layout Qt, bez absolutnego pozycjonowania |
| Wiersz KPI | Cztery karty o wysokości ok. 120 | Równe szerokości, odstępy 14–16 |
| Pasek akcji | Wysokość ok. 50, pod KPI | Jedna akcja główna split-button oraz cztery akcje wtórne |
| Środkowy rząd | Wysokość ok. 410 | Ostatnie produkty ok. 73%, Ostatnie operacje ok. 27% |
| Dolny rząd | Wysokość ok. 250 | Statystyki ok. 35%, Szybkie akcje ok. 38%, Integracje ok. 27% |
| Pasek stanu | Pełna szerokość, wysokość ok. 40 | Stan pracy, synchronizacja, kolejka; metadane techniczne dyskretne |

Karty i panele mają promienie ok. 10–12, cienką granatową linię i łagodny gradient. Nie tworzyć mocnych czarnych cieni pod każdym elementem. Tło powłoki jest głęboko granatowe; lekki niebieski blask można odtworzyć statycznym gradientem, bez kosztownego rozmywania całego okna. Tekst biały/off-white, drugorzędny szaroniebieski; ikony liniowe Fluent, w kaflach KPI pełne białe na kolorowym tle.

Dodatkowe tokeny P: `nav.selected=#1756A3`, `action.primary=#0078F5`, `chart.allegro=#FF710B`, `chart.prestashop=#F73787`, `status.connected=#19C66A`, `status.pending=#7C8C9F`, `status.failure=#FF5B37`. Karty KPI: niebieska (`#183451`→`#203F65`), zielona (`#154438`→`#225D4B`), pomarańczowo-brązowa (`#573329`→`#684A35`) i fioletowa (`#34274E`→`#463361`). Są to przybliżenia do dostrojenia przy porównaniu, nie zmierzone kolory wzorca.

Przy szerokim oknie zachować układ 4 KPI / tabela+operacje / trzy panele. Przy zwężaniu: KPI 2×2, przyciski zawijane, dolne panele do dwóch kolumn, następnie jednej. Panel Operacji schodzi pod tabelę zamiast ściskać kolumny do nieczytelności. Przy dużym DPI strona może przewijać się pionowo; nie zmniejszać fontu, aby wszystko zmieścić. Górny pasek może przenieść stany integracji do menu, zachowując dostęp do Ctrl+K.

## 17. Dokładna mapa nawigacji

Poniższa kolejność i nazwy są WYMAGANIEM wynikającym ze wzorca. Ikona i aktywne podświetlenie mają być zgodne stylistycznie z obrazem, a liczniki pochodzić z danych.

| Grupa | Pozycje w kolejności | Widok / zakres |
|---|---|---|
| Start | Dashboard | Ekran główny opisany w sekcjach 18–21 |
| PRODUKTY | Produkty; Cenniki; Producenci; Zdjęcia i media; Kreator opisów (AI) | Katalog, dane cenowe, rejestr producentów, zasoby, redakcja opisów |
| OFERTY | Nowe oferty; Szkice; Aktywne oferty; Masowa edycja; Zmiana cen; Szablony układów | Przygotowanie, stany publikacji, operacje zbiorcze, układ prezentacji |
| SPRZEDAŻ | Allegro; PrestaShop; Synchronizacja; Kolejka zadań | Obszary platform, uzgadnianie danych i wykonanie Operacji |
| ANALITYKA | Raporty; Historia operacji; Statystyki | Zestawienia, historia wykonania, wskaźniki |
| NARZĘDZIA | Ustawienia; Pomoc i poradnik | Konfiguracja oraz instrukcje kontekstowe |
| Stopka menu | Zwiń menu | Zmiana szerokości, nie zamknięcie modułu |

Pierwotne 16 bytów pozostaje w zakresie. Wzorzec nie pokazuje wszystkich ich ekranów. Proponowane uzupełnienie bez rozbudowania głównego menu: w „Produkty” zakładki Dostawcy i Podmioty GPSR; w „Ustawienia” Kanały sprzedaży, Konta sprzedażowe oraz Automatyzacje (Reguły i Zdarzenia); w obszarach Allegro/PrestaShop zakładki Oferty, Zamówienia, Klienci, Dokumenty, Przesyłki i Komunikacja (Wątki/Wiadomości). Są to widoki wspólnych modeli filtrowane kontekstem, nie osobne modele danej platformy. Docelowe umiejscowienie zakładek jest P; brak ich w obrazie nie usuwa bytów z modelu.

„Aktywne oferty” pokazuje badge tylko z rzeczywistą, zdefiniowaną liczbą; nie kopiować `12` z makiety. Dashboard jest aktywny na starcie. Po zwinięciu nawigacji zachować ikonę, tooltip, dostępną nazwę i wskaźnik zaznaczenia.

## 18. Górny pasek, KPI i przyciski główne

### 18.1. Nagłówek

Po lewej znak aplikacji w niebieskim stylu geometrycznym, obok „VexLab” i wyróżniona rzeczywista wersja (ADR-018 zastępuje tekst marki na obrazie). Podtytuł ze wzorca: „Sprzedawaj szybciej. Zarządzaj mądrzej.”. Znak należy odtworzyć jako niezależny zasób o dobrej ostrości; obraz referencyjny nie zawiera źródła wektorowego. Nie stosować całego zrzutu jako tła gotowej aplikacji.

W środku wyszukiwarka: „Szukaj produktów, ofert, SKU, EAN...” z lupą i podpowiedzią Ctrl+K. P: wyniki pogrupowane na Produkty i Oferty, identyfikacja SKU/EAN, kontekst konta i przejście do obiektu; bez uruchamiania publikacji. Ochrona przed nadpisaniem wyniku nowszego wyszukiwania i działanie bez sieci dla danych lokalnych.

Po prawej: ogólny stan połączenia, skróty Allegro/PrestaShop, separator, ustawienia, awatar i nazwa użytkownika (wymaganie właściciela, ADR-018). „VexLabs” nie jest domyślną nazwą konta. Ikony platform otrzymują tekstowe etykiety. Zielone „Połączono” wolno pokazać dopiero po rzeczywistym sprawdzeniu; przy jednym połączonym koncie i drugim błędnym pokazać częściowe połączenie i szczegóły, nie fałszywy globalny sukces.

### 18.2. Cztery karty KPI

| Karta | Kolor / ikona | Definicja proponowana | Kliknięcie |
|---|---|---|---|
| Produkty | Niebieski / paczka | Liczba niearchiwalnych Produktów w zakresie dashboardu | Lista Produktów |
| Aktywne oferty | Zielony / metka | Oferty o potwierdzonym aktywnym stanie zewnętrznym, zakres Allegro + PrestaShop | Aktywne oferty z tym samym filtrem |
| Szkice ofert | Pomarańczowy / dokument | Lokalne szkice niepotwierdzone jako opublikowane | Szkice |
| Błędy | Fioletowy / wykrzyknik w kole | Liczba nierozwiązanych problemów wymagających działania, po deduplikacji | Lista problemów z odnośnikami do obiektów |

WYMAGANIE: nazwy, kolejność i forma kart jak na wzorcu — ikona po lewej, nazwa nad dużą liczbą, opis pod spodem, zmiana po prawej. Definicje metryk P wymagają doprecyzowania zakresu/okresu. Spadek liczby błędów może być pozytywny; wzrost liczby Produktów nie zawsze oznacza wynik sprzedażowy. Kierunek i kolor zmiany wynikają z semantyki metryki. Nie kopiować dwuznacznego zapisu `+-40%`; prezentować `−40%` z opisem okresu. Przy braku porównania używać „Brak porównania”, przy mianowniku zero nie wyliczać pozornego procentu.

### 18.3. Pasek działań

| Akcja ze wzorca | Wymagany kierunek działania | Doprecyzowanie P |
|---|---|---|
| Utwórz nowe oferty | Główny niebieski split-button | Kreator: Produkty → konto/platforma → dane → walidacja → szkice; publikacja osobno i świadomie |
| Pobierz z Allegro | Import/uzgodnienie danych z wybranego konta | Wybrać zakres: oferty/produkty; podgląd mapowania i duplikatów; bez automatycznego drugiego katalogu |
| Synchronizuj ceny | Zlecenie uzgodnienia cen | Kierunek, źródło i zakres jawne; podgląd przed zmianą; kontrola konfliktu |
| Masowa edycja | Przejście do zbiorczej zmiany | Zaznaczone obiekty lub filtr, lista pól, podgląd różnic i wynik per obiekt |
| Kreator układu ofert | Otwiera edytor układu | Sekcje, media i powiązania pól, podgląd platformy, zapis wersji szablonu |

Strzałka split-button otwiera menu wariantów tworzenia; jego pozycje są P, np. z zaznaczenia i z importu. Nie ustalać ich jako odczytanych z obrazu. Operacje zewnętrzne są śledzone w kolejce, a nie wykonywane synchronicznie w obsłudze kliknięcia.

## 19. Panel „Ostatnie produkty”

WYMAGANIE: nagłówek, rząd filtrów producenta, lokalne szukanie, przycisk filtrów, przełączniki kafle/lista, tabela z miniaturami i akcjami. Kolejność filtrów: Wszystkie, dynamiczne nazwy producentów, Więcej. Widoczne EVOTECH/AGV/Alpinestars/MIVV/ARROW są przykładowymi danymi, nie stałym menu. „Więcej” otwiera wybór pozostałych z lokalnego rejestru.

| Kolumna | Widok i znaczenie |
|---|---|
| Checkbox | Zaznaczenie wiersza i nagłówkowe zaznaczenie zakresu |
| Zdjęcie | Mała miniatura na jasnym tle, placeholder bez pliku; zachowane proporcje |
| Nazwa produktu | Czytelny tekst, otwarcie szczegółów |
| SKU | Lokalny symbol według zatwierdzonego modelu, nie wymuszone ID |
| Producent | Nazwa z rejestru Producentów |
| Cena | Kwota i waluta z jawnie wybranego źródła/cennika; brak ceny to „—” |
| Stan | Ilość z jednostką i określonym źródłem dostępności; brak danych to „—” |
| Allegro | Status powiązanych ofert w kontekście wybranych kont |
| PrestaShop | Status powiązanych ofert w kontekście wybranych sklepów |
| Akcje | Edytuj oraz menu „…” dostępne także klawiaturą |

P: „ostatnie” oznacza sortowanie po czasie lokalnej modyfikacji malejąco ze stabilnym ID jako dogrywką; nie zmieniać tego między odświeżeniami bez informacji. Kolumna Cena nie ma cicho wybierać najtańszej z wielu Ofert. Kolumna Stan nie oznacza wdrożonego magazynu. Dokładny właściciel ceny i dostępności jest rozstrzygany w modelu.

Wskaźniki platform: zielony aktywne/uzgodnione, szary brak aktywnej publikacji lub brak powiązania według jawnego opisu, pomarańczowy oczekuje/problem przejściowy, czerwony błąd. Przy wielu kontach lub mieszanych stanach tooltip i dostępny tekst pokazują podział; pojedyncza zielona kropka nie może udawać, że wszystkie oferty są aktywne. Brak połączenia jest stanem nieznanym, nie „nieaktywna oferta”.

Niski stan może być czerwony, ale próg nie wynika z obrazka (`3` i `5` są tylko przykładami). P: próg konfigurowany; do ustalenia brak/mały/normalny, bez zakodowania stałej 5. Przełącznik kafelków zmienia prezentację tego samego zapytania, zachowując filtry i zaznaczenie. Cache miniatur ma ograniczenie pamięci i błędy pojedynczego pliku nie blokują tabeli.

## 20. „Ostatnie operacje”, kolejka i pasek stanu

Panel po prawej pokazuje czas, ikonę wyniku, nazwę czynności, podsumowanie zakresu i platformę. Link „Zobacz wszystkie” otwiera Historię operacji z zachowaniem kontekstu. Widoczne przykłady obejmują aktualizację cen, publikację ofert, synchronizację, błąd importu, pobranie ofert, utworzenie szkiców, odświeżenie galerii i zakończenie kolejki.

P: wiersze są projekcją Operacji i jej wyniku, nie swobodnymi tekstami logu. Kliknięcie pokazuje szczegóły: czas rozpoczęcia/końca, konto, źródło, liczba udanych/pominiętych/błędnych obiektów, bezpieczny kod błędu, próby i dostępne kroki. Stan „częściowo zakończona” jest widoczny; sukces części rekordów nie daje pełnego zielonego sukcesu.

Kolejka zadań prezentuje oczekujące, wykonywane, wymagające uzgodnienia, zakończone i błędne Operacje. Pauza, wznowienie, ponowienie i anulowanie są P zależnymi od możliwości danego typu zadania. Ponowienie publikacji po timeout najpierw uzgadnia wynik z platformą. Historia nie znika przy restarcie, jeśli wykonanie ma trwały charakter.

Pasek dolny: stan gotowości po lewej; czas ostatniej zakończonej synchronizacji i zakres; liczba zadań w kolejce; dyskretne metadane aplikacji. Nie kopiować daty z makiety. Python, SQLite i numery integracji wyświetlać z rzeczywistych metadanych, ewentualnie w „Informacje o aplikacji”, jeśli miejsce jest ograniczone. Napisy Python 3.10.12, PrestaShop 1.7/8.x, limit 2 req/s oraz VexLabs © 2026 nie są decyzjami o wersjach, limitach ani właścicielu praw.

## 21. Dolne panele: statystyki, szybkie akcje i integracje

### 21.1. Statystyki sprzedaży

WYMAGANIE: wykres liniowy Allegro i PrestaShop z punktami, legenda pomarańczowa/różowa, wybór okresu (widoczne „Ostatnie 30 dni”), osie i tooltip dla daty z wartościami obu serii. Zachować kompaktowy charakter panelu.

N: co mierzy oś Y — z obrazu nie wynika, czy to liczba zamówień, sztuk czy kwota. P: domyślnie liczba Zamówień w określonym statusie i dacie źródłowej; po decyzji wyraźnie nazwać metrykę, jednostkę, zasady anulowań i strefę. Dla kwot wymagane rozdzielenie walut. Tooltip na obrazku jest przykładem, nie obowiązkiem stałego pokazania daty. Interakcja musi działać klawiaturą, a równoległa tabela danych zapewniać dostęp bez rozpoznawania koloru. Pusta baza pokazuje brak danych, nie gotowy wykres przykładowy.

### 21.2. Szybkie akcje

WYMAGANIE: sześć kafli w układzie dwóch kolumn i trzech wierszy, ikona po lewej, tytuł i krótki opis:

| Kafel | Zakres funkcji | Warunek |
|---|---|---|
| Import z cennika | Wczytanie danych i przygotowanie ofert | Podgląd, mapowanie kolumn, walidacja i raport; formaty P |
| Edycja masowa | Zmiana cen, dostępności i sekcji | Zdefiniowane źródła pól; podgląd i wynik per obiekt |
| AI – opisy produktów | Generowanie propozycji opisów | Świadomy wybór danych i akceptacja treści; bez autopublikacji |
| Kopiuj układ ofert | Zastosowanie wybranego układu do wielu ofert | Kopiuje układ, nie cudze identyfikatory, ceny i konto |
| Kreator szablonów | Tworzenie i edycja układów | Wspólny edytor z Kreatorem układu ofert |
| Sprawdź błędy | Kontrola danych przed publikacją | Lista problemów z obiektem, polem i sugerowaną poprawą |

P: „Masowa edycja” na pasku i „Edycja masowa” na kaflu prowadzą do tego samego przypadku użycia; „Kreator układu ofert” i „Kreator szablonów” to dwa wejścia do wspólnego modułu. Nie implementować dwóch niezależnych edytorów.

### 21.3. Integracje

WYMAGANIE: panel z linkiem „Zarządzaj” i dwoma kartami Allegro oraz PrestaShop. Karta Allegro pokazuje stan, konto, liczbę ofert i informację o limicie; PrestaShop pokazuje stan, sklep, liczbę Produktów i wersję sklepu/integracji opisaną jednoznacznie. Logotypy wymagają właściwych zasobów i sprawdzenia warunków użycia przed dystrybucją.

P: gdy jest wiele kont, karta pokazuje wybrany kontekst lub agregat z możliwością rozwinięcia. Nowa instalacja: „Nie skonfigurowano” i „Połącz konto/sklep”; poświadczenia przez bezpieczny formularz. Połączenie nie powstaje z odczytania nazwy konta na screenie. Limit wynika z rzeczywistej polityki konektora, nie z napisu `2 req/s`.

## 22. Zakres nowych opcji i granice interpretacji

WYMAGANIE użytkownika obejmuje dostępność opcji widocznych na ekranie: Cenniki, media, AI, edycja masowa, zmiana i synchronizacja cen, szablony/układy, import, kolejka, walidacja błędów i analityka. Oznaczenie szczegółowej semantyki jako P nie oznacza usunięcia tych funkcji z planu. Sposób działania trzeba dopracować przed implementacją; dodatkowe kliknięcia, formaty i automaty nie są widoczne na obrazie.

Nie przyjmować, że na podstawie samej tabeli ustalono magazyn, rezerwacje, właściciela ceny, podatki, model Cennika jako agregatu lub dostawcę AI. Nie dodawać po cichu nowych głównych bytów do pierwotnych 16. Rozszerzenia koncepcyjne są w DOMAIN_MODEL, a decyzje w ADR_INDEX.

Dla niewdrożonej opcji w przyroście developerskim wolno pokazać jawną informację „W przygotowaniu”; nie wolno wyświetlać fikcyjnego sukcesu. Wydanie deklarujące pełną zgodność z tym ekranem musi mieć wszystkie opisane wejścia funkcjonalne, a nie tylko podobne przyciski.

## 23. Odbiór zgodności z UI-REF-01

1. Porównać referencję i zrzut aplikacji przy 1536×1024 i znanej skali, z syntetycznym zbiorem danych wyłącznie w środowisku testowym. Zachować geometrię, kolejność paneli, cztery KPI, pięć przycisków, tabelę, operacje, trzy panele dolne i pasek stanu.
2. Sprawdzić gęstość, granatowe tła, niebieski akcent, kolorystykę KPI, miniatury, ikony, promienie, odstępy i czytelność. Nie wymagać identycznych produktów, wartości i nazw kont; porównywać strukturę i styl.
3. Sprawdzić każdą pozycję menu i kafel, wspólne punkty wejścia, Ctrl+K, filtry, sortowanie, zaznaczenie, kafle/listę, edycję i szczegóły operacji.
4. Powtórzyć na pustej bazie: zera lub brak metryki, brak wykresu demonstracyjnego, brak producentów i sklepów ze wzorca, brak zielonego „Połączono” bez połączenia.
5. Sprawdzić częściowe połączenie, brak sieci, nieznany wynik, błędny import, częściowy sukces i wiele kont. Żaden stan nie może wprowadzać w błąd.
6. Sprawdzić skalowanie 100/125/150/200%, zwężone okno, oba motywy, wysoki kontrast, Narrator i klawiaturę. Jasny motyw zachowuje te same komponenty i hierarchię, mimo że referencja pokazuje ciemny.
7. Raport odbioru zawiera porównanie wizualne, listę różnic z uzasadnieniem oraz wyniki interakcji. Dostępność może uzasadnić korektę kontrastu lub wielkości; nie uzasadnia dowolnej zamiany projektu na inny dashboard.

## 24. Korekta nazwy i użytkownika — ADR-018

Wymaganie z 2026-11-02: program nazywa się **VexLab**. W nagłówku obszar
profilu pokazuje **nazwę użytkownika**, bez stałej nazwy konta ze screena.
Źródło nazwy i mechanizm logowania nie są jeszcze ustalone. Konta sprzedażowe
pozostają odrębnymi bytami. Oryginalny PNG pozostaje wzorcem układu i opcji;
nowe polecenie zastępuje wyłącznie tekst marki i tożsamości użytkownika.

## 25. Stan implementacji powłoki 0.2

Wdrożono pierwszą natywną powłokę według układu UI-REF-01, z lokalnym katalogiem,
ciemnym/jasnym/systemowym motywem, menu, Ctrl+K i nazwą użytkownika systemu.
Obowiązują wspólne tokeny i własne ikony. Obecnie wyszukujemy tylko Produkty
po nazwie/SKU; Oferty i EAN nie mają jeszcze zaimplementowanego modelu.
KPI Produktów jest rzeczywistym odczytem; pozostałe nie udają danych.
Brakuje galerii/miniatur, danych producenta, cen, stanu, historii, wykresu
oraz konektorów. Zrzuty i różnice są w raporcie przyrostu. Nie uznajemy
samej powłoki i testów offscreen za pełny odbiór wizualny, DPI lub Narratora.

## 26. Rejestr producentów 0.3

Pozycja Producenci otwiera rzeczywisty rejestr z dodaniem, edycją nazwy,
przełącznikiem aktywności i filtrem. Formularz Produktu zawiera opcjonalny
wybór pojedynczego producenta; kolumna Producent ma rzeczywisty odczyt.
Zmiana nazwy jest widoczna po odświeżeniu, a dezaktywacja nie ukrywa wcześniejszych
przypisań. Pozostałe niewdrożone opcje zachowują jawne oznaczenia.

## Przyrost 0.4 — dostępne akcje katalogu

Dashboard i Produkty współdzielą filtr producenta (wszyscy, brak lub konkretny,
także nieaktywny). Wyczyść filtry usuwa także frazę wyszukiwania. Enter otwiera
szczegóły z pełnym opisem, dwuklik zachowuje edycję. Produkty udostępniają
eksport widocznych wyników do CSV; pusty lub błędny odczyt blokuje eksport.
Akcje zawijają się na węższym oknie. Pełny odbiór Windows/DPI pozostaje otwarty.

## Przyrost 0.5 — import

Cenniki otwierają działający lokalny import produktów (bez cen), z zakładkami
Nowy import / Do poprawy. Te same wejścia: Produkty i formularz dodawania
oraz skrót Import z cennika. Nagłówki/kolumny wybierane jawnie, pominięte
kolumny widoczne. Checkboxy sterują dodaniem albo odłożeniem; nic nie zapisuje
się przed zatwierdzeniem. Błędy zachowują plan lub formularz. Nowe kontrolki
korzystają ze wspólnych tokenów motywów. Zrzuty import-dark/light pochodzą
z Linux/offscreen; Windows, DPI i Narrator nadal wymagają odbioru.

## Przyrost 0.6 — zaznaczanie, ceny i źródłowe zdjęcia

Rozszerzono istniejące Produkty o licznik wyboru, Zaznacz wszystkie wyniki,
Odznacz, masową zmianę producenta/opisu i usuwanie z potwierdzeniem zakresu.
Czyszczenie dotyczy migawki, nie rozszerza się po zmianie filtra.
Tabela i szczegóły pokazują cenę sugerowaną z walutą/netto-brutto; źródło
w podglądzie/tooltipie. Cenniki mają osobny podgląd uzupełniania brakujących
cen istniejących Produktów. Dane ceny nie są fikcyjną aktywną ceną Oferty.

W formularzu pojedynczego Produktu opcjonalny URL źródła, pobranie po SKU,
tytuł/URL karty oraz jawne checkboxy zdjęć. Pobranie nie zapisuje, brak
wyboru zachowuje poprzednie zdjęcia, nowy wybór je zastępuje z kopią.
Zapisane pierwsze miniatury w tabeli i szczegółach. Czysta instalacja bez źródeł.
W obu motywach i małym oknie korzystamy z przewijania istniejących stron.
Nie deklarujemy pełnego odbioru Windows, DPI, Narratora ani UI-REF-01.


## Aktualizacja marki — jawne polecenie właściciela 2026-11-03

Właściciel dostarczył logo VexLabs i wymaga przezroczystego tła oraz palety
zgodnej z grafiką. To polecenie zastępuje wcześniejsze szczegółowe kolory
niebieskiego akcentu; kompozycja, kolejność i zakres opcji UI-REF-01 nadal
obowiązują. Nie zmieniać referencyjnego pliku PNG.

0.10: tło ciemne #0C1420, panel #101E2B, turkus zaznaczenia #145E6B,
złoto głównej akcji #D9AF59 z ciemnym tekstem #12202B, fiolet #3C2858.
W jasnym motywie neutralne tło #F5F3EE, ten sam turkus/złoto dla akcji.
Kolory są tokenami Design Systemu; nie danymi producenta/oferty.
PNG logo ma kanał alfa, używany w nagłówku i ikonie okna. Nazwa programu
pozostaje VexLab, dostarczony znak zawiera napis VexLabs.
Pełny odbiór kontrastu/DPI/Narrator i audyt 1.0 pozostają do wykonania.


## Gotowa paczka — wymaganie użyteczności 0.10.1

Domyślny przebieg: wybierz gotowy ZIP → automatyczny podgląd → dodaj nowe
produkty do katalogu. Mapowanie kluczy JSON nie należy do codziennej pracy
użytkownika; profil jest częścią danych ZIP, edytor schowany w konfiguracji
zaawansowanej. Przy kilku profilach pytamy o profil, bez prezentowania
całego formularza technicznego. Nie odgadywać układu producenta w kodzie.


## Modernizacja 0.11 — 2026-11-04

Polecenie właściciela: nowoczesny wygląd z zachowaniem układu. Nadal
obowiązuje kompozycja UI-REF-01, kolejność menu, panele i paleta logo.
Ujednolicony Qt Fusion: płaskie kontrolki, SVG strzałek i checkboxów,
subtelne obramowania, spójne promienie 8–14 px, fonty systemowe i stany
interakcji. Wyraźny fokus, złota główna akcja z ciemnym tekstem,
turkusowa selekcja i aktywny element menu z akcentem. Bez nowej biblioteki UI.

Profile układów są zapamiętywane. Główny przebieg bez technicznych pól;
edytor otwierany tylko jawnie jako osobne okno zaawansowane. Brak rozpoznania
ma jasny następny krok, kilka dopasowań — krótki wybór. Nie zgadywać układu.
Wymagane kolory cen kanałów opisuje ADR-039; nie kolorować braku danych
lub niewdrożonej integracji jako dobrego wyniku. Audyt 1.0 nadal otwarty.

## Przyrost 0.12 — Szkice

Osobny obszar pracy, bez powielania strony Produkty/Nowe oferty.
Wyszukiwanie SKU/tytułu, lista lokalnych szkiców, podgląd (także Enter),
edycja tytułu/HTML i potwierdzone usuwanie. Pusta instalacja nie ma wpisów.
Stan „Szkic lokalny” jasno odróżniony od przyszłej wysyłki do szkiców
Allegro. Nie dodano przycisku udającego wysłanie lub połączenie.
Układ menu i paleta logo zachowane. Zrzuty szkiców w docs/screenshots.


## Przyrost 0.13 — edytor wizualny opisu

W oknie szkicu brak pola wymagającego znajomości HTML. Lista sekcji z
przeciąganiem oraz przyciskami góra/dół, edycja sformatowanego tekstu i
adresów zdjęć, źródłowa galeria, podgląd. Zapisz/Anuluj po polsku.
Błędy widoczne w otwartym oknie bez utraty wpisanej treści.
QTextEdit i QListWidget objęte wspólnymi motywami; układ menu zachowany.


## Poprawka 0.13.1 — wybór i usuwanie szkiców

Własny pasek pod tabelą: zaznacz wszystkie wyniki, odznacz, usuń zaznaczone,
usuń wszystkie wyniki. Licznik wyboru i Ctrl/Shift/Ctrl+A. Usunięcie z
liczbą i zakresem w potwierdzeniu, domyślnie Nie. Zmiana filtra usuwa
stare zaznaczenie. Podgląd/edycja wymagają jednego wybranego szkicu.
Nie dodano usuwania Produktów do tego widoku. Menu i układ aplikacji zachowane.


## Przyrost 0.14 — polecenie Windows 11, 2026-11-05

Właściciel ponownie wymaga nowoczesnego wyglądu inspirowanego Windows 11,
z zachowaniem wszystkich opcji i kompozycji. Wdrożono spójną paletę Qt
oraz QSS: płaskie menu, delikatne tła i obramowania, zaokrąglenia 7–12 px,
gradienty kart i przycisków, Segoe UI Variable z zamiennikami, podkreślenie
fokusu pól i czytelne stany. Układ, kolejność menu, logo i funkcje zachowane.

Kolory ciemne: okno #121923, karta #1C2533, tekst #EDF2FA, opis #AEBBD0.
Kolory jasne: okno #F1F4F9, karta #FFFFFF, tekst #17263A, opis #52637C.
Złoty akcent ciemny #E0B967, jasny #AC7D29; zaznaczenie turkusowe.
Wszystkie tokeny w gui/design_system.py, bez osobnych palet stron.
Nie dodano animacji lub rozmycia obciążających tabele i operacje masowe.


## Poprawka 0.14.1 — kolorowe symbole

Menu używa odrębnych symboli i kolorów dla funkcji, w paletach jasnej i
ciemnej. Allegro ma pomarańczowy monogram, PrestaShop różowy znak.
Ikony 20 px, nazwy i kolejność menu zachowane. To tylko prezentacja,
bez oznaczania nowych funkcji jako wdrożonych. Źródła/licencje w zasobach.


## Przyrost 0.15 — akcje Produktów

Na jawne polecenie właściciela wielorzędowe przyciski zastępuje krótki
pasek Dodaj/Importuj/Odśwież/Więcej akcji. Menu rozwijane i kontekstowe
współdzielą akcje i stany dostępności. PPM wybiera kliknięty wiersz, ale
zachowuje już zaznaczoną grupę. Puste miejsce bez celów do edycji/usunięcia
zaznaczenia. Shift+F10/Menu dla klawiatury. Potwierdzenia i kopie zachowane.
Boczne menu, kolory, logo i pozostała kompozycja nie są przebudowywane.


## Poprawka 0.15.1 — krótkie etykiety

Menu Produktów używa krótkich czasowników i nazw: Szczegóły, Edytuj,
Galeria, Masowa edycja, Importuj, Do poprawy, Eksportuj CSV. Usuwanie
zaznaczonych i wszystkich wyników nadal osobnymi akcjami, z dymkami
wyjaśniającymi zakres. Bez zmiany skrótów, kolejności i operacji.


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


Przyrost 0.18 (ADR-045), polecenie właściciela 2026-11-06: opcjonalny
EAN-8/EAN-13 w mapowaniu i zapisanym cenniku, Do poprawy, formularzu
Produktu, szczegółach i eksporcie CSV. Tekst, zachowane zera, kontrola
cyfry kontrolnej, bez generowania i unikalności EAN; SKU nadal kluczem.
Schemat 10 z kopią, zachować migracje 1–9. Brak EAN jest poprawny.
Przyszły odczyt katalogu z Subiekta i rozdzielenie ZIP pozostają osobnym
etapem bez zapisów w Subiekcie. Raport docs/PRZYROST_0_18.md.

Przyrost 0.18: zachować kolejność widocznych kolumn pozycji cennika:
Stan, Nazwa, SKU, opcjonalny EAN, Cennik, Bazowa, Różnica. Kliknięcie stanu
Do poprawy otwiera czytelny powód bez zapisu. Nowy dokument nie oznacza
archiwum. Dashboard ma Edytuj dla własnej listy szybkich akcji. Seryjne
zdjęcia mają dialog z konfiguracją, postępem, zatrzymaniem i raportem;
żaden zapis/odczyt sieci nie blokuje głównego wątku Qt.

Przyrost 0.19: panel rozpoznawania cennika ma wybór profilu, menu Profil
(zapamiętanie/usunięcie) i Ustawienia importu. Producent pozostaje widoczny
po zwinięciu kolumn; podsumowanie wskazuje walutę/netto-brutto. Surowa próbka
razem z mapowaniem jest w ustawieniach; główny widok pokazuje wynikowy podgląd.
Rozpoznanie nie zapisuje danych biznesowych; odczyt i zapis profili w tle.

Przyrost 0.20: Nowe oferty ZIP nie pokazuje akcji zakładania Produktów,
sprawdzania katalogu ani producenta nowych kartotek. Główną akcją jest zapis
lokalnych szkiców z podsumowaniem liczby ofert/błędów i kopią. Podpowiedź
stanu szkicu rozróżnia samodzielny szkic od zachowanego dawnego powiązania.
Układ głównego menu i wizualny edytor pozostają zachowane.

Poprawka 0.20.1 zastępuje statyczne nagłówki grup bocznej nawigacji belkami
ze strzałką i stanem rozwinięcia. Można otworzyć kilka grup. Dashboard jest
osobno. Kliknięcie belki nie nawiguje. Pozycje zachowują kolejność i ikony.
Nawigacja ze skrótu odsłania aktywną grupę; stan ręcznych rozwinięć zapamiętywany.
Klawiatura Tab/Spacja i nazwy dostępności wymagane. W globalnym trybie ikon
wszystkie zakładki dostępne, po rozszerzeniu powrót do wcześniejszego układu grup.

0.20.1: w Szczegółach paczki Układ sekcji pokazuje obrazy, a Dane i zdjęcia
ma galerię. Odczyt asynchroniczny, placeholder i czytelny błąd. Bez pobierania
zasobów przez HTML; jawne obrazy z sekcji i galerii przechodzą port podglądu.
Zachować kolejność tekst/zdjęcie i proporcje obrazu, wyświetlać cały tekst.

0.20.2: belki Produkty turkusowe, Oferty fioletowe, Sprzedaż złota,
Analityka niebieska, Narzędzia lawendowe. Ciemne i pastelowe warianty według
motywu, czytelny tekst i odrębny hover/pressed/checked/focus. Promień belek
13 px, zakładek i przycisku zwijania 12 px. Pozostały układ zachowany.

0.20.3: kolor zwiniętych belek jest subtelniejszy niż rozwiniętych; ciche
obramowania, większa przerwa po rozwiniętej grupie. Wspólne marginesy
Dashboardu i belek. Belki i zakładki mieszczą się w viewporcie nawigacji
również z pionowym paskiem przewijania. Bez poziomego przesuwania; zachować
podpowiedzi, kolejność i zachowanie kompaktowego trybu ikon.

0.20.4: systemowy pasek tytułu Windows otrzymuje motyw z tych samych
tokenów co nagłówek (ciemny #17202D / jasny #EAF0F7, tekst odpowiednio
#EDF2FA / #17263A). Natywne kolory DWM dostępne na Windows 11; Windows 10
korzysta z wariantu jasnego/ciemnego systemu. Nie zastępować systemowej
ramki oknem bez obramowania. Zmiana motywu obejmuje otwarte okna i dialogi.

0.21: kolumna Zdjęcie w tabelach katalogu wczytuje miniatury widocznych
wierszy w tle. Sortowanie i selekcja nie uruchamiają pełnego odczytu obrazów.
Błąd miniatury nie blokuje tabeli, wyjaśnienie w podpowiedzi; Odśwież ponawia
odczyt. Szczegóły pokazują tekst natychmiast, zdjęcie po odczycie w tle.
Cache w pamięci jest ograniczony i czyszczony przy odświeżeniu katalogu.

0.22: pod tabelami katalogu pasek Poprzednia / licznik zakresu / liczba
wierszy / Następna. Widoki dzielą filtr, sortowanie i stronę, ale zachowują
niezależny wybór. Licznik zaznaczeń obejmuje również inne strony. Ctrl+A
wybiera wszystkie wyniki filtra, Odznacz/Escape czyści cały wybór widoku.
Zwykłe kliknięcie lub PPM poza grupą rozpoczyna nowy wybór; Ctrl/Shift
pozwala go rozszerzać. Filtr resetuje stronę i wybór. Podczas odczytu
nie udostępniać destrukcyjnych akcji na nieaktualnym zakresie.

0.23: Cenniki używają tego samego paska stron 100/250/500 co katalog.
Filtr SKU/nazwy i status obejmuje cały dokument. Wybór obejmuje także inne
strony, licznik pokazuje pełny zakres; Ctrl+A i menu wybierają wszystkie
wyniki filtra. Nowy filtr czyści wybór i wraca na początek. PPM w grupie
zachowuje zakres, poza nią rozpoczyna nowy wybór. Wyjaśnienie Do poprawy
wymienia duplikaty również spoza bieżącej strony.


Przyrost 0.24 (2026-11-07): port OdczytKatalogu i serwis przeglądania
wydzielone od lokalnych komend. Ustawienia → Subiekt GT — przygotowanie
połączenia → Sprawdź środowisko / Kopiuj raport: ręczny odczyt lokalnych
metadanych Windows w tle. Nie testuje serwera, Sfery ani licencji.
Brak konektora GT, migracji i nowych zależności. Licencja Sfery nieustalona.
ADR-052 i docs/PRZYROST_0_24.md. Zachować dotychczasową edycję lokalną;
przyszłe źródło GT wymaga zewnętrznej tożsamości i blokady komend zapisu.


Przyrost 0.25: Sprzedaż → Allegro ma formularz Device Flow, osobny wybór
produkcja/Sandbox, jawne otwarcie zgody w przeglądarce, anulowanie, login
potwierdzony przez /me i tabelę zdalnych szkiców po 50 rekordów. Brak edycji
zdalnej na tym etapie. Nagłówek i Dashboard śledzą stan sesji; pola sekretu
maskowane i czyszczone po rozpoczęciu. Szczegóły docs/PRZYROST_0_25.md.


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


Poprawka 0.31.1 — właściciel zaakceptował spokojniejszą nawigację: jednolite granatowe nagłówki, bez kolorowych ramek; subtelne kolorowe strzałki, niebieska aktywna zakładka i mniejsze odstępy. Zastępuje kolorowe tła grup z 0.30.7; paleta KPI bez zmian. Szczegóły docs/POPRAWKA_0_31_1.md.


Przyrost 0.32: karta Integracje z dwiema kartami kanałów, logotypami i Zarządzaj oraz górny pasek z kanałami, statusem, ustawieniami i profilem według nowej referencji właściciela. Tylko potwierdzone dane sesji; brakujące liczniki/limit/wersja oznaczone —, PrestaShop nadal w przygotowaniu. [Opis](docs/PRZYROST_0_32.md).


Przyrost 0.33: ekran Allegro według referencji 2026-11-09 — nagłówek, KPI, zakładki, filtry, tabela i panel szczegółów. Odczyt INACTIVE działa; pozostałe stany, metryki i polecenia zapisu są jawnie niedostępne, bez danych demo. [Opis](docs/PRZYROST_0_33.md), [ADR-056](docs/adr/ADR-056-przestrzen-allegro.md).


Przyrost 0.34 — właściciel 2026-11-09: płaskie, kompaktowe przyciski w całym programie według wzoru, cienka ramka i promień 6 px. Nowy biało-srebrny znak VEX w nagłówku i ikonie programu zastępuje herb; nazwa VexLab bez zmian. Dane i działania bez zmian. [Opis](docs/PRZYROST_0_34.md).

## Nowa referencja Dashboardu — 2026-11-09, 0.35

Prompt i nowy screen właściciela zastępują dawny układ głównego Dashboardu:
siedem KPI w jednym rzędzie przy 1536×1024, sprzedaż + statusy integracji,
alerty + ranking + zamówienia + kolejka, następnie magazyn + aktywność + AI
oraz kolorowy pasek akcji. Zachować istniejącą powłokę, globalną wyszukiwarkę,
logo VEX i płaskie kontrolki. Mniejsze okna: układ pionowy, bez poziomego
przesuwania strony. Dane nieznane nie są demonstracyjnymi metrykami.
KafelekKPI ma dodatkowy wariant kompaktowy: 105 px, pole ikony 40 px,
granatowe tło i subtelna kolorowa poświata, z jasnym odpowiednikiem motywu.
Konfigurator ukrywa sekcje i zapisuje kolejność; profile planowane osobno.

## Allegro 0.36 — działające zakładki stanów

Zachowany ekran Allegro z 0.33. Wszystkie / Aktywne / Szkice / Aktywowanie /
Zakończone przełączają rzeczywisty filtr odczytu, stronę i zaznaczenie.
Przy węższym oknie zakładki zajmują kilka rzędów; panel szczegółów znika
zgodnie z dotychczasowym progiem. Stan w tabeli i podglądzie pochodzi z API,
z kolorowym oznaczeniem; status nie wynika z nazwy otwartej zakładki.
KPI ACTIVE/INACTIVE wymagają potwierdzonego odczytu całego wyniku.
Niewdrożone Ukryte/Błędy i operacje zapisu nadal niedostępne.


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

## ZIP → Allegro 0.40

Nowe oferty → Oferty z paczki → Przygotuj szkice w Allegro otwiera osobny
plan z jawnym kontem/środowiskiem, cenami brutto, parametrami i raportem.
Nie zastępować nazwy „szkic” nazwą „publikacja”. Tworzenie wymaga potwierdzenia
z domyślnym Nie. Sieć w tle, widoczny postęp, zatrzymanie po bieżącym żądaniu.
Tabela pokazuje pełny wynik, a szczegóły i CSV zawierają przyczynę odrzucenia
lub nieznanego wyniku. Oba motywy korzystają z istniejącego Design Systemu.


## 0.75 — aktualizacja wizualna na polecenie właściciela

Wygląd określa teraz [ADR-098](docs/adr/ADR-098-premium-system-wizualny.md)
i [opis przyrostu](docs/PRZYROST_0_75.md): Geist, JetBrains Mono, warstwowe
powierzchnie #070B14/#0C1220/#121A2B, główne akcje #3B82F6, mniej ramek.
Starsze rozdziały nadal opisują zachowany układ i funkcje; ich paleta i fonty
są zastąpione powyższym poleceniem. Oryginalny obraz referencyjny nie jest edytowany.
