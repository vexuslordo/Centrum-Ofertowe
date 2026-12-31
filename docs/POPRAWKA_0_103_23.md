# VexLab 0.103.23 — powody odmów i kontrola pól aktualizacji

Wydanie na polecenie „porpsze paczkę”, obejmujące całość 0.103.22.

- HTTP422 odczytu operacji aktualizacji jest pokazywane jako Błąd aktualizacji
  z konkretnym powodem i polem z odpowiedzi Allegro. Program nie ukrywa odmowy
  pod ogólnym niepotwierdzonym wynikiem. Nie ponawia PATCH automatycznie.
- Nowe próby aktualizacji zapisują skróty konkretnych pól, zamiast polegać
  wyłącznie na całej odpowiedzi GET. Pomijane są techniczne metadane odczytu.
- Kontrola obejmuje tytuł, opis, kolejność i tożsamość galerii, cenę/walutę,
  ilość/jednostkę oraz chronione ID, publikację, produkt/GPSR i pozostałe
  kluczowe ustawienia. Różniące się pola są nazwane w komunikacie.
- Dopuszczone są tylko techniczne różnice formatu: CRLF/końcowe białe znaki
  tekstu, format liczby i rendycja tego samego identyfikatora zdjęcia Allegro.
  Inne zdjęcie/host, kolejność lub zmiana treści nie są ignorowane.
- Przy odmowie operacji GUI zatrzymuje automatyczne odczyty tej pozycji.

Starsze próby nie mają odcisków poszczególnych pól: pozostają pod historyczną
kontrolą i nie są automatycznie uznawane za udane ani odblokowywane.
Po uruchomieniu wybierz Sprawdź wyniki aktualizacji dla wcześniejszych prób.
Ta paczka nie potwierdza, że zgłoszone oferty zostały zmienione na Twoim koncie.

Opcjonalne pole `pola` w technicznym JSON zawiera wyłącznie nazwy i skróty,
bez treści ofert i sekretów. Starsze rekordy są czytane bez migracji. Nie wracaj
do starszego programu przy oczekujących nowych zapisach. Nie usuwaj rejestrów.
Brak migracji SQLite i nowych zależności. Szczegóły: ADR-139.

Weryfikacja: 1438 testów poza GUI zaliczone, DPAPI pominięty na Linux;
27 testów GUI zaliczone. Ruff, formatowanie, mypy, siedem kontraktów importów,
Bandit i diagnostyka zaliczone. Testy syntetyczne Linux/offscreen, bez zapisów
na Allegro i natywnego testu Windows. ZIP źródeł z launcherem, nie instalator.
