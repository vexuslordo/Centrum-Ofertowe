# Robocze zmiany szczegółów zamówienia — 2026-12-07

Status: zmiany włączone do zbiorczej paczki 0.103.2 na późniejsze wyraźne polecenie właściciela. Poniższe wpisy opisują wcześniejsze lokalne etapy pracy. Na wyraźne polecenie właściciela nie tworzono ani nie publikowano nowej wersji. Numer wersji pozostaje bez zmian.

- Dostawa przejmuje wolną wysokość lewej kolumny. Metoda, punkt odbioru i adres zachowują podziały wierszy i dopasowują liczbę widocznych linii do dostępnego miejsca. Pełny tekst nadal dostępny po otwarciu pola.
- Kupujący ma marginesy 2 px i odstępy 1 px.
- Lokalne znaki PayU, Allegro Finance, InPost, Foxpost, DHL, DPD, GLS, UPS, FedEx i Allegro One. Nierozpoznane lub sprzeczne oznaczenia przewoźników nie otrzymują zgadywanego logo. Nazwy źródłowe pozostają widoczne. Finance nie jest utożsamiane z Allegro Pay.
- Brak zmian przypadków użycia, schematów, płatności, zamówień ani wywołań integracji. Brak pobierania grafik podczas działania programu.

Weryfikacja: 9 testów GUI zakończonych powodzeniem, mypy (255 modułów), Ruff dla zmienionych modułów i testów; dodatkowy test wykonania natywnych zrzutów Qt w 1920×1080 i 1366×768. Test dopasowania obejmuje oba motywy, trzy rozdzielczości i powrót z większego okna do mniejszego. Pełnego zestawu testów i budowy paczki nie powtarzano w tej iteracji.

## Produkty i wykorzystanie miejsca — dalsze uwagi właściciela

- Usunięto stronicowanie produktów. Jedna lista pokazuje wszystkie pozycje, z pionowym przewijaniem dopiero po przekroczeniu dostępnej wysokości. Przewijanie pozostaje wewnątrz panelu produktów.
- Karta dopasowuje wysokość do zawartości zamiast zajmować arbitralny procent ekranu. Historia ma zwartą wysokość 104 px; odzyskana przestrzeń pozwala pokazać więcej produktów. W 1366×768 dwie standardowe pozycje mieszczą się bez przewijania.
- Układ zgodny z najnowszym wzorem: miniatura po lewej, nazwa i SKU, poniżej trzy kolumny ceny jednostkowej, ilości i wartości pozycji. Białe tło miniatury, delikatne separatory i licznik pozycji w nagłówku.
- Rzeczywiste zdjęcia pobierane przez istniejący przypadek użycia odczytu zamówień, z identyfikatorów ofert. GUI nie wykonuje HTTP. Pobieranie w tle tylko widocznych pozycji, do czterech na serię; ograniczona pamięć podręczna w obrębie sesji. Zmiana zamówienia/sesji nie wstawia spóźnionego zdjęcia do niewłaściwego produktu. Brak zdjęcia zachowuje ikonę zastępczą.
- Nie dodawano fikcyjnych danych EAN, historii ani integracji. Brak zmian schematu i operacji zapisu Allegro.

Weryfikacja ostatniego układu: 21 testów GUI i natywnych zrzutów Qt zakończonych powodzeniem, dodatkowy test dwóch pozycji bez przewijania w 1366×768; wcześniej 40 testów GUI/powiązań oraz 5 testów obejmujących bootstrap i zdjęcia. Mypy: 256 modułów bez błędów; Ruff dla zmienionych plików. Zrzuty wyłącznie na danych syntetycznych. Nie budowano i nie publikowano paczki.

## Kolejne uwagi 2026-12-08 — lokalnie po wydaniu 0.103.2

Właściciel odrzucił nadmiar pustych obszarów. Nowy układ wykorzystuje szeroki środek na produkty, historię i treść wiadomości. W wystarczająco dużym oknie wiadomości trafiają pod produkty, z VexAI i dokumentami obok; małe okno zachowuje trzy kolumny. Sekcje nie są usuwane, przepinane są wyłącznie ich istniejące widoki. Progi dotyczą rzeczywistej przestrzeni roboczej, nie rozdzielczości monitora.

Kupujący i płatność mają ograniczenie do wysokości zawartości. Dostawa dopasowuje wysokość do tekstu i miejsca pozostałego w kolumnie, do 320 px. Dodano rzeczywiste wewnętrzne marginesy, większy tekst produktu i czytelniejsze odstępy. Dymki wiadomości pokazują do sześciu linii zależnie od dostępnego miejsca, zamiast zawsze jednej; pusta rozmowa nie rozciąga karty na całą wysokość. Pełny czat i podglądy danych nadal dostępne.

Nie zmieniono logiki, schematu ani danych; bez nowej paczki i bez zmiany numeru wersji. Wyniki weryfikacji tej iteracji są odrębne od kontroli opublikowanej paczki 0.103.2.

Weryfikacja iteracji 2026-12-08: 30 testów GUI zakończonych powodzeniem, dodatkowy test zawijania dymków na dużym ekranie i przejścia 1920→1366→1920; natywne zrzuty Qt na danych syntetycznych. Ruff, formatowanie, mypy (257 modułów) i Bandit dla zmienionych widoków poprawne. Nie powtarzano pełnego zestawu wydawniczego ani nie budowano nowej paczki.

Aktualizacja: na kolejne polecenie właściciela zmiany z 2026-12-08 zostały włączone do paczki 0.103.3; pełne wyniki wydawnicze w docs/POPRAWKA_0_103_3.md.
