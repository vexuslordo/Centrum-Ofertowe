# 0.85 — czytelniejsza wysyłka szkiców Allegro

Polecenie właściciela 30.11.2026: wysyłka szkiców ma być bardziej funkcjonalna i intuicyjna. Zachowany obecny układ jednej zakładki, wszystkie moduły, zakresy wyboru i zabezpieczenia. Nie wprowadzono nowych operacji API, publikacji do sprzedaży, migracji ani zapisów danych.

## Przed wysyłką

Potwierdzenie pokazuje konto/środowisko, liczbę pozycji w zakresie, liczbę nowych szkiców do wysłania i pomijanych pozycji, walutę, tryb zapisu lokalnego oraz zaplanowany przelicznik cen. Nowe definicje produktów, przelicznik i automatyczny dobór liczone są tylko dla rzeczywiście gotowych pozycji do wysłania, bez ponownego wliczania już utworzonych lub zablokowanych. Podsumowanie nadal wymaga jawnego potwierdzenia z domyślnym Nie.

Przycisk wysyłki ma tooltip zakresu: zaznaczenie albo widoczne pozycje. Gdy nie ma gotowych w tym zakresie lub brakuje producenta przy włączonym zapisie lokalnym, przycisk nie sugeruje dostępnej wysyłki. Wyłączony zapis lokalny nie wymaga producenta.

## W trakcie

Ten sam pojedynczy pasek prezentuje kolejno zapis produktów lokalnych, tworzenie szkiców Allegro, ustawianie przelicznika i potwierdzanie wyników. Przelicznik ma własny licznik reguł i wyjaśnienie, że nie tworzy ofert ponownie. Licznik dotyczy danego etapu; numer pozycji w paczce nadal wskazuje bieżące SKU. Nie ma dodatkowego paska ani spinnera.

Nie pokazujemy zerowych odznak gotowości/GPSR/parametrów/EAN podczas wysyłki, przelicznika i odczytu oraz przy prezentacji wyniku paczki. W przygotowaniu odznaki pozostają. Zatrzymaj serię natychmiast zmienia się na Zatrzymywanie… i wyłącza kolejne kliknięcia. Komunikat wyjaśnia oczekiwanie na bieżące żądanie oraz zachowanie już wysłanych szkiców. Nie próbujemy cofać żądań ani usuwać ofert.

## Wynik i dalsze działanie

Utworzone oznacza potwierdzone szkice z ID; gotowe dane nie są liczone jako utworzone. Podsumowanie rozróżnia niepewne wyniki, odrzucone, niewysłane, już istniejące oferty i niepotwierdzone ustawienia. Szkic do poprawy z ID jest liczony jako utworzony, ale osobno wskazany jako wymagający uzupełnienia w Allegro, bez zachęty do ponownej wysyłki. Gotowe, jeszcze niewysłane oraz Pominięto należą do niewysłanych, a nie do niepewnych żądań. Techniczne stany i blokady pozostają bez zmian.

Stopka po operacji pokazuje wynik całej paczki: liczbę utworzonych szkiców zamiast 0 gotowych. Osobne tekstowe podsumowanie opisuje zakres ostatniej operacji. Wynik procentowy nie jest podszywany pod postęp trwającej wysyłki — etykieta brzmi Wynik. Po zakończeniu przygotowania stopka wraca do odznak przygotowania.

Sprawdź wyniki (N) pokazuje liczbę niepewnych wyników/ustawień w bieżącym zaznaczeniu lub widocznym zakresie. Przy zerze podpowiada zmianę zaznaczenia/filtra. Jest to odczyt istniejących wyników, bez ponawiania POST. Menu Działania odzwierciedla stan i licznik przycisku. Po operacji komunikat kieruje do potwierdzenia niepewnych wyników, poprawy błędów albo informuje o zakończeniu i osobnej publikacji do sprzedaży.

## Weryfikacja

Testy syntetyczne obejmują zakres potwierdzenia, pomijanie istniejących ID, nowe produkty i przelicznik, jeden pasek, odrębny licznik przelicznika, wynik zamiast gotowości, zakres odczytu, brak POST podczas prezentacji/odczytu przygotowania, natychmiastowe zatrzymanie i powrót odznak. Przegląd zrzutów natywnego GUI: motywy ciemny/jasny, 1366×768 i 1920×1080. Brak testów wysyłających rzeczywiste oferty. Natywna akceptacja Windows pozostaje do wykonania na urządzeniu użytkownika.
