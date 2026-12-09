# 0.92 — wyszukiwanie i akcje w Szczegółach wysyłki

Kontynuacja pracy właściciela 02.12.2026 po0.91.2. Szczegóły wysyłki dużej paczki mają teraz osobną kolumnę ID Allegro, wyszukiwarkę i akcje zaznaczonych pozycji. Porównania danych i ochrona przed duplikatami pozostają bez zmian.

## Użycie

W przygotowanej paczce wybierz Szczegóły wysyłki. Domyślnie widoczne są pozycje wymagające uwagi; filtr Wszystkie oferty pokazuje również pozostałe. Wyszukiwanie obejmuje SKU, ID Allegro, status i fragment pełnego powodu, bez rozróżniania wielkości liter. Zaznacz widoczne obejmuje tylko aktualny wynik filtrów. Licznik pokazuje liczbę widocznych i zaznaczonych pozycji. Nadal widoczne zaznaczenia pozostają po zmianie filtra; brak dopasowań wyłącza akcje wierszy.

**Kopiuj ID Allegro** kopiuje prawidłowe ID zaznaczonych pozycji, po jednym w wierszu, bez powtórzeń. Brakujące lub nieprawidłowe ID są pomijane, z informacją o liczbie takich pozycji. **Kopiuj szczegóły** kopiuje konto/środowisko, SKU, ID, stan, pełny powód i wskazówkę dla zaznaczonych pozycji. Schowek jest zmieniany dopiero po kliknięciu; nic nie jest wysyłane do innych osób, zapisywane do pliku ani logowane przez te akcje. Konto/środowisko są widoczne także w nagłówku okna; tokeny sesji nie są przekazywane do tego widoku.

**Przejdź do pozycji** jest dostępne przy jednej zaznaczonej pozycji. Zamyka raport i wskazuje ten sam indeks w głównej paczce, przewijając tabelę. Czyści filtr gotowości oraz wyszukiwarkę i chipy w osadzonym centrum, aby wybrana pozycja była widoczna. Nie edytuje danych i nie tworzy oferty. Przy wielu zaznaczonych pozycjach można kopiować dane; nawigacja do jednego wiersza pozostaje wyłączona.

Okno prezentuje niezmienny podgląd wyników z chwili otwarcia. Jeśli odczyt/wysyłka działa w tle i wyniki się zmienią, zamknij i ponownie otwórz Szczegóły, aby zobaczyć aktualny raport. Wyszukiwanie i kopiowanie nie zmieniają wyboru w głównej paczce. Zmiana tego wyboru następuje dopiero po jawnej nawigacji lub kontroli blokad.

Dotychczasowe Sprawdź blokadę i ponów zachowuje osobny workflow, sprawdzenie wcześniejszych prób i potwierdzenie. Nie jest akcją ponownego odczytu ani nawigacją. Odczyt wyników nadal uruchamia się przez Sprawdź wyniki w przygotowaniu. Nie wysyłaj ponownie istniejących szkiców tylko z powodu ostrzeżenia o danych.

## Dane i weryfikacja

Brak migracji katalogu13/biblioteki1, zmian porównań, rejestru prób, danych producentów, produktów i ustawień kanałów. Szukanie i kopiowanie działają lokalnie bez nowych zadań/API. Przejście może uruchomić zwykłe odświeżenie prezentacji wybranej pozycji; nie zleca publikacji lub zapisu oferty. Flagi producentów, GPSR i wspólna wysyłka kanałów zachowane.

Testy filtrowania i mapowania indeksów, wielokrotnego wyboru, schowka, braku ID i braku wyników. Nawigacja także przy ukrytym wierszu w centrum, zachowanie zakresu starej kontroli blokad oraz brak zadań przy kopiowaniu/wyszukiwaniu. Oba motywy i różne szerokości natywnego okna. Pełna regresja i audyt na danych syntetycznych, bez rzeczywistych żądań do konta użytkownika. Odbiór Windows pozostaje do sprawdzenia na urządzeniu właściciela.
