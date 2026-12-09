# 0.89 — lokalne dokumenty GPSR producenta

Kolejny etap modułu Producenci na polecenie właściciela 01.12.2026. Zachowane karty, wspólne KPI Dashboardu, profil i powiązania Produktów. Dokumenty są lokalnymi załącznikami istniejącego Producenta; nie tworzą PodmiotuGPSR i nie są automatycznie wysyłane do kanałów.

## Użycie

W szczegółach producenta wybierz Dokumenty GPSR, następnie Dodaj dokument. Wybierz PDF, PNG lub JPEG, nazwę oraz rodzaj: instrukcja, informacje bezpieczeństwa, deklaracja lub inny dokument. Program zapisuje niezmienioną kopię oryginału, jego sumę SHA-256 i czas UTC; wyświetla czas lokalny. Plik źródłowy pozostaje nietknięty. Identyczny plik tego samego producenta nie jest powielany. Duplikat archiwalny można przywrócić.

Podgląd otwiera zapisany PDF lub obraz wewnątrz aplikacji, także po usunięciu źródła. Nie uruchamia zewnętrznych aplikacji. Archiwizuj ukrywa plik z bieżącej listy; Pokaż archiwalne oraz Przywróć cofają tę zmianę. Archiwizacja nie usuwa bajtów i nie zwalnia miejsca. Nie ma trwałego usuwania dokumentów ani producentów w tym przyroście.

Licznik w panelu szczegółów obejmuje aktywne dokumenty. Status „Pliki zapisane · nie oceniono” nie oznacza kompletności lub prawnej zgodności GPSR. Obecność pliku, deklaracji lub kontaktu nie jest automatycznym potwierdzeniem zgodności. Błąd biblioteki dokumentów nie blokuje zwykłego rejestru producentów; licznik pozostaje nieznany, zamiast fałszywego zera.

## Miejsce i kopie bezpieczeństwa

Biblioteka jest osobnym plikiem `gpsr/dokumenty.sqlite3` w katalogu danych aplikacji, obok głównego `katalog.sqlite3`. Główny katalog pozostaje w schemacie **13**, bez nowej migracji i bez kolejnej wielkiej kopii przy dodawaniu załącznika. Nowa instalacja nie ma dokumentów biznesowych.

**Kopia samego katalogu produktów nie zawiera dokumentów GPSR.** Przycisk Eksportuj archiwum zapisuje nowy ZIP z wszystkimi dokumentami danego producenta, także archiwalnymi, oryginalnymi plikami oraz manifestem ID, statusów i sum SHA-256. Istniejące pliki nie są nadpisywane. ZIP można rozpakować zwykłym narzędziem; ten etap nie zawiera automatycznego importu manifestu i odtwarzania ID.

Pełna kopia danych wymaga zachowania całego katalogu danych aplikacji przy zamkniętym programie, wraz z podkatalogiem `gpsr`. Przy odtwarzaniu należy przywrócić pasujący katalog główny i bibliotekę: załączniki są przypisane do technicznego ID producenta. Nie zastępuj uszkodzonej biblioteki pustym plikiem; zachowaj jej kopię do diagnozy. Eksport ZIP jest dodatkową przenośną kopią oryginałów i ich metadanych.

Limity: 10 MiB na plik; pojedynczy PNG/JPEG do 16 megapikseli i 8192 px na bok; bez animacji. Do 100 plików i 100 MiB na producenta oraz 512 MiB treści całej biblioteki, wliczając archiwum. SQLite i eksport wymagają dodatkowego miejsca na metadane, dziennik transakcji i docelowy ZIP. Limity są kontrolowane w transakcji także przy równoległym dodawaniu. Brak miejsca lub błąd zapisu nie tworzy częściowego dokumentu. Pliki nie są pobierane z Internetu.

## Weryfikacja

Testy rzeczywistej izolowanej bazy: trwałość, duplikaty, zakres producenta, archiwizacja, eksport oryginałów i sum, odmowa nadpisania, uszkodzenie treści, nieznany schemat, limity i równoległe zapisy. Testy GUI: dostęp z panelu, licznik, przywracanie, anulowanie, błędy, eksport i zamknięcie wewnętrznego PDF. Kontrola statyczna, pełna regresja w osobnych procesach GUI oraz audyt zależności. Bez rzeczywistych dokumentów użytkownika i bez żądań do Allegro/PrestaShop. Odbiór Windows pozostaje do sprawdzenia na komputerze właściciela.
