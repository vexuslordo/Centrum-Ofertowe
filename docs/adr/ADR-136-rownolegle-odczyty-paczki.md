# ADR-136 — Ograniczone równoległe odczyty przygotowania paczki

Status: wymaganie właściciela zatwierdzone poleceniem „działamy” po wskazaniu brakującej ograniczonej równoległości GET. Wdrożenie robocze, bez nowej paczki.

Wspólny przypadek użycia przygotowania paczki wykonuje do trzech zadań odczytu naraz i zwraca plany według indeksów źródłowych. Kolejka zadań jest ograniczona do tego samego limitu. Brak lub anulowanie wyniku nie przesuwa danych innych produktów i nie daje gotowości niesprawdzonej pozycji.

Konkretne API deklaruje kontekst bezpiecznych odczytów. Kontekst jest lokalny dla wątku; transport odrzuca w nim wszystkie metody inne niż GET. Adaptery bez tej deklaracji zachowują ścieżkę sekwencyjną. Istniejące przypadki użycia doboru/walidacji pozostają właścicielem reguł.

Anulowanie i zmiana sesji są sprawdzane przed kolejnym zadaniem i GET. Wspólny błąd dostępu, limitu lub serwera zatrzymuje partię bez ponawiania. Bieżące żądania kończą się z istniejącymi timeoutami. Błędy danych pojedynczych produktów nadal są lokalnymi błędami planu.

Cache kategorii i parametrów ma blokady kluczy oraz krótką ochronę zmian pamięci. Zestaw blokad i same cache są ograniczone. Końcowa walidacja przed zapisem nadal odświeża metadane. Tworzenie ofert, wysyłka obrazów i rejestr zapisów nie są równoleglone.

Nie powstaje nowy model biznesowy, kolejka trwała, schemat SQLite ani zależność. Testy obejmują rzeczywisty adapter HTTP ze sztucznym transportem, trzy równoczesne odczyty, różne kategorie, kolejność i przerwanie oraz brak zapisów Allegro. Instrukcja: docs/ROWNOLEGLE_ODCZYTY.md.
