# Limit Allegro podczas doboru kategorii — poprawka robocza po 0.103.15

> Opis historyczny: nowsza dyspozycja usuwa automatyczny dobór kategorii. Zobacz [ręczne kategorie](RECZNE_KATEGORIE.md) i ADR-138.

Komunikat „Limit Allegro” oznacza odpowiedź HTTP 429; nie jest dowodem błędnej
kategorii produktu. Poprzednio przypadek użycia przerywał całą operację wyjątkiem,
przez co GUI nie prezentowało propozycji odczytanych przed limitem.

Po poprawce dobór zwraca wcześniej odczytane propozycje oraz oznacza pozostałe
pozycje jako wstrzymane. Użytkownik może zatwierdzić częściowy wynik. Wstrzymane
wiersze zachowują własne kategorie i parametry; nie są traktowane jak odrzucone
propozycje ani jak brak kategorii. Jeśli limit wystąpi na początku, pojawia się
sam komunikat, bez pustego formularza zatwierdzania.

Kolejne kliknięcie doboru pomija już rozpatrzone propozycje tej przerwanej operacji,
również jawnie odrzucone. Zmienione dane pozycji nie są pomijane. Stan kontynuacji
jest lokalny dla okna, nie jest gotowością do zapisu, nie wprowadza nowego schematu.
Po pełnym zakończeniu ponowny jawny dobór znów obejmuje cały wskazany zakres.

Adapter odczytów przygotowania Allegro zapamiętuje HTTP 429 osobno dla hosta i
skrótu tokenu. Respektuje dodatni Retry-After przekazany przez transport; gdy go
brak, używa 60 sekund. W czasie oczekiwania odczyty sieciowe tej sesji są blokowane
z komunikatem o pozostałych sekundach. Odczyt ważnego cache pozostaje możliwy.
Nie ma automatycznych ponowień, zapisu ani publikacji. Inne aktywne żądania mogą
już być w toku przy nadejściu 429. Limit może pochodzić także z innych żądań lub
aplikacji — po odczekaniu Allegro może nadal zwrócić ograniczenie.

Testy wykorzystują syntetyczne odpowiedzi i zegar. Sprawdzają częściowe wyniki,
kontynuację bez ponownego odczytu zaakceptowanych pozycji, zachowanie ręcznych
ustawień, odseparowanie sesji oraz brak nowego żądania przed Retry-After.
Nie wykonano zapytań ani zapisów na koncie użytkownika. Bez nowej paczki do
odrębnego polecenia właściciela.
