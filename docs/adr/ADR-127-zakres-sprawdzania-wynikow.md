# ADR-127 — tylko wyniki wymagające sprawdzenia

Status: zaakceptowane poleceniem właściciela, 04.12.2026.

Zgłoszenie: otwierają się wszystkie oferty przy sprawdzaniu; operator chce
pracować tylko nad pozycjami wymagającymi kontroli. Screenshot wskazuje
Szczegóły wysyłki, z ogólnym widokiem Wymagające uwagi.

## Ustalenie

Przycisk Sprawdź wyniki wyświetlał licznik niepewnych stanów, ale wywoływał
wspólny koordynator wysyłki/odczytu z całym zaznaczonym lub widocznym zakresem.
Odczytywał więc także potwierdzone szkice. Przy włączonym PrestaShop mógł
również wejść w koordynację obu kanałów, choć licznik obejmował Allegro.

## Zmiana

Doprecyzowanie właściciela w tym samym zadaniu: opcje pod prawym przyciskiem
myszy, dla jednego lub dowolnej liczby produktów zaznaczonych kwadracikami.
Liczba 5 została wyraźnie wskazana jako przykład, nie limit.

Dedykowana akcja przycisku i pomocy wiersza zawęża bieżący zakres do
istniejącego STANY_DO_SPRAWDZENIA: Wymaga sprawdzenia, Wynik nieznany,
Przetwarzanie i Utworzono — sprawdź ustawienia. Używa istniejącego przypadku
SprawdzWynikiSzkicow z ADR-118, tylko odczyt Allegro. Licznik i wykonany
zakres są zgodne. Pozycje ukryte przez filtry i niezaznaczone przy jawnym
wyborze nie rozszerzają zakresu. Brak pozycji nie uruchamia zadania.

Odczyt nie zleca wysyłki PrestaShop, nie tworzy szkiców i nie odblokowuje
ponowienia. Pozostałe wyniki zachowane z dotychczasowymi ID. Kontrola sesji,
planu/SKU/konta, zatrzymanie i nieznany wynik z istniejącego przypadku użycia
pozostają bez zmian. Jawny odczyt wskazanych pozycji z raportu nadal jest
dostępny także dla potwierdzonych wyników, jeśli operator wybrał Wszystkie.

Szczegóły wysyłki z pozycjami do kontroli otwierają się z filtrem Do sprawdzenia zamiast
szerszego Wymagające uwagi. Wszystkie oferty i Wymagające uwagi dostępne
osobno; odrzucenia wymagają poprawy, a nie ponownego potwierdzenia zapisu.
Gdy brak niepewnych wyników, widok Wymagające uwagi nadal pokazuje błędy do poprawy.
Zaznacz widoczne obejmuje tylko aktualny wynik filtra. Nie zmieniamy ani
nie ukrywamy źródłowych statusów dla pozornego sukcesu. Gdy wszystkie wyniki
są niepewne, widok Do sprawdzenia nadal pokazuje wszystkie te pozycje.

Zmiana wyłącznie prezentacji i wyboru istniejącego przypadku użycia.
Bez migracji, zmian danych użytkownika, domeny, rejestru prób i porównań pól.
Starsza metoda koordynatora pozostaje do jawnych operacji kanałów.

## Sprawdzenie

GUI: mieszana paczka, wybór jednego wiersza, ukryty wiersz, brak pozycji,
stan zajęty, dokładna lista SKU przekazanych do odczytu i zachowanie innych
wyników; raport otwierany w wąskim filtrze, jawne przełączenie wszystkich;
Allegro/PrestaShop bez przypadkowego odczytu sklepu i bez POST.
Testy regresji odczytu zaznaczonych, kopiowania/eksportu i wysyłki zachowane.
Dane testowe syntetyczne, bez prywatnych kont.

## Menu zaznaczonych produktów

PPM na zaznaczonym wierszu zachowuje cały zestaw zaznaczeń/checkboxów,
PPM poza zestawem wybiera wskazany wiersz; puste miejsce nie otwiera operacji
na całej paczce. Menu z klawiatury zachowuje wybór. Checkboxy i wybór wierszy
są tym samym modelem; nie tworzymy drugiej listy zaznaczeń.

Menu pokazuje licznik i trzy opcje: Sprawdź zaznaczone wyniki,
Sprawdź blokadę i ponów, Szczegóły zaznaczonych wyników. Zakres jest uchwycony
przy otwarciu menu. Pierwsza opcja to jawny odczyt dokładnie wskazanych pozycji,
także potwierdzonych, przez ten sam port co odczyt zaznaczonych z raportu.
Różni się celowo od głównego przycisku, który pomija pewne wyniki.
Menu nie zleca wysyłki lub automatycznego odblokowania. Druga opcja używa
istniejącej kontroli i potwierdzania nowej próby. Raport z menu otrzymuje
niezmienny zbiór indeksów: nawet filtr Wszystkie nie pokazuje innych ofert.
Brak planu, trwające zadanie lub zmieniona sesja wyłącza akcje.

Dodatkowe testy rzeczywistych zdarzeń Qt: checkboxy i PPM dla 1/5/8 pozycji,
PPM poza wyborem, puste miejsce, klawiatura, zmiana wyboru po otwarciu menu,
stan zajęty oraz maska indeksów raportu. Bez ograniczenia zakresu do pięciu.
