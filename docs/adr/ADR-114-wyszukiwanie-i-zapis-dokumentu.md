# ADR-114 — wyszukiwanie i zapis pojedynczego dokumentu GPSR

Status: kontynuacja modułu Producenci na polecenie właściciela 02.12.2026.

Scenariusz: w bibliotece wybranego producenta użytkownik wyszukuje dokument po nazwie lub pliku, ogranicza rodzaj i zapisuje oryginalną kopię wybranego pliku. Filtry działają lokalnie na odczytanej liście, bez zmian danych i bez dodatkowych odczytów treści. Brak wyniku wyłącza akcje dotyczące wiersza, także gdy wcześniej był zaznaczony ukryty rekord. Widoczny licznik wyników i przycisk czyszczenia filtrów. Pokaż archiwalne zachowuje istniejące znaczenie.

Zapis jednego pliku przez port plikowy: najpierw kontrola producenta i SHA-256 istniejącej kopii, potem jawny wybór nowej ścieżki. Bajty oryginału bez zmian, także dla archiwalnych dokumentów. Bez nadpisywania, bez uruchamiania pliku i bez zmiany jego aktywności, ID lub profilu producenta. Błąd zapisu usuwa własny częściowy plik, jeżeli system pozwala; istniejący plik nigdy nie jest kasowany. Schematy13/1, globalne limity biblioteki i kopie bez zmian. Eksport całego ZIP nadal obejmuje wszystkie dokumenty producenta, niezależnie od filtrów.

GUI bez odczytu pliku i SQL; przypadek użycia weryfikuje sumę, adapter zapisuje plik, bootstrap pozostaje bez zmian. Testy: filtry, brak akcji na ukrytym rekordzie, brak dodatkowych zadań, zachowanie filtra po odświeżeniu, oryginał po usunięciu źródła, odmowa nadpisania i izolacja producenta.

Dodatkowe polecenie właściciela: flaga przy nazwie kraju w inspectorze producenta. Używamy lokalnych SVG dla 249 kodów formularza; brak kraju ukrywa flagę. Nazwa, układ i dane producenta zachowane, bez emoji zależnych od fontu Windows i bez pobierania w czasie pracy. Wspólny czytnik flag zachowuje dotychczasowe wymiary w zamówieniach.
