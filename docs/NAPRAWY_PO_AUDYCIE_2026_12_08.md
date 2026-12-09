# Naprawy po pogłębionym audycie — 2026-12-08

Status: poprawki włączone do zbiorczego wydania 0.103.4 na kolejne polecenie właściciela „poproszę paczkę”. Wydane wcześniej 0.103.3 jest wersją opisaną w audycie.

## Zakres i granice

Naprawiono sześć potwierdzonych problemów B1–B6 z `AUDYT_POPRAWNOSCI_I_UPORZADKOWANIA_2026_12_08.md`. Bez migracji katalogu 13, GPSR 1 i powiązań 1. Bez zewnętrznych zapisów do Allegro, zmiany polityki cen, wysyłania wiadomości ani nowych zależności.

Ryzyka R1–R3 i większy podział rozrośniętych ekranów są osobnymi etapami. Nie są przedstawiane jako zakończone przez tę poprawkę.

## B1 — odłączenia respektowane we wszystkich widokach

Właścicielem pominięć jest teraz `PowiazZamowienieRozmowy`, wspólne dla skrzynki i kart. Wyłączenia mają zakres konta, środowiska, wątku i rozmówcy. Ręczne odłączenie pozostaje skuteczne po powrocie do skrzynki i ponownym otwarciu karty. Jawne ponowne powiązanie usuwa wyłączenie.

Blokada instancji obejmuje końcowy zapis automatycznych relacji oraz ręczne odłączenie/powiązanie. Odczyty sieciowe są poza blokadą. Jeśli użytkownik odłączy zamówienie podczas trwającego odczytu, końcowy zapis tego odczytu uwzględnia najnowszą decyzję.

Wyłączenia są pamiętane w bieżącym uruchomieniu programu, niezależnie od widoku. Nie dodano trwałych wyłączeń w SQLite: po ponownym uruchomieniu automatyczne dopasowanie nadal może odtworzyć relację. Trwałość relacji pozostaje dotychczasowa; trwałe wyłączenie automatycznego wiązania wymaga oddzielnie ustalonej zmiany modelu/magazynu. Ta granica była wskazana w audycie i nie jest ukrywana jako pełna trwałość odłączenia po restarcie.

Testy: `tests/gui/test_naprawy_powiazan.py`, `tests/integration/test_pominiecia_powiazan.py`. Obejmują także konkurujący odczyt i odłączenie oraz izolację innego konta.

## B2 — sprzątanie nie zmienia wyniku zapisu

Dodano mały helper `adaptery/pliki_tymczasowe.py`. Awaria sprzątania nie zastępuje głównego błędu i nie ujawnia treści danych w ostrzeżeniu. Po skutecznym `os.replace` plik tymczasowy jest oznaczany jako zużyty i nie jest ponownie usuwany.

Wzorzec zastosowano w szablonach ofert, rejestrze tworzenia, magazynie PrestaShop i profilach cenników. Nie zmieniono rezerwacji `xb`, semantyki komend ani kolejności flush/fsync/zamiany. Nie ujednolicano operacji o różnych zasadach nadpisywania.

Testy: `tests/integration/test_sprzatanie_zapisu.py` — awaria zamiany i sprzątania zachowuje stary plik oraz `BladTechniczny`; sukces zamiany nie zgłasza fałszywego błędu sprzątania.

## B3 — dostawa reaguje na rzeczywistą przestrzeń rodzica

Karta obserwuje zmianę rozmiaru i żądania ponownego ułożenia jej kolumny. Aktualizacja jest odroczona przez Qt i nie ustawia ponownie identycznej wysokości. Pozostawiono wygląd, progi kolumn i dostęp do pełnego tekstu.

Test `tests/gui/test_geometria_po_audycie.py` sprawdza te same 29 kroków audytu, w tym 1920×780 i 1920×768 oraz powrót w odwrotną stronę. Docelowa asercja wymaga braku naruszeń granic, zamiast jedynie zliczać błędy.

## B4 — ponowienie miniatur po przejściowej awarii

Potwierdzony brak obrazu i błąd techniczny to odrębne wyniki. Błędu nie zapisuje się jako potwierdzonego pustego obrazu. Kolejne zdarzenia malowania nie uruchamiają pętli ponowień, ale ręczne odświeżenie umożliwia nową próbę.

Generacja odczytu chroni przed ponownym zablokowaniem zdjęcia przez spóźniony błąd starszego żądania. Pozostają kontrole sesji i zamknięcia karty, ograniczenie liczby odczytów, limit rozmiaru i pamięci.

## B5 — spójny kontrakt kwot modelu odczytu

`przypadki_uzycia/kwoty_zamowien.py` jest wspólnym miejscem normalizacji tekstu kwoty i obliczania prezentacyjnej wartości pozycji. Mapper API normalizuje notację wykładniczą, a GUI nie utrzymuje odrębnej implementacji reguł parsowania.

Nadal Decimal, bez float i bez nowych reguł sprzedaży/zaokrągleń. Zachowana skala zwykłych kwot, np. 61.50. Obsługiwane dodatnie i zerowe kwoty modelu odczytu do 999999999 oraz do 18 miejsc dziesiętnych; waluta to trzy wielkie litery ASCII. Niepoprawne i nadmiernie precyzyjne dane są odrzucane na wejściu. Ograniczenia zapobiegają rozwijaniu skrajnie dużych wykładników do nieograniczonego tekstu. DTO nadal używa dotychczasowych pól, bez zmiany schematu i publicznego przepływu operacji.

Testy `tests/application/test_kwoty_zamowien.py`: m.in. oba wejścia audytu, zachowanie wartości Decimal, zakres, NaN/Infinity, skrajne wykładniki i zero.

## B6 — bez ponownego dekodowania gotowego zdjęcia

Przed utworzeniem QPixmap sprawdzane są docelowe etykiety. Klucz wyświetlonej miniatury obejmuje ofertę, rozmiar i skalowanie ekranu. Nieprzebudowany obraz nie jest dekodowany ponownie; po zmianie rozmiaru jest przygotowywany na nowo z uwzględnieniem DPR.

B4/B6: `tests/gui/test_naprawy_miniatur_klienta.py` obejmuje awarię→odświeżenie→sukces, brak pętli odczytów, spóźniony błąd oraz licznik dekodowania i zmianę rozmiaru. Dotychczasowe testy zmiany konta i spóźnionego zdjęcia pozostają w zestawie.

## Dodatkowa ochrona podczas zamykania Qt

Pełny przebieg ujawnił istniejący także w poprzednich logach wyjątek `atexit` w filtrze `WygladPremium`: dostęp do już usuniętego przycisku C++. Mimo zaliczonych testów nie uznano tego komunikatu za poprawny stan. Filtr pomija teraz obiekty nieaktualne i zamykanie aplikacji.

Dodano dwa testy: usunięty natywny przycisk oraz faza zamykania. Po zmianie 24 testy filtra i powiązanych widoków przeszły; osobno powtórzono moduł wyboru kategorii w świeżym procesie (5 testów), który wcześniej emitował wyjątek po zakończeniu pytest. Ponowne zamykanie procesu nie emituje tego wyjątku. Ostatnie wykonanie nowych testów osłony: 2 zaliczone. Te liczby częściowo się pokrywają i nie są sumowane jako liczba różnych testów.

## Weryfikacja

- Nowe regresje sześciu napraw: 24 przypadki w sześciu modułach testowych, w tym 29 kolejnych rozmiarów okna i kontrolowany wyścig odłączenia z odczytem.
- Pełny przebieg `scripts/check.py --osobne-procesy-gui`: **2047 testów zaliczonych**, 1 pominięty test Windows DPAPI. Ten przebieg poprzedza dodatkową osłonę filtra Qt i zawiera opisany wyżej komunikat `atexit`; po dodaniu osłony wykonano testy dotkniętego obszaru, nie powtarzano całego zestawu ponownie.
- Po ostatniej poprawce: Ruff i formatowanie 541 plików, mypy 259 modułów, 7 zachowanych kontraktów importów i Bandit bez zgłoszonych problemów. Ostrzeżenia Bandit dotyczą interpretacji istniejących komentarzy `nosec`.
- Audyt pełnych zależności runtime i developerskich: brak znanych podatności.
- Brak migracji, nowych zależności, paczki i publikacji. Pozostawiono numer lokalny 0.103.3.dev0 do przyszłej dystrybucji na polecenie właściciela.

Historyczne próby diagnostyczne w `docs/audyty/2026_12_08/` opisują wydane 0.103.3 sprzed poprawek i nie są docelowymi testami regresji. Aktualne testy poprawnego zachowania znajdują się w `tests/`. Większa refaktoryzacja rozrośniętych ekranów, trwałe pominięcia po restarcie i ryzyka R1–R3 pozostają odrębnymi etapami; nie są oznaczone jako naprawione.

## Końcowa kontrola wydania 0.103.4

Po poleceniu przygotowania paczki ponownie wykonano cały zestaw dla końcowego kodu wraz z osłoną Qt: 2049 testów zaliczonych, 1 pominięty test Windows DPAPI. Ten przebieg nie zawiera wyjątków `atexit` i zastępuje częściowy zakres weryfikacji wcześniejszego etapu lokalnych napraw. Świeża instalacja paczki: 40 testów i pełna powłoka poprawne. Szczegóły w `POPRAWKA_0_103_4.md`.
