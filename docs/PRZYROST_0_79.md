# 0.79 — automatyczny dobór produktu i kategorii Allegro

Na polecenie właściciela Nowe oferty mają domyślnie włączony
**Automatyczny dobór** w Ustawieniach Allegro. Zmiana tego ustawienia
nie uruchamia kontroli paczki. Wybór następuje podczas końcowego
**Przygotuj do wysyłki**, w tle, osobno dla każdej oferty.

1. Poprawny EAN i jeden wynik Katalogu Allegro: używamy tego produktu
   oraz jego rzeczywistej kategorii, także innej niż pozostałe w paczce.
2. Brak produktu: pobieramy sugestie kategorii po tytule. Wyłącznie jedna
   kategoria pozwala przygotować nową definicję produktu. API musi potwierdzić
   kategorię końcową i możliwość tworzenia produktów.
3. Kilka produktów dla EAN, kilka kategorii, brak sugestii albo błędny EAN:
   pozycja wymaga wyboru/poprawy. Nie wybieramy pierwszego wyniku. Pozostałe
   pozycje mogą być przygotowywane i wysyłane dalej.

Parametry są filtrowane do ID obsługiwanych w docelowej kategorii, a wartości
słownikowe muszą należeć do jej słownika. Zachowane dotychczasowe źródła
SKU/EAN oraz walidacja wymaganych parametrów. Brak wymaganych danych nie
jest zastępowany zmyśloną wartością. Cena, ilość, SKU, EAN i opis pozostają
odrębne dla każdego wiersza. VAT/GPSR nadal wymagają ustawienia i sprawdzenia.

Ręczny wybór produktu lub kategorii ma pierwszeństwo przed automatem.
Zaznaczone pozycje można ponownie oddać automatowi przez Więcej działań →
**Przywróć automatyczny dobór zaznaczonych**. To zapis roboczy, bez żądań API.
Można też wyłączyć automat i używać dotychczasowego przygotowania ręcznego.

## Kontrola w trakcie wysyłki

Dla nowej definicji przygotowanej automatycznie sprawdzamy EAN ponownie
przed zapisem. Gdy pojawił się dokładnie jeden istniejący produkt, tworzymy
plan dla jego kategorii i ponownie walidujemy wymagania. Plan widoczny
w tabeli i późniejsze odczyty wyników używają rzeczywiście zastosowanego
produktu. W podpowiedzi kolumny produktu są ID kategorii i sposób doboru.

Jeśli tworzenie nowego produktu zostało pewnie odrzucone HTTP 422,
a po odrzuceniu jest jednoznaczny produkt po EAN, wolno wykonać jedną
próbę ścieżki z istniejącym produktem. Wymaga to automatu, poprawnego nowego
planu oraz braku zachowanej rezerwacji próby. Potwierdzenie wysyłki opisuje
tę możliwość. Kolejne odrzucenie pozostaje wynikiem oferty.

Nie ponawiamy POST po timeout, nieznanym wyniku, HTTP 401/403/429,
problemie trwałości lub zachowanym wpisie rejestru. Istniejące próby mają
pierwszeństwo przed doborem. Nie odblokowujemy ich i nie zmieniamy planu
niepewnej próby. Kontrole duplikatów ofert bieżącego konta pozostają aktywne.
Sprzedaż nie jest uruchamiana; nadal tworzymy osobno potwierdzone INACTIVE.

## Menu

Pozycje i grupy menu nie mają pełnego tła/belek. Pozostał niebieski znacznik
przy lewej krawędzi aktywnej pozycji, kolorowe ikony, fokus i rozwijanie grup.
Najechanie nie nakłada prostokątnej poświaty na całą pozycję.

## Weryfikacja

Testy jednoznacznego EAN, różnych kategorii, nowych produktów, wymaganych
parametrów, niejednoznaczności, priorytetu rejestru i ręcznych wyborów.
Testy jednego przełączenia po 422, braku ponowienia po timeout/401/429,
aktualizacji planu w GUI i późniejszego GET bez nowego POST. Pełne kontrole
projektu, renderowanie obu motywów, test menu bez tła. Bez live zapisów
na Allegro i bez migracji bazy/rejestru prób. Odbiór Windows/DPI pozostaje
ręczny. Nie dodano nowych endpointów ani zależności.
