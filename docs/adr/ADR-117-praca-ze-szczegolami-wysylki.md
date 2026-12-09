# ADR-117 — praca ze szczegółami wysyłki

Status: kontynuacja pracy właściciela 02.12.2026 po0.91.2.

Scenariusz: duża paczka ma wiele utworzonych szkiców i ostrzeżeń. W Szczegółach wysyłki dodajemy IDAllegro, wyszukiwanie SKU/ID/powodu, kopiowanie ID i pełnych szczegółów zaznaczonych oraz przejście do pojedynczej pozycji w paczce. Zachowujemy istniejący filtr uwagi/wszystkie, zaznaczanie widocznych i odrębną świadomą akcję kontroli blokad ponowienia.

Dialog operuje na niezmiennym tuple wyników i jawnych indeksach źródłowych, nie na wyniki.index ani wyszukiwaniu po SKU. Filtr zachowuje nadal widoczne zaznaczenia. Brak wyników wyłącza akcje dotyczące wiersza. Kopiowane są wyłącznie zaznaczone widoczne pozycje, do schowka na żądanie, bez wysyłania, plików lub dodatkowych żądańAPI. Kopiowanie ID pomija brakujące/nieprawidłowe ID i informuje o liczbie. Szczegóły zawierają konto/środowisko, SKU, ID, stan, pełny powód i dalszą wskazówkę; bez tokenów sesji. Zmiana filtra nie zmienia wyboru w głównej paczce.

Przejście do wiersza jest jawne i wymaga jednej pozycji. Zeruje filtr gotowości oraz filtry wyszukiwarki/chipów osadzonego centrum, wskazuje dokładny indeks i przewija tabelę. Nie zmienia danych i nie uruchamia publikacji. Kontrola blokad nadal przechodzi przez istniejący workflow i potwierdzenie, nie jest utożsamiana z nawigacją. W nieaktualnym/trwającym oknie pozostaje wyłączona.

GUI wydzielone do osobnego modułu prezentacji. Bez migracji katalogu13/biblioteki1, zmian porównań/odcisków lub dodatkowegoPOST. Testy: filtry i mapowanie po indeksie, wielokrotny wybór, brak wyników, schowek, brak ID, nawigacja także przez filtry centrum, zachowany zakres kontroli blokad, brak nowych zadań przy kopiowaniu/wyszukiwaniu.
