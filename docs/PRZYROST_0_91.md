# 0.91 — wyszukiwanie i zapis pojedynczego dokumentu GPSR

Kontynuacja modułu Producenci na polecenie właściciela 02.12.2026. W Dokumentach GPSR dostępne są wyszukiwarka nazwy/pliku, filtr rodzaju, Wyczyść filtry oraz Zapisz plik. Zachowane KPI Dashboardu, panel producenta i dotychczasowe operacje archiwum.

## Użycie

Wybierz producenta → Dokumenty GPSR. Wpisz fragment nazwy dokumentu lub pliku; wielkość liter nie ma znaczenia. Możesz połączyć wyszukiwanie z rodzajem: instrukcja, informacje bezpieczeństwa, deklaracja lub inny dokument. Licznik pokazuje widoczne dokumenty względem odczytanej listy. Wyczyść filtry usuwa tekst i rodzaj, zachowując wybór Pokaż archiwalne. Zmiana tekstu i rodzaju działa w pamięci, bez dodatkowych odczytów treści lub bazy. Pokaż archiwalne odczytuje także archiwum, jak dotychczas.

Zaznaczenie pozostaje na widocznym dokumencie; gdy bieżący rekord zostanie ukryty, program wybiera pierwszy pasujący. Brak wyniku wyłącza Podgląd, Zapisz plik i Archiwizuj/Przywróć. Nie wykonujemy akcji na ukrytym zaznaczeniu. Filtry pozostają po odświeżeniu i zmianie dokumentów; nowy plik może wymagać wyczyszczenia filtrów, aby był widoczny.

Zapisz plik zapisuje niezmienioną kopię oryginału, także dla dokumentu archiwalnego i po usunięciu źródła. Wybierz nową ścieżkę; istniejący plik nie zostanie nadpisany. Przed zapisem kontrolowane są producent, rozmiar i suma SHA-256 zapisanej treści. Anulowanie nie wykonuje zadania. Błąd nie zmienia biblioteki i usuwa własny niepełny plik, jeśli system na to pozwala; w razie odmowy sprzątania komunikat wskazuje możliwy niepełny plik docelowy. Nie uruchamiamy dokumentu ani zewnętrznego programu.

Eksportuj archiwum nadal obejmuje wszystkie dokumenty producenta, także archiwalne, niezależnie od filtrów. Zapis pojedynczego pliku jest kopią jego treści; pełny ZIP zawiera również manifest metadanych i służy do późniejszego importu.

## Flaga kraju producenta

Na polecenie właściciela flaga kraju pojawia się obok jego nazwy w panelu szczegółów. Dla GB jest to Union Jack, dla pozostałych krajów odpowiednia flaga ISO. Zachowano nazwę kraju i dotychczasowe dane. Brak kraju oznacza „—”, bez domyślnej flagi. Grafiki są zasobami lokalnymi, bez pobierania podczas działania aplikacji; obsługiwane wszystkie 249 kodów formularza producenta. Ten sam zasób flagi może być użyty przez istniejące widoki zamówień.

## Dane i weryfikacja

Schemat katalogu13 i biblioteki1 bez zmian. Brak nowych dużych kopii bazy, zmiany statusu zgodności GPSR lub danych produktów/producenta. Biblioteka nadal leży osobno w `gpsr/dokumenty.sqlite3`: kopia samego katalogu produktów nie zawiera dokumentów. Zachowuj ZIP albo cały katalog danych przy zamkniętym programie.

Testy filtrów, rodzaju, nazw plików, braku dodatkowych zadań, zachowania filtrów po odświeżeniu, braku akcji na ukrytym rekordzie, anulowania i zapisu przez GUI. Rzeczywista izolowana biblioteka: oryginał archiwalnego dokumentu, izolacja producenta, odmowa nadpisania, sprzątanie częściowego zapisu. Pełna regresja, kontrakty warstw, analiza statyczna i audyt zależności. Bez danych użytkownika oraz operacji na Allegro/PrestaShop. Odbiór Windows pozostaje do sprawdzenia na urządzeniu właściciela.
