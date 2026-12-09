# VexLab 0.101 — osobne karty klientów

05.12.2026. Kliknij klienta na lewej liście Wiadomości. Otworzy się osobna
karta z historią rozmowy, edytorem szkicu i danymi zamówienia. Dotychczasowe
ciasne panele klienta i rozmowy znikają ze skrzynki. KPI, wyszukiwanie i filtry
zostają w skrzynce. Przyciskiem „Skrzynka wiadomości” wrócisz do listy.
Możesz otworzyć kilku klientów i przełączać ich karty.

## Zamówienia

Program odczytuje zamówienia tego klienta z Allegro, także bez zapisanej
relacji. Lista pozwala wybrać zamówienie i wczytać kolejne strony. Widoczne
są dostępne dane klienta, kontakt, pełny numer, płatność, realizacja, dostawa,
adres/punkt odbioru oraz wszystkie produkty z ilością, ceną i SKU.
Dłuższe dane i produkty przewijasz w panelu zamówienia; rozmowa pozostaje
widoczna. Braki oznaczone kreską. Błąd listy ma przycisk ponowienia.

Otwarcie karty nie zapisuje powiązania. „Powiąż zamówienie” zachowuje dotychczasowy
ręczny proces, „Odłącz od rozmowy” działa wyłącznie dla zapisanej relacji.
Odświeżanie i pełny podgląd używają tych samych zabezpieczonych odczytów.

## Szkice

Odpowiedź i notatka wewnętrzna są oddzielne dla każdej rozmowy i pozostają
w pamięci sesji. Zamknięcie i ponowne otwarcie karty zachowuje szkic.
Zamknięcie programu albo zmiana konta/sesji usuwa szkice. Wysyłka odpowiedzi
pozostaje wyłączona zgodnie z wyborem właściciela. Bez zmian baz i migracji.

## Sprawdzenia

Pełne kontrole: 1985 testów zaliczonych, 1 pominięty (DPAPI tylko Windows).
Ruff, formatowanie, mypy (249 modułów), 7 kontraktów importów i Bandit poprawne.
Audyt runtime/dev bez znanych podatności. Świeża paczka: 24 testy nowych kart,
powiązań i Wiadomości oraz start całej aplikacji na pustym katalogu danych
poprawne; metadane 0.101.0.dev0. ZIP i świeże źródła porównane bajtowo.
Kontrole interfejsu Linux/offscreen, oba motywy i rozmiary 1536×1024 oraz
1366×768. Odbiór Windows i prawdziwe konto Allegro nie były sprawdzane.
