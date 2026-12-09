# VexLab 0.103.4 — naprawy po audycie poprawności

2026-12-08. Wydanie zbiorcze na polecenie właściciela „poproszę paczkę”.

- Ręczne odłączenie zamówienia jest respektowane przez skrzynkę i wszystkie karty w bieżącym uruchomieniu programu, także gdy odczyt rozpoczął się przed odłączeniem. Jawne ponowne powiązanie usuwa pominięcie.
- Sprzątanie plików tymczasowych nie zasłania błędu zapisu i nie zgłasza fałszywej porażki po udanej zamianie pliku.
- Dostawa dopasowuje się po zmianie przestrzeni rodzica. Regresja obejmuje 29 kolejnych rozmiarów okna, w tym niski szeroki ekran.
- Odświeżenie ponawia zdjęcie po przejściowej awarii, bez nieograniczonej pętli odczytów. Spóźniony błąd nie blokuje nowego odczytu.
- Gotowe zdjęcia nie są ponownie dekodowane bez potrzeby; zmiana rozmiaru lub skalowania powoduje poprawne przygotowanie miniatury.
- Kwoty odczytu mają wspólną normalizację Decimal i zgodne obliczenie wartości pozycji. Obsłużono wcześniej niespójne formaty i ograniczono skrajne wykładniki, bez zmiany zasad sprzedaży.
- Filtr wyglądu pomija usunięte obiekty Qt i zamykanie aplikacji, usuwając wyjątek występujący po zakończeniu procesu testowego.

Zawiera także wszystkie wcześniejsze poprawki układu, marginesów, zdjęć ofert i logotypów. Pełny zakres napraw: `NAPRAWY_PO_AUDYCIE_2026_12_08.md`. Raporty audytu i historyczne próby diagnostyczne pozostają dokumentacją wcześniejszej wersji, nie testami docelowego zachowania.

Wyłączenia automatycznych powiązań nie są jeszcze trwale zapisywane po restarcie programu. Nie zmieniono schematów katalogu 13, GPSR 1 ani powiązań 1. Dane użytkownika nie są częścią ZIP i pozostają w dotychczasowym katalogu danych. Bez nowych zależności, instalatora Windows i operacji zapisu do Allegro.

Weryfikacja wydania: pełny końcowy przebieg 2049 testów zakończonych powodzeniem, jeden test Windows DPAPI pominięty na Linux. Brak wyjątków przy kończeniu procesów Qt. Ruff, formatowanie, mypy (259 modułów), 7 kontraktów importów, Bandit i diagnostyka poprawne. Audyt pełnych zależności runtime i developerskich: brak znanych podatności. Świeże rozpakowanie i instalacja z uv.lock, 40 dodatkowych testów tej kopii oraz uruchomienie pełnej powłoki Qt zakończone powodzeniem. ZIP sprawdzony pod względem struktury, CRC, zasobów i SHA256. Rzeczywistego Windows i DPAPI w tym środowisku nie testowano.
