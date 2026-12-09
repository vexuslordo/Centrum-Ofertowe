# ADR-118 — odczyt tylko zaznaczonych wyników Allegro

Status: kolejny krok po raporcie0.92 na polecenie właściciela03.12.2026.

Scenariusz: w Szczegółach wysyłki operator zaznacza podzbiór pozycji i wybiera Sprawdź zaznaczone. Okno zamyka się; wspólny pojedynczy pasek pokazuje postęp względem tego podzbioru. Odczyt Allegro nie zależy od checkboxów wspólnej wysyłki. Nie wywołujemy wysyłki, lokalnego zapisu Produktów/powiązań, ustawiania przelicznika, PrestaShop ani resetowania rejestru prób.

Osobny przypadek użycia przyjmuje port zawierający jedynie sprawdz(sesja,plan). Przed pierwszym odczytem waliduje wszystkie indeksy, dopasowanie SKU do wyników, konto i środowisko oraz dostępność aktualnego planu. Brak planu lub mieszany zakres wyłącza akcję; nie zastępujemy pustego zakresu całą paczką. Powtarzające się lub nieprawidłowe indeksy nie trafiają do API. Sprawdzanie korzysta z istniejącego NoweSzkiceAllegro.sprawdz, historycznego odcisku i ochrony przed duplikatem.

Zwracany raport zawiera wyłącznie aktualizacje sprawdzonych indeksów. Pozostałe wyniki, także niesprawdzone po anulowaniu lub wspólnym błędzie, pozostają identyczne. Błąd odczytu to Wymaga sprawdzenia z zachowanym wcześniejszym ID, nie odrzucenie nowej wysyłki. Potwierdzone istnienie z różnicą zachowuje dotychczasową osobną klasyfikację. Błędy dostępu/limitu/sieci/rejestru zatrzymują kolejne odczyty; różnica danych pojedynczej oferty nie zatrzymuje pozostałych. Anulowanie kończy bieżącą pozycję i zatrzymuje dalsze. Zmiana konta/sesji blokuje zastosowanie całego raportu do GUI.

Przycisk jest osobny od kontroli blokad ponowienia. Nie przestawia ręcznie filtrów ani nie zastępuje głównego zaznaczenia zakresem z raportu. Zwykła aktualizacja statusu może ukryć wiersz, jeśli przestanie on pasować do aktywnego filtra. Po odczycie wskazuje liczbę faktycznie sprawdzonych i powód zatrzymania, jeśli wystąpił; wyniki w raporcie można otworzyć ponownie. Nie osłabiamy porównań ani nie uznajemy ostrzeżeń za sukces. Bez migracji katalogu13/biblioteki1 i bez rzeczywistych żądań w testach.
