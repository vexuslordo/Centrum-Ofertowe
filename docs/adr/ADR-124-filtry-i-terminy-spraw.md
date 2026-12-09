# ADR-124 — filtry statusów i terminy spraw Allegro

03.12.2026. Właściciel wybrał rozwój Wiadomości, zwrotów i reklamacji.
Decyzja implementacyjna: uporządkowanie istniejącego odczytu spraw i ich terminów.

## Decyzja

Zwroty, reklamacje i otwarte dyskusje otrzymują lokalny filtr rzeczywistych
statusów i sortowanie. Reklamacje dodatkowo filtr oraz sortowanie terminu
przekazanego przez Allegro. Nie wyznaczamy nowego terminu ani terminu ustawowego.

Czysty przypadek użycia klasyfikuje wyłącznie reklamację CLAIM_SUBMITTED:
termin wcześniejszy niż teraz, od teraz do 24 godzin włącznie, późniejszy albo
brak poprawnego terminu. Czas i daty muszą mieć strefę; porównanie w UTC oznacza
rzeczywiste 24 godziny. Przyjęte/odrzucone oraz nieznane statusy nie są domyślnie
traktowane jako oczekujące decyzji. Brak danych nie jest zastępowany datą.

Pięć istniejących KafelekKPI w widoku reklamacji pokazuje liczbę wczytanych,
zgłoszonych, po terminie Allegro, z terminem do 24 godzin i bez terminu w odczycie.
To dane wczytanych spraw, nie całego konta ani wynik lokalnego filtra. Przed
udanym odczytem metryki pozostają nieznane. Powrót do rozmów przywraca zwykłe
etykiety, kolory i znaczenie KPI. Bez fikcyjnych statystyk odpowiedzi.

Filtrowanie/sortowanie i minutowa aktualizacja zegara nie wykonują GET.
Pozostaje istniejący osobno ustawiany interwał odczytu. Kolejne strony nadal
są dołączane przy przewijaniu; przy niewielu dopasowaniach dostępne jest jawne
wczytanie kolejnych spraw, aby pusty filtr nie blokował dalszego odczytu.
Nie skanujemy automatycznie całego konta przy każdej zmianie filtra.

Odświeżenie tego samego źródła zachowuje filtry. Zmiana źródła/konta je resetuje.
Szczegóły widocznego wyboru zostają; ukrycie wyboru czyści szczegóły i historię,
unieważnia spóźnione callbacki i wyłącza działania na ukrytej pozycji. Świeże
szczegóły aktualizują odpowiadający rekord listy, statusy i KPI; nie odczytują
historii, jeśli nowy status usuwa pozycję z filtra.

Model dat/klasyfikacja należy do przypadków użycia, prezentacja do GUI.
Bez zmian adapterów HTTP, uprawnień, schematów i trwałego zapisu danych klientów.
Brak decyzji reklamacyjnych, refundacji i wysyłania odpowiedzi.

## Dowody

Testy stref i granic 24h, statusów zakończonych/nieznanych, brakujących terminów,
sortowania/liczników, filtrów bez HTTP, dalszej strony po pustym filtrze,
przywracania KPI, aktualizacji szczegółów i odrzucenia spóźnionych wyników.
