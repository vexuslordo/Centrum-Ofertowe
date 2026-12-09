# 0.90 — przywracanie archiwum dokumentów GPSR

Kontynuacja modułu Producenci na polecenie właściciela 02.12.2026. Przywracanie lokalnych dokumentów z eksportu ZIP VexLab 0.89 lub nowszego, bez zmiany profilu producenta, powiązanych produktów i KPI.

## Użycie

Wybierz producenta, Dokumenty GPSR → Importuj archiwum. Wskaż ZIP wyeksportowany przez VexLab. Program najpierw sprawdza całą zawartość. Podgląd pokazuje wybranego producenta docelowego, ID producenta źródłowego, liczbę dokumentów (w tym archiwalnych), rozmiar i rozwijaną listę nazw. Domyślna akcja to Anuluj. Dopiero Importuj lokalnie zapisuje dane.

Nowe dokumenty zostają przypisane do **wybranego producenta**, także gdy ma on inne ID niż źródło archiwum. Nie są tworzeni nowi producenci. Zachowane są oryginalne pliki, nazwy, rodzaj, data UTC i aktywność. Nowe dokumenty dostają nowe lokalne ID. Identyczny plik tego samego producenta jest pomijany; istniejąca nazwa, data i aktywność nie są nadpisywane. Ponowny import tego samego ZIP-a nie powiela dokumentów ani nie przywraca samoczynnie plików zarchiwizowanych lokalnie. Podsumowanie pokazuje dodane i pominięte pozycje, lista ujawnia także archiwalne dokumenty.

Przy anulowaniu lub błędzie nic nie trafia do biblioteki. Zapis całej paczki jest jedną transakcją, także gdy błąd lub limit wystąpi przy drugim albo kolejnym dokumencie. Limity miejsca i duplikaty są ponownie sprawdzane podczas zapisu. Brak automatycznej zmiany zgodności GPSR lub wysyłania dokumentów do Allegro/PrestaShop.

## Obsługiwane archiwa i miejsce

Wyłącznie pełny eksport ZIP VexLab z manifestem v1, dokumentami i poprawnymi sumami SHA-256. Bez rozpakowywania ścieżek do folderów roboczych. Nie są przyjmowane dowolne ZIP-y, puste eksporty, wpisy nadmiarowe/powtórzone, ścieżki względne, dowiązania, szyfrowane pliki, mieszane ID producentów i nieobsługiwane wersje. PDF/PNG/JPEG przechodzą tę samą walidację co pojedyncze dodawanie. Błędne metadane lub treść blokują całość.

Do 100 dokumentów / 100 MiB treści, 10 MiB na dokument, 256 KiB manifestu i 110 MiB samego ZIP-a. Nadal obowiązują limity biblioteki: 100 plików i 100 MiB na producenta oraz 512 MiB łącznie, także z archiwum. Plan w RAM zachowuje sprawdzone kopie do potwierdzenia, dzięki czemu późniejsza zmiana pliku ZIP nie podmienia importowanych treści. Po anulowaniu okno zwalnia plan.

Katalog pozostaje w schemacie13, biblioteka GPSR w schemacie1. Nie ma migracji ani kolejnych dużych automatycznych kopii katalogu. Kopia samego katalogu produktów nadal nie zawiera dokumentów. Zachowuj ZIP-y dokumentów albo cały katalog danych przy zamkniętym programie. Import ZIP przywraca dokumenty do wskazanego istniejącego producenta, nie odtwarza całej bazy produktów.

## Weryfikacja

Pełny eksport/import oryginalnych obrazów i PDF, dat i archiwalnej aktywności, nowe ID, brak nadpisania duplikatów, zmiana źródłowego ZIP po przygotowaniu planu, konkurencyjne importy. Uszkodzenia manifestu/treści, limit po pierwszym zapisie i wymuszona awaria SQLite wycofują całość. GUI: podgląd przed zapisem, potwierdzenie, anulowanie, odświeżenie licznika i wynik importu. Pełna regresja, kontrakty warstw, analiza statyczna i audyt zależności na izolowanych danych. Odbiór Windows pozostaje do sprawdzenia na urządzeniu właściciela.
