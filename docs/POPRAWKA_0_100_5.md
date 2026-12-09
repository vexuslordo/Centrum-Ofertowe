# VexLab 0.100.5 — powiązane zamówienie jako kontekst rozmowy

04.12.2026, polecenie właściciela: wygląd według pierwszego screena oraz
wklejone wytyczne dotyczące wyłącznie powiązanego zamówienia. Lista rozmów,
KPI, pozostałe panele klienta, VexAI i edytor odpowiedzi zachowane.

## Widok

Ta sama karta zamówienia znajduje się teraz nad historią wiadomości i nie
przewija się razem z nią. Domyślnie zwinięta: numer, rzeczywiste statusy
płatności i realizacji, kwota oraz liczba pozycji i sztuk. Numer skrócony
jak wcześniej, pełny w podpowiedzi i pełnym podglądzie. Odznaki i lokalne
ikony Lucide; Inter i spójna paleta, oba motywy.

Kliknięcie nagłówka rozwija dane: klient, data zakupu, dostawa/punkt odbioru,
status zakupu, bieżący etap realizacji i minimalistyczne karty produktów
(nazwa, cena jednostkowa, ilość). SKU i inne dane techniczne pozostają
w pełnym podglądzie. Tak jak wcześniej maksymalnie trzy pozycje w kontekście;
liczba pozostałych i pełny podgląd pokazują, że to skrót.

Rozwijanie wysokości, przezroczystości i delikatnego przesunięcia 280ms,
obrót chevrona 250ms. Honorowana systemowa preferencja ograniczenia ruchu
oraz ustawienie ograniczenia animacji aplikacji. Szczegóły mają ograniczoną
wysokość i własne przewijanie; akcje pozostają dostępne pod nimi. Odświeżenie
tego samego zamówienia zachowuje rozwinięcie, nowe zamówienie jest zwinięte.

## Dane i funkcje

Bez nowych odczytów API przy rozwijaniu, zmiany modeli/portów, nowych baz lub
zapisu danych klienta. Dotychczasowy odczyt, zabezpieczenie spóźnionych odpowiedzi,
trwałe powiązania, pełny podgląd i odłączanie pozostają w istniejących procesach.
Akcje karty korzystają z tych samych kontrolek i kontroli dostępu. Przy błędzie
odczytu można ponowić bez rozwijania; zapamiętane powiązanie pozostaje.

Etapy pokazują bieżący status, nie nieistniejącą historię. Wysłanie nie
potwierdza płatności; opłacenie wynika wyłącznie z istniejącego wyliczenia
kwoty/otrzymanej wpłaty. Nieznany status nie otrzymuje wymyślonego postępu.
Brak dat etapów, Smart!, wcześniejszych zakupów lub zdjęć w DTO nie jest
uzupełniany danymi demonstracyjnymi. Produkty mają neutralną ikonę; brak
nowych pobrań zdjęć w ramach liftingu. Nie zmieniono możliwości wysyłania
wiadomości ani niedostępnych funkcji VexAI.

## Sprawdzenia

Pełne kontrole: 1976 testów zaliczonych, 1 pominięty (DPAPI tylko Windows).
Ruff, formatowanie, mypy (247 plików), 7 kontraktów importów i Bandit poprawne.
Audyt zależności produktu i dev bez znanych podatności. Świeża paczka:
25 testów kontekstu i modułu Wiadomości oraz start całej aplikacji na pustym
katalogu danych poprawne; metadane 0.100.5.dev0.

Sprawdzone: karta nad przewijaną historią, domyślne zwinięcie, animowanie i
szybkie odwracanie kierunku, preferencja ograniczenia ruchu, ponawianie błędu,
zachowanie rozwinięcia przy odświeżaniu, pełny podgląd/odłączanie, czyszczenie
kontekstu i spóźnione odpowiedzi po zmianie rozmowy/sesji. Wysłanie za pobraniem
nie pokazuje potwierdzonej płatności; nieznany status nie otrzymuje postępu.
Kontrole obu motywów i poziomego dopasowania, rzeczywiste zrzuty widgetów.
Bez dodatkowych wywołań API przy rozwijaniu i zmian zapamiętanych powiązań.

Kontrole wykonane w Linux/offscreen. Natywny odbiór Windows i prawdziwe
konto Allegro nie były sprawdzane.
