# 0.84.3 — zatrzymanie przez błąd lokalnego katalogu

Zgłoszenie właściciela 24.11.2026: cała paczka ma Wstrzymano / Nie wysłano z ogólnym błędem lokalnego katalogu. Nie potwierdzono przyczyny awarii na urządzeniu właściciela: stary komunikat nie odróżniał przyczyn, a dostępu do jego bazy nie uzyskano.

Adapter rozróżnia teraz zajętą bazę, brak miejsca, brak uprawnień, brak dostępu do pliku, błąd dysku i nieprawidłowy plik bazy. Używa bezpiecznych komunikatów na podstawie kodów SQLite/errno, bez SQL, treści rekordów i ścieżek. Rozszerzone kody SQLite sprowadzane są do głównej kategorii. Błędy tworzenia kopii przed zapisem produktów wskazują wprost ten etap. Nie zmieniono reguł transakcji, obowiązku kopii przy włączonym zapisie ani ochrony danych.

Tylko dla Wstrzymano z komunikatem Nie wysłano: Błąd zapisu katalogu lokalnego wskazówka prowadzi do checkboxa zapisu lokalnego. Operator może naprawić przyczynę lub jawnie odznaczyć zapis produktów i ponownie potwierdzić wysyłkę. Program nie odznacza opcji sam. Przycisk wskazówki jedynie ustawia fokus, nie wysyła i nie zmienia wyboru. Gotowe plany pozostają, utworzone/niepewne ID oraz rejestr bezpieczeństwa mają pierwszeństwo przed treścią komunikatu. Pozostałe przypadki wstrzymania zachowują dotychczasowe wskazówki.

Testy na danych syntetycznych: brak miejsca podczas kopii nie zapisuje produktów ani producenta i nie wykonuje POST. Jawne wyłączenie zapisu po tej awarii pozwala po potwierdzeniu utworzyć dokładnie jeden szkic bez zapisu produktów. Przetestowano bezpieczną klasyfikację kodów, brak ujawnienia treści wyjątków i pierwszeństwo ochrony istniejących/niepewnych wyników. Brak dowodu usunięcia przyczyny na urządzeniu właściciela bez nowego komunikatu.

W trakcie sprawdzania właściciel potwierdził włączony zapis lokalny oraz zgłosił ten sam ogólny komunikat przy usuwaniu produktów. Bezpieczna klasyfikacja obejmuje wspólny adapter katalogu, więc szczegółowy powód będzie widoczny również przy usuwaniu. Nie jest to dowód jednej konkretnej przyczyny; nie zmieniamy danych, uprawnień ani struktury bazy w ciemno.
