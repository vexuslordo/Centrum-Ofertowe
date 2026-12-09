# VexLab 0.95 — rabaty procentowe i zielone „Wysłane”

03.12.2026, polecenia właściciela. Wersja developerska.

## Ustawianie rabatu

W panelu Masowa edycja wybierz „Rabat (%)…”. W formularzu określ kanał, zakres
(cała paczka, zaznaczone produkty lub tylko bieżący produkt) i procent rabatu.
Ceny przeliczają się w podglądzie. „Zastosuj rabat” zatwierdza ceny w paczce.
W panelu szczegółów jest też bezpośredni „Rabat produktu (%)…”.

Cała paczka obejmuje również produkty ukryte przez filtr. Utworzone/niepewne
szkice Allegro są pomijane, z podanym powodem. PrestaShop wymaga najpierw
przygotowanych ustawień oferty; produkty z wynikiem wysyłki są pomijane.
Pominięcia i liczba zmienianych produktów są widoczne przed zastosowaniem.

Rabat 10% dla ceny 100,00 daje 90,00. Powtórne ustawienie 10% nadal daje 90,00,
a 0% przywraca 100,00. Rabat indywidualny zastępuje rabat paczki dla tej pozycji;
ponowne zastosowanie rabatu paczki zastępuje rabaty indywidualne w tym zakresie.
Po ręcznej zmianie ceny lub waluty nową bazą jest bieżąca cena. Zakres procentów:
0–99,99%; cena po zaokrągleniu musi pozostać dodatnia.

Allegro i PrestaShop mają oddzielne rabaty i ceny. Allegro: brutto, dwa miejsca
po przecinku. PrestaShop: netto w walucie sklepu, sześć miejsc. Rabat nie jest
promocją ani przekreśloną ceną katalogową — obniża roboczą cenę przygotowanej oferty.

Po zastosowaniu zobaczysz potwierdzenie z kanałem, procentem i liczbą produktów.
Szczegóły produktu pokazują bazę, rabat i bieżącą cenę Allegro. Plan Allegro trzeba
ponownie przygotować. Rabat sam nie wysyła ofert ani nie zmienia już utworzonych.

## Zielony wynik wysłania

Potwierdzone wyniki „Utworzono szkic” i „Szkic kompletny” otrzymują w kolumnie
„Gotowość / wynik” zielone „Wysłane”, również w szczegółach produktu.
Niepewne wyniki i szkice wymagające uzupełnienia zachowują oddzielne oznaczenia.
„Wysłane” oznacza utworzenie szkicu Allegro, bez publikacji oferty do sprzedaży.

## Dane i sprawdzanie

Źródłowy ZIP, katalog produktów i schematy baz bez zmian. Rabaty i bazy cen są
robocze w bieżącej paczce, bez dodatkowych kopii bazy. Przed zamknięciem paczki
należy zakończyć przygotowanie i wysyłkę; nie zapisujemy nowego pola do ZIP.

Testy obejmują arytmetykę/zaokrąglenia, powtórny rabat i 0%, ręczną zmianę bazy,
atomowy błąd, osobne kanały, zachowanie blokad/ID, anulowanie, sesję i podgląd GUI.
[Decyzja](adr/ADR-121-rabaty-robocze-paczki.md).
