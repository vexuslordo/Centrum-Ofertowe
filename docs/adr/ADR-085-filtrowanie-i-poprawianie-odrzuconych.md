# ADR-085 — filtrowanie i poprawianie odrzuconych pozycji paczki

Status: polecenie właściciela 2026-11-17.
Filtry bazują na wynikach wysyłki, nie tylko na lokalnej walidacji.
Odrzucone i Do poprawy przed utworzeniem mogą być edytowane i ponownie
przygotowane. Wyraźnie oddzielone niepotwierdzone wyniki i już utworzone
szkice wymagające uzupełnienia. Nie zmieniać SKU/EAN automatycznie na
podstawie treści błędu. Przy konflikcie numeru katalogowego wyświetlić
wskazówkę użycia ręcznej wartości parametru, pozostawiając osobne SKU.

Wspólny klasyfikator możliwości przygotowania w przypadkach użycia.
ID oferty lub stan niepewnego wyniku blokują lokalne poprawianie pod
ponowne utworzenie. Odczyt wyniku nadal dostępny. Odrzucenie HTTP 422
usuwa próbę tylko według dotychczasowego kontraktu jednoznacznego braku
utworzenia. Dziennik i jego ochrona przed POST nie są resetowane przez GUI.

Przygotowanie zachowuje wyniki i oryginalne plany pozycji już utworzonych
lub niepewnych. Niezmienione odrzucenia zachowują komunikat. Tylko zmienione
bezpieczne wiersze wracają do walidacji i gotowości. Po poprawieniu zakres
jest ponownie zaznaczony; wysyłka wymaga dotychczasowego potwierdzenia.
Ukryte wiersze nie trafiają do zakresu wysyłki. Komunikat odrzucenia pozostaje
w kontekście edycji, również przy nieudanej ponownej walidacji.

Bez nowego schematu lub encji, przechowywanie w ramach okna paczki.
Brak zapisów na rzeczywistym koncie w testach. Potwierdzone szkice
poprawia się jako istniejące oferty, bez tworzenia kopii.
