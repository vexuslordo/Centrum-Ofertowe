# VexLab 0.69.0 — modułowy Dashboard

Zakres zatwierdzony przez właściciela 2026-11-20: personalizacja Dashboardu
w istniejącym stylu, bez zmian logiki biznesowej, API, istniejących modeli
odczytu i źródeł danych. Zmieniono wyłącznie GUI, testy i dokumentację.

## Obsługa

Przycisk **Dostosuj Dashboard** otwiera edycję bezpośrednio na tablicy.

- Uchwyt przy tytule służy do przeciągania. Podświetlone pole wskazuje cel;
  upuszczenie umieszcza widżet przed lub za wskazanym panelem. Esc anuluje gest.
  Przy krawędzi widoku działa przewijanie.
- Menu **⋯ → Przesuń wcześniej / później** jest alternatywą dla gestu.
- Rozmiary: 1×1, 1×2, 2×1, 2×2, 3×1, 3×2 i pełna szerokość. Pionowy 1×2
  pozwala zostawić wysoką listę zamówień po prawej. Rozmiar wybiera się w menu
  lub przeciąga narożnik; dopasowanie następuje po puszczeniu.
- **Przypnij** blokuje pozycję i rozmiar. Pozostałe panele omijają zajęte pola.
- **Dodaj widżet** pokazuje bibliotekę ze znacznikami widoczności. Ukryty panel
  zachowuje swój rozmiar i wariant.
- **Resetuj układ** przywraca domyślny układ w podglądzie.
- **Zapisz układ** zapisuje personalizację. **Anuluj** odtwarza ostatni zapis,
  także po resecie, zmianie widoku kart i wyboru skrótów.
- Menu Skrótów pozwala wybrać widoczne przyciski. Dotychczasowe **Moje skróty**
  i **Edytuj skróty** nadal działają. Nowe skróty Zamówienia, Produkty i
  Synchronizacja otwierają istniejące moduły; nie wykonują synchronizacji.
- Zmiana wariantu lub rozmiaru w menu zwykłego widoku włącza tryb edycji,
  aby nadal można było anulować zmianę.

Układ zapisuje się lokalnie w `dashboard.ini` w katalogu danych użytkownika,
w jednej wersjonowanej wartości QSettings. Brak lub uszkodzenie ustawienia
przywraca układ początkowy. Nowe panele są dołączane bez usuwania zapisanych.
Migracja pierwszego uruchomienia respektuje starą kolejność/ukrycie sekcji.
Reset przywraca układ fabryczny. Błąd zapisu pozostawia edycję otwartą.
Plik zawiera wyłącznie preferencje UI, bez zamówień, kontaktów lub sekretów.
Nie zmieniono SQLite, schematu ani `PreferencjePowloki`.

## Widżety i dane

Obecne panele pozostają dostępne: KPI, sprzedaż i przychód, integracje,
alarmy, top produkty, ostatnie zamówienia, kolejka/status systemu, magazyn,
aktywność, AI i skróty. KPI są zbiorczym panelem z siedmioma dotychczasowymi
kafelkami. Każdy panel ma ikonę, tytuł, menu i kontrolki edycji.

**Ostatnie zamówienia** to wirtualizowana lista malowanych kart, bez DataGrid
lub zestawu widżetów dla każdego rekordu. Warianty Lista/Karty zapisują się
w układzie. Kolejność, limit 20, zakres i waluty pochodzą z dotychczasowego
podsumowania. Pola podstawowe obejmują źródło, numer, klienta, kwotę, status
i datę zakupu. Szczegóły Allegro wzbogacają prezentację o produkt, SKU,
dostawę i miniaturę przez istniejący czytnik/cache. Odczyt zdjęć w tle,
wyłącznie dla widocznych kart, do czterech na porcję, cache RAM do 128.
Spóźnione wyniki po zmianie sesji lub raportu są odrzucane. Nie dodano API.

Kliknięcie lub Enter na Allegro otwiera istniejącą listę, filtruje po numerze
oraz wybiera właściwe zamówienie, aby działania panelu dotyczyły tego rekordu.
PrestaShop otwiera obecny moduł PrestaShop. Obecny podgląd PrestaShop nie
zawiera nazwy produktu, miniatury ani dostawy; karta jawnie sygnalizuje brak
pól i pokazuje dostępne dane. Nie dopowiadamy danych z innego kanału o tym
samym numerze. Zmiana konta usuwa kontekst szczegółów i obrazów z podglądu.

**Szybkie KPI** korzystają z istniejącego `podsumuj_zamowienia` dla dzisiaj,
7 i 30 dni, z zachowaniem kompletności odczytu i oddzielnych walut.
Średni koszyk pozostaje niedostępny: obecny model nie udostępnia takiego
wskaźnika. Nie dodano nowego obliczenia biznesowego w GUI.

Alarmy nadal wskazują rzeczywiste braki zdjęć/EAN/producenta/opisu i błędy
importu. Niedostępne dane synchronizacji, magazynu, marży, trendów i wykresu
nie są zastępowane przykładowymi liczbami ani fikcyjnym stanem sukcesu.
Odświeżanie w menu wykorzystuje istniejący odczyt zamówień; dla paneli bez
odrębnej operacji jest niedostępne. Harmonogramy integracji pozostają bez zmian.

## Siatka i dostępność

Siatka ma 1, 2 lub 3 kolumny zależnie od dostępnego obszaru. Szerokie panele
zwężają się tymczasowo, zachowując zapisany rozmiar i kotwice przypięcia.
Zwiększenie okna odtwarza układ. Brak nakładania paneli; niedopuszczalne
przeciągnięcia z obcej tablicy lub poza trybem edycji są odrzucane.

Zachowano paletę, fonty, dotychczasowe karty i oba motywy. Wprowadzono
subtelne przejście obramowania 140 ms, bez animowania danych i przesuwania
geometrii na hover. Kontrolki mają nazwy dostępności. Lista obsługuje klawiaturę,
pełne dane są w opisie dostępnym i podpowiedzi. Mniejsze panele mogą zwiększyć
minimalną wysokość, aby nie obciąć istniejących funkcji.

Testy obejmują zapis/odczyt, uszkodzone preferencje, reset/anulowanie, błędy
zapisu, przypięcie, brak kolizji, rzeczywiste zdarzenia drop, warianty listy,
wybór skrótów, rozdzielenie źródeł oraz dotychczasowe zachowanie zamówień.
Syntetyczne zrzuty obu motywów dla 1366×768, 1920×1080, 2560×1440 i 3440×1440
odtwarza `scripts/capture_dashboard_069.py`. Nie są danymi startowymi programu.
Kontrole Linux/offscreen nie zastępują odbioru Windows, DPI i czytnika ekranu.
