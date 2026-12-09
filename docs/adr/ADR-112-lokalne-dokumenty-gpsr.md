# ADR-112 — lokalna biblioteka dokumentów producenta

Status: zakres właściciela 01.12.2026, kontynuacja następnego zapowiedzianego etapu po danych i logo.

Scenariusz: do istniejącego Producenta dołączamy własne PDF/PNG/JPEG, przeglądamy zapisane kopie, archiwizujemy/przywracamy i eksportujemy pełne archiwum producenta. Są to załączniki plikowe, nie nowy agregat potwierdzający zgodność. Producent nie staje się PodmiotemGPSR. Liczba plików nie jest dowodem kompletności lub prawnej poprawności.

Osobna lokalna biblioteka SQLite `gpsr/dokumenty.sqlite3`, schemat techniczny 1, przechowuje metadane i jedną kopię bytes. Katalog pozostaje w schemacie 13. Brak kopiowania wielogigabajtowej bazy przy dołączeniu pliku. Dodajemy tylko do istniejącego ID producenta; fizyczne usuwanie producentów nadal nieobsługiwane. Przyszłe wdrożenie usuwania musi uwzględnić załączniki. Archiwizacja pliku jest odwracalna, nie usuwa bajtów. Suma SHA-256 i unikalność producent/suma chronią przed duplikatami. Treść dokumentu jest niezmienna; inna wersja to nowy plik.

Limity: 10 MiB na plik, 100 MiB i 100 plików na producenta, 512 MiB łącznie (także archiwum). Limity sprawdzane transakcyjnie, bez przekroczenia przy równoległych importach. Obsługa wyłącznie PDF i pojedynczych rastrów PNG/JPEG do 16 MP; bez sieci i wykonywania plików. Zachowujemy oryginalną treść oraz jej sumę, nie modyfikujemy źródła. Podgląd wewnętrzny, bez uruchamiania programów z dokumentu.

Kopia katalogu nie zawiera osobnej biblioteki. GUI i instrukcja jawnie wskazują eksport archiwum ZIP producenta i położenie biblioteki; pełna kopia katalogu danych aplikacji obejmuje oba pliki. Eksport obejmuje również archiwalne dokumenty i manifest; generowane nazwy wpisów nie zależą od ścieżek źródłowych. Brak nadpisywania istniejącego pliku eksportu. Uszkodzona suma blokuje podgląd/eksport zamiast dostarczać niezweryfikowaną treść.

Porty: repozytorium biblioteki i odczyt pliku, składane w bootstrap. GUI bez SQL i odczytu pliku źródłowego. Zapis jednej kopii i metadanych atomowy w bibliotece, bez zmiany danych producenta/produktów. Brak migracji katalogu i wysyłki do Allegro/PrestaShop. Testy wyłącznie na danych syntetycznych.
