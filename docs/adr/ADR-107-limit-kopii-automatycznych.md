# ADR-107 — limit automatycznych kopii bazy

WYMAGANIE zaakceptowane przez właściciela 30.11.2026 odpowiedzią „dobrze” na propozycję zachowania 3 ostatnich poprawnych kopii automatycznych i pozostawienia ręcznych kopii. Powód: pełne kopie SQLite ze zdjęciami narosły do około 72,8 GB przy bazie około 2 GB.

Limit jest wspólny dla jednej bazy we wszystkich znanych folderach automatycznych kopii, ponieważ każda kopia obejmuje całą bazę. Nie wprowadzamy nowych pojęć domenowych, danych biznesowych, portów GUI ani migracji. Dotychczasowe adaptery nadal wykonują spójny backup przed zmianą. Po zamknięciu i integrity_check nowej kopii wspólny adapter uruchamia techniczną retencję.

Nowa kopia zawsze jest zachowana, również po cofnięciu zegara. Dwie najnowsze pozostałe poprawne kopie według czasu modyfikacji są sprawdzane przez SQLite integrity_check tylko do odczytu, bez tworzenia dzienników. Gdy nie potwierdzono łącznie trzech, nic nie usuwamy. Starsze rozpoznane automatyczne pliki SQLite są usuwane. Nie trzeba ponownie odczytywać całej zawartości każdej starszej wielogigabajtowej kopii przeznaczonej do usunięcia.

Rozpoznanie: znany bezpośredni folder kopii, dokładny dotychczasowy format nazwy z nazwą bazy, wersją schematu i 32-znakowym UUID oraz nagłówek SQLite. Wyłączone: obce nazwy, inne bazy, pliki puste/bez nagłówka, pliki z dziennikami -journal/-wal/-shm, dowiązania plików, hardlinki oraz foldery symlink/junction. Plik zmieniony po zebraniu metadanych jest pomijany. Nie skanujemy rekursywnie katalogu danych ani innych dysków.

Ręczne wykonaj_kopie(cel) nie uruchamia retencji; kopie o własnych nazwach nie są kasowane. Nie należy ręcznie nadawać kopiom formatu nazw automatycznych w folderach automatycznych. Zachowane foldery i format plików umożliwiają dotychczasowe odtwarzanie. Log ostrzeżenia o braku dostępu nie zawiera ścieżek ani danych. Błąd sprzątania nie unieważnia poprawnej nowej kopii ani nie powoduje ponowienia operacji biznesowej.

Nowa pełna kopia musi zmieścić się przed sprzątaniem: nie usuwamy ostatnich zabezpieczeń, by zrobić miejsce na próbę kopii. Jeśli dysk jest już pełny, trzeba najpierw zwolnić miejsce. Brak automatycznego sprzątania przy starcie; stare rozpoznane kopie zostaną ograniczone po następnej udanej automatycznej kopii. Nie jest to limit bajtów: pozostawione pliki ręczne, dzienniki, nierozpoznane lub niedostępne wymagają osobnej oceny.

Testy na rzeczywistych tymczasowych bazach obejmują wspólny limit, odtworzenie produktów, zachowanie bieżącej bazy i kopii ręcznych, nieudaną kopię i integralność, brak trzech poprawnych, brak uprawnień sprzątania, dowiązania, WAL, zmianę pliku i cofnięcie zegara. Nie testujemy na bazie właściciela.
