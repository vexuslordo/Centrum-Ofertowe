# VexLab 0.97 — podgląd wysyłki

03.12.2026. Wersja developerska, bez odbioru na Windows.

W stopce przygotowania paczki wybierz „Podgląd wysyłki…”. Zobaczysz wiersze
wybranych kanałów dla zaznaczonych produktów; bez zaznaczenia — dla widocznych
pozycji paczki. To opcjonalny podgląd, bez dodatkowego obowiązkowego kroku.

Tabela pokazuje własne SKU i tytuł każdego kanału, cenę z przygotowanego planu,
brutto/netto, walutę, ilość, rabat i przewidywaną obsługę. Bez planu cena jest
nieznana — najpierw przygotuj paczkę. Nie sumujemy cen w różnych walutach ani
cen brutto z netto. Rabat jest pokazywany tylko, jeśli pasuje do ceny w planie.

Po kliknięciu wiersza pod tabelą zobaczysz konto/sklep, środowisko, oryginalną
pozycję paczki oraz pełne uwagi i ID znanego wyniku. Dostępne są wyszukiwanie
SKU/tytułu/konta/powodu oraz filtry „Objęte operacją” i „Pominięte”. Nie zmieniają
one zaznaczenia ani filtrów paczki.

„Obsługa wyniku” dla PrestaShop oznacza obsługę istniejącego wyniku przez obecny
serwis i rejestr; nie obiecuje utworzenia kolejnego produktu. „Do wysłania”
odnosi się do kwalifikacji w istniejącym planie, nie do powodzenia przyszłego API.

Jeżeli zapis lokalny jest włączony, brak producenta lokalnego również pojawi się
jako powód pominięcia, zgodnie z obecnym warunkiem wysyłki.

Podgląd nie pobiera list, nie wysyła ofert i nie zmienia danych. Aby kontynuować,
zamknij go i użyj dotychczasowego przycisku wysyłki z osobnym potwierdzeniem.
Allegro pozostaje szkicem INACTIVE, PrestaShop nieaktywnym produktem (active=0).

Bez zmian baz, kopii, eksportu rabatów i rejestrów wysyłki.
[Decyzja](adr/ADR-123-podglad-planow-wysylki.md).
