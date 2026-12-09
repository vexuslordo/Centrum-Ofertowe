# 0.71 — czytelność istniejącego widoku Nowe oferty

Na polecenie właściciela z 20.11.2026 rozszerzono wyłącznie GUI podglądu paczki ZIP.
Zachowano oba istniejące kroki: podgląd paczki oraz obecne okno przygotowania Allegro.
Nie zmieniono DTO, ViewModeli, API, serwisów, komend ani dotychczasowych połączeń akcji.

## Obsługa

- Zakładka Oferty z paczki: pięć kart KPI, sześć szybkich filtrów i wyszukiwanie.
- Ta sama tabela: tytuł i mniejsze SKU w jednej komórce, wiersze 76 px,
  oryginalne zdjęcia, EAN, cena źródłowa oraz liczby zdjęć i sekcji.
- Podgląd, Zapisz szkice i Przygotuj Allegro we wspólnym pasku.
  Dostępność tych akcji nadal określa dotychczasowy kod.
- Przycisk Walidacja pokazuje panel wybranego wiersza ze zdjęciem z istniejącej
  pamięci miniatur, danymi, weryfikacją i pełną listą problemów.
- Odnośniki problemów otwierają dotychczasowy podgląd lub ustawiają fokus
  na odpowiedniej akcji istniejącego przygotowania Allegro. Nie wykonują zapisu.
- Pasek postępu pokazuje liczbę gotowych do utworzenia szkicu w całej paczce.
  Publikacja pozostaje osobnym działaniem.

## Znaczenie statusów i zakres działań

Sam ZIP nie zawiera wyników kontroli GPSR, parametrów, kategorii ani VAT.
Przed sprawdzeniem w obecnym przygotowaniu Allegro dane pozostają oznaczone
jako niesprawdzone. Zero zgłoszonych problemów nie oznacza gotowości.

Panel odczytuje istniejące plany i wyniki tylko z aktualnego przygotowania,
dla tej samej sesji i zgodnych pozycji. Nie wykonuje nowych kontroli, żądań API
ani własnej walidacji EAN. Zmiana sesji, zamknięcie przygotowania lub zmienione
dane wykluczają wykorzystanie starego pozytywnego wyniku.
„Gotowe do szkicu” oznacza aktualną możliwość przygotowania szkicu według
istniejącego mechanizmu, a nie potwierdzenie publikacji. Pola nieweryfikowane
przez dotychczasowy plan pozostają neutralne. Potwierdzony zapis i nieznany
wynik mają odrębne etykiety i nie zwiększają licznika gotowych do nowego zapisu.

Filtry zmieniają wyłącznie widoczność wierszy. Zapis lokalny i Przygotuj Allegro
obejmują nadal całą paczkę, zgodnie z dotychczasowymi akcjami. Liczniki dotyczą
całej paczki. Opis zakresu jest widoczny nad tabelą i w podpowiedzi głównej akcji.
Nie zmieniono potwierdzeń, zabezpieczeń duplikatów ani zachowania niepewnych wyników.

## Rozdzielczości i zgodność

Zachowano typografię i kolory istniejącego systemu VexLab, oba motywy i obsługę
klawiaturą. Na mniejszej szerokości panel jest domyślnie zwinięty i dostępny
przez Walidacja, aby pozostawić miejsce tabeli; jego szerokość można zmieniać.
Podgląd całej oferty, opis HTML, sekcje oraz źródłowe dane pozostają dostępne.
Brak migracji i nowych zapisów danych użytkownika.

Kontrole automatyczne obejmują dotychczasowy ekran, brak fałszywej gotowości,
zakres oryginalnej akcji po filtrowaniu, odczyt istniejącego planu bez API
oraz unieważnianie statusów po zmianie sesji i danych. Zrzuty obu motywów
sprawdzono w rozdzielczościach 1366×768, 1920×1080, 2560×1440 i 3440×1440.
Weryfikacja odbywa się na Linux/offscreen; nie zastępuje uruchomienia na Windows.
