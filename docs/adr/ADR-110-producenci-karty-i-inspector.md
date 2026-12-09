# ADR-110 — prezentacja rejestru Producentów

Status: zakres zatwierdzony poleceniem właściciela 01.12.2026.

Realistyczny wzorzec widoku wdrażamy w natywnym PySide6. KPI mają korzystać z istniejącego komponentu pozostałych modułów. Zachowujemy aktualny rejestr i formularz oraz odrębność Producenta i PodmiotuGPSR. Brak nowych pól/agregatów, migracji, seedów, certyfikacji lub zewnętrznych żądań.

QTableView zachowuje istniejący model/proxy i operacje klawiatury, ale jest prezentowany jako jednokolumnowe karty delegata bez siatki i nagłówków. Inspector używa tego samego wyboru. Wybrany producent jest utrzymywany po ID przy odświeżaniu; filtry nie przeliczają globalnych KPI. Odczyt błędu nie zastępuje danych zerami. COUNT po FK realizuje adapter przez port przypadku użycia. Pokaż produkty używa dotychczasowego filtra katalogu po ID, nie wyszukiwania po nazwie.

Pola i działania nieobsługiwane przez obecny rejestr nie udają działających. Opis GPSR podaje rzeczywisty zakres. Odrzucamy zaszyte w kodzie marki, liczniki, daty, kraje i rzekomą zgodność z referencji. Monogramy zamiast fikcyjnych logo. Szczegóły: [0.87](../PRZYROST_0_87.md).
