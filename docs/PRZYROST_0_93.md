# 0.93 — sprawdzanie tylko zaznaczonych wyników Allegro

Kolejny krok po raporcie0.92 na polecenie właściciela03.12.2026. W Szczegółach wysyłki dostępna jest osobna akcja Sprawdź zaznaczone z liczbą wybranych pozycji.

## Użycie

Otwórz Szczegóły wysyłki, znajdź pozycje po SKU/ID/powodzie i zaznacz jedną lub więcej. Sprawdź zaznaczone zamknie podgląd i rozpocznie odczyt wyłącznie tych indeksów Allegro. Jeden istniejący pasek pokaże liczbę sprawdzonych względem wybranego zakresu, np.1z5. Po zakończeniu ponownie otwórz Szczegóły wysyłki, aby przeczytać aktualne wyniki.

Akcja wymaga aktualnego, poprawnego planu wszystkich zaznaczonych pozycji zgodnego z SKU, kontem i środowiskiem. Przy braku planu pozostaje wyłączona. Niepoprawny, pusty lub mieszany zakres nie jest zastępowany całą paczką. Nie uruchamia się podczas innej operacji lub z nieaktualnego okna. Sprawdź blokadę i ponów nadal jest osobnym workflow i osobnym przyciskiem, z dotychczasową kontrolą i potwierdzeniem.

Odczyt Allegro jest niezależny od checkboxów wspólnej wysyłki: nie uruchamia PrestaShop i nie zmienia wybranych kanałów. Nie tworzy ofert, nie publikuje, nie ustawia przelicznika cen, nie zapisuje/powiązuje Produktów lokalnych oraz nie resetuje rejestru prób. Zachowuje dotychczasowe porównania treści i raporty różnic.

Po zakończeniu zmieniają się tylko wyniki faktycznie sprawdzonych indeksów. Pozostałe pozostają bez zmian. Akcja nie przełącza ręcznie filtrów i nie zastępuje zaznaczenia w głównej paczce wyborem z raportu. Zwykła aktualizacja statusu może jednak ukryć wiersz, który przestanie pasować do aktywnego filtra.

## Zatrzymanie i błędy

Zatrzymaj kończy sprawdzanie bieżącej pozycji i zatrzymuje dalsze odczyty. Niesprawdzone wyniki pozostają poprzednie. Zmiana konta lub sesji zatrzymuje dalszą pracę i blokuje zastosowanie całego raportu do okna. Błąd danych pojedynczego szkicu nie zatrzymuje kolejnych; wspólny błąd dostępu, sieci, limitu lub rejestru zatrzymuje pozostałe. Podsumowanie wskazuje liczbę wykonanych sprawdzeń i przyczynę zatrzymania.

Błąd odczytu jest oznaczany jako wymagający sprawdzenia, nie jako odrzucenie nowej wysyłki. Dotychczasowe ID jest zachowane przy niepewnym odczycie. Brak lokalnej próby nie oznacza usunięcia oferty: jeżeli program znał już ID, pozostawia je i blokadę ponowienia. Wcześniejsze pewne odrzucenie bez ID nie jest usuwane samym brakiem rejestru. Nie wysyłaj istniejących lub niepewnych szkiców ponownie tylko z powodu ostrzeżenia.

## Dane i weryfikacja

Schemat katalogu13 i biblioteki GPSR1 bez zmian. Dotychczasowe powiązania, ceny, plany kanałów, dokumenty i flagi producentów zachowane. Brak dodatkowych dużych kopii.

Testy portu udostępniającego tylko sprawdzanie, pojedynczych GET, wybranego zakresu i postępu, błędnych indeksów/konta/SKU/planu, anulowania, zmiany sesji, wspólnego błędu i różnicy pojedynczej oferty. Zachowanie rejestru, ID i niesprawdzonych wyników. GUI: zaznaczenie w raporcie, brak planu, oddzielenie od blokad i wspólnej wysyłki PrestaShop, niezmienny wybór kanałów, Enter w wyszukiwarce, pojedynczy pasek. Pełna regresja i audyt na danych syntetycznych, bez rzeczywistych żądań do konta użytkownika. Odbiór Windows pozostaje do sprawdzenia na urządzeniu właściciela.
