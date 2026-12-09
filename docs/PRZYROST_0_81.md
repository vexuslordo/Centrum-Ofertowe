# 0.81 — dopracowany widok wiadomości Allegro

Polecenie właściciela 23.11.2026: dopracowanie działającej zakładki.
Zakres to prezentacja i UX. API, uprawnienia, pobieranie stron, przechowywanie
danych wyłącznie w RAM oraz dostęp przez zamówienie pozostają bez zmian.

## Widok

- Czytelny nagłówek i trzy wspólne, kompaktowe KPI z kolorowymi ikonami.
  Rozmowy oraz nieprzeczytane dotyczą pobranej strony skrzynki, wiadomości
  dotyczą pobranej strony wybranej rozmowy. Brak odczytu to „—”, pusta
  odpowiedź to 0. Nie przedstawiamy tych wartości jako sum całego konta.
- Lista rozmów: inicjały, login, data ostatniej wiadomości, polska etykieta
  przeczytania i cyjanowy znacznik. Aktywny wątek ma akcent po lewej;
  obsługa klawiatury, fokus i wybór nadal korzystają z istniejącej listy.
- Filtr loginu z możliwością szybkiego wyczyszczenia. Filtr dotyczy tylko
  bieżącej strony i nie zmienia źródłowych KPI tej strony.
- Osobne bloki wiadomości z autorem, rolą rozmówcy/konta, tematem,
  datą w lokalnej strefie systemowej i polską etykietą statusu.
  Nieznany status pozostaje wyświetlany jako kod źródłowy.
- Rozdzielone tła korespondencji rozmówcy i własnego konta, właściwe
  kontrasty obu motywów, czytelniejsze odstępy oraz komunikaty pustego widoku.

## Treść i prywatność

Formatowanie HTML pochodzi wyłącznie z szablonu programu. Tekst, temat,
autorzy, nazwy załączników i nieznane statusy są escapowane. Znaczniki
przesłane w wiadomości widać jako zwykły tekst. Widok blokuje otwieranie
linków i ładowanie zasobów. Załączniki nadal wyłącznie jako nazwy.
Kopiowanie tekstu pozostaje dostępne. Zmiana konta lub zamknięcie czyści
zarówno dokument, jak i dane potrzebne do ponownego renderowania motywu.

Nie dodano wysyłania wiadomości, oznaczania ich przeczytania ani nowych
żądań API. Paginacja i odrzucanie spóźnionych odpowiedzi pozostają aktywne.

## Weryfikacja

Testy zakresu KPI, braku zmian liczników po filtrowaniu, czyszczenia danych,
escapowania HTML i blokowania zasobów; dotychczasowe testy paginacji,
uprawnień, zmian konta i zakładek. Pełne kontrole projektu, audyt zależności,
czysta instalacja i renderowanie obu motywów przy czterech rozdzielczościach.
Testy wyłącznie z syntetycznymi danymi; ręczny odbiór Windows/DPI pozostaje
po stronie użytkownika.
