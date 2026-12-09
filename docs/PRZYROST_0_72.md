# 0.72 — przygotowanie Allegro w zakładce Nowe oferty

Polecenie właściciela z 20.11.2026: przenieść przygotowanie ofert do Nowych ofert,
ponieważ podgląd i oddzielne okno mają podobne funkcje. Zachować Clean Code.

## Jeden widok

Po wybraniu Przygotuj szkice do wysyłki ustawienia i obsługa Allegro pojawiają się
w tej samej zakładce. Widać jedną tabelę: istniejącą tabelę przygotowania,
z wielokrotnym wyborem, wynikiem, ID Allegro i ilością. Tytuł i SKU są dwuliniowe.
Nad nią pozostają KPI, szybkie filtry oraz wyszukiwanie. Nie powstaje osobne okno.

Ustawienia paczki można zwinąć. Na mniejszej wysokości są początkowo zwinięte;
przycisk Ustawienia paczki udostępnia walutę, ilość, producenta, produkt Allegro,
parametry, GPSR, VAT i przelicznik. Po prawej Walidacja pokazuje te same dane,
kontrole oraz oryginalny komponent pełnego powodu i następnej akcji.
Na węższym ekranie panel można rozwinąć przyciskiem Walidacja.

Sprawdź paczkę, Utwórz szkice, poprawianie, sprawdzanie wyników, duplikaty,
nowa próba, raporty i zatrzymywanie serii zachowują dotychczasową obsługę.
Zmiana modułu w nawigacji pozwala pracować dalej; przycisk powrotu do operacji
przenosi do Nowych ofert. Nie tworzy ponownie przygotowania.

Zakończ przygotowanie zamyka bieżące przygotowanie i przywraca podgląd ZIP.
Podczas operacji zachowano dotychczasowe zatrzymanie i oczekiwanie na wynik.
Wczytanie innej paczki i utworzenie ręcznej oferty wymagają zakończenia obecnej
partii. Pozostałe moduły są nadal dostępne.

## Dane i zakres

KPI, panel i filtry korzystają z aktualnych danych przygotowania, również po
poprawkach, zamiast porównywać je z niezmienionym źródłem ZIP. Dane źródłowe
pozostają dostępne po zakończeniu. Zapisz źródłową paczkę lokalnie jednoznacznie
zapisuje ZIP przed poprawkami. Podgląd pokazuje aktualny wybrany wiersz.

Szybkie filtry i wyszukiwanie są składane z istniejącym filtrem wyników przy
każdym odrysowaniu tabeli. Ukryte pozycje nie należą do dotychczasowego zakresu
wysyłki. Zachowano regułę: zaznaczone widoczne albo widoczne, jeśli nic nie
zaznaczono; ostateczny zakres i konto nadal wymagają potwierdzenia.

## Organizacja kodu i zgodność

OsadzonePrzygotowanie odpowiada wyłącznie za osadzenie, układ i odłączenie
widgetów. Nie kopiuje tworzenia szkiców, walidacji ani obsługi wyników.
Wykorzystuje rzeczywiste istniejące kontrolki i ich oryginalne połączenia.
Opcjonalny filtr prezentacji jest częścią GUI; bez osadzenia dotychczasowy
dialog zachowuje działanie. Konfiguracje aplikacji bez strony paczek zachowują
poprzedni sposób otwierania przygotowania.

Nie zmieniono API, DTO, serwisów, komend, rejestru prób, potwierdzeń,
blokad duplikatów i niepewnych wyników, kont ani danych użytkownika.
Brak migracji. Nie dodano automatycznej publikacji ani automatycznego POST.

Regresje obejmują brak osobnego okna, jedną widoczną tabelę, rzeczywiste
sprawdzenie paczki bez POST, aktualizację poprawionych danych, trwałość filtrów
przy przebudowie wyników, zakres wysyłki, zakończenie i przywrócenie podglądu.
Zrzuty obu motywów sprawdzono przy 1366×768, 1920×1080, 2560×1440 i 3440×1440.
Kontrole Linux/offscreen nie zastępują odbioru aplikacji na Windows.
