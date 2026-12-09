# ADR-119 — eksport zaznaczonych wyników CSV

Status: kolejny krok właściciela 03.12.2026 po0.93.

Scenariusz: w Szczegółach wysyłki użytkownik filtruje wyniki, zaznacza podzbiór i zapisuje go do nowego CSV. Eksport obejmuje wyłącznie zaznaczone widoczne indeksy, w kolejności paczki, z niezmiennego podglądu okna. Konto i środowisko są przekazywane osobno, bez rozdzielania tekstu nagłówka i bez odczytu tokenów.

Nowy port/przypadek użycia eksportu wyników oraz adapter CSV są składane w bootstrap i przekazywane do widoku. GUI wybiera ścieżkę i zleca zapis w tle, bez własnego zapisu pliku. Zachowujemy sześć kolumn dotychczasowego raportu: Konto, Środowisko, SKU, Wynik, IDAllegro, Informacja. Pełny komunikat, w tym podglądy różnic, pozostaje bez dalszego skracania. BOMUTF8, średnik, CRLF i cytowanie pól; istniejąca ochrona przed formułami arkusza obejmuje wszystkie komórki.

Zapis wyłącznie do nowego pliku w trybie x, bez nadpisywania i bez kopii głównego katalogu. Błąd po utworzeniu pliku usuwa własny niepełny zapis, o ile system pozwala; nigdy nie kasuje istniejącego pliku. Anulowanie wyboru ścieżki niczego nie zleca. Podczas krótkiego zapisu lokalnego akcje okna i jego zamknięcie czekają na wynik, bez zmiany globalnego stanu wysyłki/API. Callbacki po zniszczeniu okna są ignorowane. Zwykła wysyłka, odczyt zaznaczonych, PrestaShop i rejestr prób nie są uruchamiane przez eksport.

Walidacja pustych/nieprawidłowych danych przed portem. Testy obejmują zakres/filtry, konto/środowisko, BOM i pełne wielowierszowe pola, formuły, brak nadpisania i sprzątanie błędu, anulowanie, błędy GUI i ponowną próbę. Brak migracji katalogu13/GPSR1, nowych rekordów biznesowych i rzeczywistych żądań w testach.
