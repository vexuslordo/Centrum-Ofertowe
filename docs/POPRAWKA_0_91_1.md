# 0.91.1 — czytelne wyniki odczytu Allegro i wysyłki szkiców

Zgłoszenia właściciela 02.12.2026: sporadyczny komunikat „Lista konta zmienia się, jest niepełna lub przekracza100000 ofert” oraz statusy „Szkic · sprawdź dane” / „Sprawdź wynik” mimo istniejących ofert.

## Odczyt listy ofert

Dotychczas jeden komunikat łączył kilka przyczyn. Teraz podaje konkretny rodzaj: zmiana liczby ofert podczas pobierania, nakładanie stron, niepełna strona, nieprawidłowa odpowiedź albo rzeczywisty limit ponad100000. Sam dawny zrzut nie pozwala ustalić, który warunek wystąpił na koncie.

Podczas sprawdzania statusów produktów program po zmianie lub niepełnej liście raz rozpocznie cały odczyt od nowa, zamiast używać części poprzedniego wyniku. Jeśli problem pozostanie, wyświetli przyczynę i zaplanuje kolejny odczyt po5min. Dotyczy też pierwszego nieudanego odczytu, który wcześniej mógł nie uruchomić automatycznego odświeżania. Można użyć ręcznego sprawdzania ofert Allegro przy Produktach. Anulowanie i zmiana konta zatrzymują poprzedni timer/odczyt; błędy uprawnień i limitu nie są automatycznie ponawiane.

Niepełna lista nadal nie potwierdza statusów: nie pokazujemy fałszywego sukcesu ani nie zmieniamy ręcznej dostępności produktów. To odczyt, bez modyfikacji ofert.

## Szkic utworzony a zgodność danych

„Utworzono · sprawdź” oznacza, że istniejący szkic został odczytany po ID zaakceptowanej próby, z właściwym SKU i stanem INACTIVE, ale kontrola jego treści lub produktu Katalogu Allegro wymaga uwagi. Te pozycje są liczone jako utworzone, z osobnym licznikiem „Treść/produkt do sprawdzenia”. „Sprawdź wynik” nadal oznacza niepotwierdzony wynik, nie automatyczną zgodę na kolejną wysyłkę.

Przy braku potwierdzenia nowego produktu komunikat rozdziela ID szkicu i kontrolę produktu katalogowego. Różnice treści są opisane dokładniej, np. liczba zdjęć (wysłana/odczytana), format adresów lub treść/układ opisu. Sama obecność szkicu nie usuwa ostrzeżenia o danych i nie oznacza gotowości do publikacji.

Po aktualizacji otwórz paczkę i kliknij **Sprawdź wyniki**. Weryfikacja odczyta wcześniejsze ID i zaktualizuje oznaczenia; nie tworzy ofert ponownie. Nie usuwaj rejestru prób i nie wysyłaj tych pozycji drugi raz. Jeśli różnica nadal występuje, pełny powód pokaże, co wymaga porównania w istniejącym szkicu. Rzeczywista przyczyna różnic opisu/zdjęć/nazwy produktu na koncie nie jest potwierdzona samymi zrzutami.

## Weryfikacja i dane

Testy zmiany licznika i całego ponownego odczytu, ograniczenia liczby prób, błędów struktury/uprawnień/limitu, timerów i anulowania. Testy zaakceptowanego szkicu z niepotwierdzonym produktem, zachowania ID oraz pojedynczego POST i późniejszego GET. Regresja dokładnego porównania zdjęć/opisu/cen/parametrów oraz liczników UI. Pełne kontrole projektu i audyt na danych syntetycznych, bez rzeczywistych zapisów Allegro/PrestaShop. Schematy13/1 i dane użytkownika bez migracji. Odbiór Windows pozostaje do sprawdzenia na urządzeniu właściciela.
