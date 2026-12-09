# 0.77.3 — liczbowy postęp przygotowania ofert

Na polecenie właściciela pasek przygotowania nie używa trybu nieokreślonego
(krążącego segmentu). Pokazuje liczbę zakończonych pozycji i procent
bieżącego etapu: sprawdzanie ofert, katalog lokalny, wysyłka szkiców Allegro,
sprawdzanie wyników lub przelicznik cen. Licznik gotowych ofert nie jest
licznikiem przetworzonych. Odświeżenie KPI nie nadpisuje procentu operacji.

Liczba przed rozpoczęciem przetwarzania bieżącej pozycji oznacza poprzednie
zakończone pozycje; 100% nie pojawia się przy samym rozpoczęciu ostatniej.
Zapis lokalny ma własny mianownik wybranych produktów, a wysyłka własny
przebieg. Zmiana etapu może rozpocząć procent od zera. Operacja bez znanej
liczby podetapów pokazuje 0/1 do otrzymania wyniku, bez sztucznego timera.
Błąd/zatrzymanie nie wymusza 100%. Ukończenie przebiegu oznacza obsłużone
pozycje, również odrzucone lub pominięte, nie potwierdzenie wysłania każdej.

Do istniejącego obserwatora serii dodano opcjonalne raportowanie etapu,
liczby zakończonych pozycji i całości. Bez zmian żądań API, kolejności
zapisów, transakcji, potwierdzeń, zabezpieczeń i klasyfikacji wyników.
Poprzedni callback pozostaje zgodny. Pełna walidacja nadal tylko na jawną
akcję końcowego przygotowania. Bez migracji bazy.

Weryfikacja: testy przypadków użycia i integracji serii, przygotowania GUI,
edycji bez automatycznej walidacji oraz procentu i przełączania etapów;
kontrole statyczne i granic warstw. Bez rzeczywistych zapisów na kanałach.
