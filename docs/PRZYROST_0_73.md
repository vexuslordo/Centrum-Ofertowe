# 0.73 — jedno centrum przygotowania ofert i wyniki per SKU

## Układ

Nowe oferty nie mają już podzakładek Wczytaj paczkę / Oferty z paczki.
Wczytaj paczkę, zapis lokalny i dodatkowe działania są w górnym pasku.
Poniżej: pięć KPI, ustawienia po lewej, tabela pośrodku, szczegóły i walidacja
po prawej oraz postęp i akcje na dole. Zachowano paletę i typografię VexLab.

Wczytanie ZIP pozostaje tym samym odczytem. Przy połączonym koncie ustawienia
przygotowania pojawiają się automatycznie w tym samym widoku. Samo wczytanie
nie sprawdza oferty w API i nie wysyła POST. Bez połączenia pozostaje podgląd
oraz dotychczasowa akcja przygotowania/połączenia konta.

Lewy panel zawiera rzeczywiste, dotychczasowe kontrolki: walutę, ilość,
producenta, dopasowanie produktu, GPSR, VAT, przelicznik i masową edycję.
Import profilu i zaawansowane mapowanie są dostępne w tym samym lewym panelu,
bez osobnego okna konfiguracji. Po przygotowaniu ukrywa się sekcja importu.
Wczytanie innej paczki zastępuje bezczynne przygotowanie; anulowanie wyboru
pliku zachowuje obecną partię. Podczas wysyłki wczytanie kolejnej jest blokowane.

Checkboxy odzwierciedlają dotychczasowe zaznaczenie wierszy, obsługują mysz,
spację i nagłówek wszystkich widocznych. Nie istnieje drugi zbiór wybranych SKU.
Filtry nadal ograniczają widoczny zakres zgodnie z potwierdzeniem wysyłki.
Tytuł, SKU i EAN są razem; status jest kolorową odznaką. ID zapisanej oferty
jest w prawym panelu i raporcie; dane oryginalnej kolumny zachowano.

KPI pokazują faktyczną gotowość do szkicu, problemy oraz plany zgłoszenia
nowych produktów. Nie udają potwierdzonej publikacji lub braku produktu
w katalogu. Dane nieobjęte dotychczasową walidacją pozostają neutralne.
Zapisz źródłową paczkę lokalnie jednoznacznie zachowuje źródłowe dane ZIP.

## Błąd jednej oferty

Błąd jednej pozycji nie zatrzymuje niezależnych ofert: Do poprawy dla danych
lub zdjęcia, Odrzucono dla odrzucenia Allegro, Do sprawdzenia dla niepewnego
odczytu / blokady wcześniejszej próby. Kolejne SKU są przetwarzane dalej.
Wyniki i pełne przyczyny pozostają w filtrach, panelu i eksporcie raportu.

Niepewna pozycja nie jest automatycznie ponawiana. Rejestr prób i potwierdzone
ID są zachowane. Sprawdź wyniki wysyłki nie tworzy nowych szkiców.
Utrata wspólnego dostępu, limit konta, awaria Allegro/bazy/rejestru lub
niepewna odpowiedź na nowy POST zatrzymują dalsze zapisy, z wynikiem Wstrzymano
i przyczyną. Operator może też zatrzymać serię; zmiana konta nadal ją blokuje.

Katalog lokalny pomija wadliwe zdjęcia i konflikty danych konkretnych SKU,
zapisując poprawne pozycje w jednej transakcji i z jedną kopią bezpieczeństwa,
zamiast tworzyć kopię bazy dla każdej oferty. Zwykły import pozostaje atomowy.
Limity lokalnej partii 500 produktów i 128 MiB są zachowane. Brak migracji.

## Organizacja kodu i sprawdzenie

Układ, osadzenie i checkboxy są osobnymi komponentami GUI. Przebieg serii
wydzielono do przypadku użycia bez Qt; nie skopiowano logiki tworzenia szkicu.
Wspólny zapis produktu obsługuje atomowy import i nową ścieżkę częściową.
API Allegro, istniejące DTO i potwierdzenia zachowano.

Testy obejmują rzeczywisty ZIP → ustawienia bez przełączania zakładek i bez
POST, checkboxy/klawiaturę, filtry, blokadę ustawień podczas pracy, powrót
z innych modułów, per-SKU błędy i kontynuację, nieponawianie niepewnych prób,
jedną kopię, rollback danych i awarię bazy. Oba motywy sprawdzono na danych
syntetycznych przy 1366×768, 1920×1080, 2560×1440 i 3440×1440.
Kontrole Linux/offscreen nie zastępują odbioru na Windows.

## Środowisko testowe Qt

W tej sesji Linux/PySide6 6.12 zbiorczy proces pytest kończył się SIGSEGV
w istniejącym teście masowej edycji 2375 produktów. Poprzednia paczka 0.72
odtworzyła ten sam błąd. Test modułu uruchomiony samodzielnie przechodzi.
Nie pominięto testów: weryfikację wykonuje się z osobnym procesem na moduł GUI
i jednym procesem dla pozostałych testów. Kontrole statyczne pozostają pełne:

```sh
python scripts/check.py --osobne-procesy-gui
```

Tryb domyślny jest zachowany. Izolacja nie zmienia testów ani programu; oddziela
stan procesu Qt między modułami. Awaria zbiorczego procesu nie jest uznawana
za udane uruchomienie kontroli. Odbiór na Windows nadal wymaga sprawdzenia.
