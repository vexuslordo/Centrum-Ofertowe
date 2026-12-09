# VexLab 0.102 — podgląd i pełna karta zamówienia

05.12.2026, zakres polecenia właściciela i doprecyzowania nowym screenem.

## Skrzynka

Kliknij klienta na lewej liście: na środku zobaczysz podgląd jego zamówienia,
kwotę, statusy, dostawę i produkty. Program automatycznie dopasowuje i zapisuje
powiązania z zamówieniami tego klienta, sprawdzając login oraz identyfikator
kupującego w pełnym odczycie Allegro. Komunikat potwierdza zapis. Powiązania
pozostają po ponownym uruchomieniu programu, w tym samym kontekście konta.

Przy kilku zamówieniach wybierz właściwe z listy. Każda wczytana strona
(20 zamówień) zostaje powiązana automatycznie; kolejne strony wczytasz
przyciskiem Więcej. Błąd ma Ponów; niezgodność kupującego lub błąd zapisu
nie pozostawia częściowo zapisanej strony. Brak danych nie jest zgadywany.

„Otwórz pełną kartę klienta” lub „Przejdź do karty klienta” otwiera kartę
z dokładnie wybranym zamówieniem. Można także dwukrotnie kliknąć klienta.
KPI, filtry, lista i dotychczasowy panel VexAI skrzynki pozostają.

## Pełna karta według nowej referencji

U góry: numer z kopiowaniem pełnego ID, data/kanał/login oraz cztery wspólne
kafelki KPI — płatność, realizacja, liczba produktów i wartość zamówienia.
Po lewej karty Kupujący, Dostawa, Płatność. Na środku wszystkie pozycje
z nazwą, SKU, ceną jednostkową i ilością oraz szczegóły zamówienia.
Po prawej podgląd wczytanych wiadomości. Dłuższe dane i produkty mają własne
przewijanie. Dostępne są odświeżenie, pełny tekstowy podgląd i odłączanie.

„Otwórz rozmowę i szkic” otwiera większy czat tego klienta: tę samą historię,
stronicowanie, szkic odpowiedzi i notatkę. Karta i czat używają jednego
kontrolera. Zamknięcie karty zamyka czat; szkice pozostają w RAM do końca
sesji. Zmiana konta lub wyjście z programu usuwa szkice. Wysyłka pozostaje
wyłączona zgodnie z wcześniejszym wyborem właściciela.

Odczyt nie zawiera zdjęć/EAN produktów, osi historii zdarzeń, dokumentów
czy wyników analizy AI. Karta pokazuje dostępne rzeczywiste dane, a produkty
mają neutralną ikonę. Nie dodano zapisów do Allegro lub migracji baz.
Ręczne odłączenie jest respektowane przy odświeżaniu aktualnej karty;
nowy odczyt podglądu ponownie uruchamia automatyczne dopasowanie.

## Sprawdzenia

Pełne kontrole: 2002 testy zaliczone, 1 pominięty (DPAPI tylko Windows).
Ruff, formatowanie, mypy (250 modułów), 7 kontraktów importów i Bandit poprawne.
Audyt zależności runtime i dev bez znanych podatności. Świeża paczka: 51 testów
nowych kart/podglądu/atomowych powiązań oraz dotychczasowych Wiadomości i
powiązań poprawnych, start całej aplikacji na pustym katalogu danych oraz
metadane 0.102.0.dev0 poprawne. Kod paczki porównany bajtowo z testowanym.
Kontrole Linux/offscreen, obydwa motywy, 1536×1024 i 1366×768.
Prawdziwe konto Allegro i odbiór Windows nie były sprawdzane.
