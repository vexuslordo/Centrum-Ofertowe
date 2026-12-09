# 0.80 — odczyt rozmów Allegro w programie

## Jak uruchomić

1. W konfiguracji aplikacji Allegro udostępnij `allegro:api:messaging`.
2. VexLab → Integracje → Allegro: zaznacz **Odczyt wiadomości**,
   użyj **Zmień uprawnienia** i ponownie potwierdź zgodę w Allegro.
3. W Zamówieniach wybierz zamówienie i kliknij **Wiadomość**.
4. Wybierz rozmowę, aby odczytać wiadomości. Lista i rozmowa mają osobną
   paginację oraz jawne odświeżanie. Wiadomości są od najnowszych.

Filtr loginu kupującego działa **tylko na bieżącej stronie 20 rozmów**.
Można go wyczyścić i przejść do dalszych stron. Publiczne API nie pozwala
wyszukać w tym widoku konkretnego zamówienia: jedna rozmowa może dotyczyć
wielu zakupów. Brak wyników na stronie nie oznacza braku innych rozmów.

Allegro nadaje scope obejmujący odczyt i zapis, ale VexLab używa go teraz
wyłącznie do odczytu. Otwieranie rozmów nie oznacza wiadomości jako
przeczytanych na Allegro. Wysyłanie pozostaje następnym etapem roadmapy.
Załączniki pokazujemy jako nazwy, bez pobierania. HTML jest zwykłym tekstem.

Dane pozostają wyłącznie w pamięci otwartego widoku. Zamknięcie i zmiana
konta czyszczą rozmowy, a opóźnione odpowiedzi nie przywracają starych danych.
Nie zmieniono przygotowania ofert, lokalnej bazy ani danych użytkownika.
Stare połączenia mają wiadomości wyłączone do jawnej zmiany uprawnień.

## Weryfikacja

Testy integracji i GUI używają tylko danych syntetycznych. Pełne kontrole
projektu oraz audyt zależności wykonywane przed wydaniem. Renderowanie
obu motywów nie zastępuje ręcznego odbioru Windows/DPI i połączenia Allegro.
