# 0.84.4 — ograniczenie automatycznych kopii bazy

Na zgodę właściciela 30.11.2026 program zachowuje 3 poprawne automatyczne kopie jednej bazy łącznie: kopie cenników, szkiców, katalogu użytkownika, zdjęć, importów, migracji, usuwania i edycji masowej korzystają z jednego limitu. Aktualna baza, zdjęcia i wszystkie dane biznesowe pozostają bez zmian.

Starsze rozpoznane automatyczne kopie są usuwane dopiero po udanym utworzeniu i sprawdzeniu nowej. Dwie pozostałe zachowane kopie również przechodzą kontrolę integralności. Ręczne kopie o własnych nazwach pozostają. Program omija pliki dziennika i powiązane z nimi kopie, puste pliki, obce nazwy/bazy, dowiązania i pliki zmienione podczas kontroli. Nie usuwa plików poza znanymi folderami kopii.

Dotychczasowe kopie zostaną ograniczone przy następnej udanej kopii automatycznej, a nie podczas otwierania programu. Potrzebne jest miejsce na nową kopię przed sprzątaniem. Jeśli starszego pliku nie da się usunąć, nowa kopia nadal jest poprawna, a program zapisuje techniczne ostrzeżenie. Limit może wtedy zostać przekroczony; pliki nierozpoznane i chronione nie są do niego wliczane. Weryfikacja zachowanych dużych kopii może wydłużyć operację.

Nie zmieniono schematu SQLite, API Allegro, wyboru zapisu lokalnego ani opcji kopii przy usuwaniu produktów. [Decyzja i szczegóły](adr/ADR-107-limit-kopii-automatycznych.md).
