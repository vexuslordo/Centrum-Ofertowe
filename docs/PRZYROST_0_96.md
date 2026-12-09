# VexLab 0.96 — raport cen i rabatów

03.12.2026. Wersja developerska, bez odbioru na Windows.

Wybierz „Rabat (%)…”, określ kanał, zakres i procent. Nowy przycisk
„Eksportuj podgląd CSV…” zapisuje podgląd widoczny w tym formularzu.

Raport zawiera konto/sklep, środowisko, kanał, rodzaj ceny, zakres i pozycję
w oryginalnej paczce, SKU, nazwę, cenę bazową, procent, cenę po rabacie, walutę,
status podglądu i uwagi. Pominięte produkty zachowują powód i pustą cenę po
rabacie. Powtórzone SKU pozostają osobnymi wierszami według pozycji w paczce.
Allegro używa brutto; PrestaShop netto z własną precyzją i walutą.

Zapis działa w tle. Po zakończeniu pojawia się potwierdzenie liczby pozycji.
Istniejący plik nie zostanie nadpisany — wybierz nową nazwę. Format CSV:
UTF-8 z BOM, średnik, pełne cytowane pola i ochrona przed formułami arkusza.

Eksport nie zatwierdza rabatów i nie zmienia cen w paczce. Możesz potem wybrać
„Zastosuj rabat” albo „Anuluj”. To raport podglądu formularza, nie potwierdzenie
wysłania czy zastosowania cen w Allegro lub PrestaShop. Nie zapisuje produktów
w katalogu lokalnym i nie tworzy kopii bazy. Błędna cena blokująca podgląd blokuje
również eksport. Raport samych pominięć można zapisać.

Schematy baz i logika wysyłki bez zmian. [Decyzja](adr/ADR-122-raport-podgladu-rabatow.md).
