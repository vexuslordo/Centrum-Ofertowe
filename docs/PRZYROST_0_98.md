# VexLab 0.98 — sprawy Allegro: statusy i terminy

03.12.2026. Wersja developerska, bez odbioru na Windows.

## Korzystanie

W Allegro → Wiadomości wybierz Zwroty, Reklamacje albo Otwarte dyskusje.
Nad listą jest filtr statusu oraz sortowanie: kolejność Allegro lub najnowsze.
Nieznane statusy są pokazywane pod rzeczywistym kodem. Wyszukiwarka rozpoznaje
również polskie nazwy statusów.

W Reklamacjach dodatkowo dostępne są „Po terminie”, „Termin do 24 h”,
„Bez terminu w odczycie” oraz sortowanie po najbliższym terminie decyzji.
Terminy są widoczne na listach. Wykorzystujemy wyłącznie daty przekazane przez
Allegro dla zgłoszonych reklamacji; nie obliczamy terminu ustawowego ani nie
przypisujemy pilności do zakończonej reklamacji lub nieznanego statusu.

KPI w stylu Dashboardu pokazują: wczytane reklamacje, zgłoszone reklamacje,
po terminie Allegro, termin do 24 godzin i brak terminu w odczycie. Obejmują
wczytane dane, nie całe konto i nie tylko wynik filtra. Nad listą osobno widzisz
liczbę dopasowań i wczytanych wpisów. Powrót do rozmów przywraca dotychczasowe KPI.

Dalsze sprawy są dołączane przy przewijaniu. Jeśli filtr ukryje większość
wczytanych pozycji, „Wczytaj kolejne sprawy” pozwala szukać w dalszych danych
bez zmiany strony i utraty wcześniejszych wpisów.

## Wybór, odświeżanie i dane

Odświeżenie listy zachowuje wybrany status, termin, sortowanie i frazę.
Zmiana rodzaju sprawy lub konta resetuje filtry. Gdy wybrana sprawa znika z
filtra, jej szczegóły i historia są czyszczone; spóźniony odczyt nie przywraca
ukrytej sprawy. Jeśli pozostaje widoczna, filtrowanie zachowuje jej szczegóły
bez dodatkowego odczytu. Odczyt nowych szczegółów aktualizuje status i KPI.

Pilność dat jest przeliczana lokalnie co minutę w widocznym panelu. Dotychczasowy
ustawiany interwał odczytu Allegro pozostaje osobny. Filtrowanie i sortowanie
nie uruchamiają dodatkowych żądań. Porównujemy czas ze strefą i rzeczywiste
24 godziny; brak daty pozostaje brakiem danych.

Bez nowych uprawnień względem istniejącego odczytu spraw. Bez migracji, kopii
bazy i trwałego zapisu danych klientów. Moduł nadal odczytuje sprawy; nie wysyła
odpowiedzi i nie podejmuje decyzji ani refundacji.
[Decyzja](adr/ADR-124-filtry-i-terminy-spraw.md).
