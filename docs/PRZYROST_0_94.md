# VexLab 0.94 — wybór całej paczki i eksport wyników

Data: 03.12.2026. Wersja developerska; bez odbioru na Windows.

## Nowy produkt w Allegro

Po „Zaznacz wszystkie” przycisk „Nowy produkt w Allegro…” otwiera wybór
kategorii od razu, nawet bez wcześniejszego kliknięcia pojedynczego produktu.
Przyczyną błędu było wymaganie aktywnego wiersza, którego zaznaczenie całej
listy nie musi ustawiać. Formularz używa teraz zaznaczonego zakresu; pierwszy
zaznaczony produkt dostarcza frazę wyszukiwania, jeśli aktywny wiersz nie należy
do wyboru. Niezaznaczony aktywny wiersz nie otrzymuje kategorii.

Wybór kategorii nadal wymaga decyzji użytkownika. Sam formularz nie wysyła
ofert. Blokady już utworzonych i niepewnych wyników pozostają obowiązujące.

## Eksport wybranych wyników

W „Szczegółach wysyłki” wyszukaj pozycje, zaznacz potrzebne wiersze i wybierz
„Eksportuj CSV…”. Nowy plik zawiera konto, środowisko, SKU, wynik, ID Allegro
oraz pełną informację dla wybranego zakresu. Format: UTF-8 z BOM, średnik,
cytowane pola i ochrona przed interpretowaniem wartości jako formuł arkusza.

Zapis działa w tle. Istniejący plik nie zostanie nadpisany — wybierz nową nazwę.
Eksport nie sprawdza ofert w Allegro i nie wysyła ich ponownie.

## Dane i weryfikacja

Schemat katalogu 13 i biblioteki GPSR 1 bez zmian. Bez nowych kopii bazy.
Testy regresji obejmują pierwsze otwarcie dla 200 zaznaczonych pozycji, aktywny
wiersz spoza wyboru, parametry pierwszego wyboru oraz zapis CSV i obsługę błędu.

## Wygodniejsze GPSR, dostawa i parametry

- Każda sekcja GPSR/dostawy/warunków pokazuje, czego brakuje. Nagłówek podaje
  liczbę uzupełnionych sekcji. Przyciski Wstecz/Dalej prowadzą między zakładkami.
- Zastosowanie niepełnego formularza przechodzi do pierwszego brakującego pola,
  zachowując wpisane dane. Uzupełnienie nie oznacza jeszcze zastosowania.
- Zmiana wartości w masowych parametrach zaznacza pole automatycznie. Odznacz je,
  aby zachować indywidualne wartości. Przycisk „Użyj SKU każdego produktu” ustawia
  osobny numer z paczki jednym kliknięciem.
- Licznik przed zastosowaniem pokazuje zakres zmian. Bez zmian przycisk jest
  nieaktywny. Niezmienione pomijanie EAN zachowuje osobne ustawienie każdej oferty.
- Po zastosowaniu GPSR lub parametrów główny ekran pokazuje potwierdzenie i zakres.
  To zatwierdzenie ustawień w paczce; wysyłka ofert nadal jest osobną czynnością.

Decyzja i granice: [ADR-120](adr/ADR-120-prowadzenie-ustawien-szkicow.md).
