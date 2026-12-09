# ADR-102 — automatyczny dobór ścieżki produktu Allegro

Status: zaakceptowane poleceniami właściciela 21.11.2026. Właściciel wybrał
pozostawienie niejednoznacznej kategorii do wyboru i kontynuację reszty.

## Decyzja

Osobny przypadek użycia dobiera istniejący produkt po dokładnym EAN albo
jednoznaczną kategorię nowego produktu. Nie używa podobieństwa nazwy do
wiązania z produktem, nie wybiera pierwszej kategorii z wielu i nie zgaduje
wymaganych parametrów. Wykorzystuje dotychczasowe porty i walidację.

Opcjonalna flaga ustawień `automatyczny` domyślnie jest fałszywa w DTO,
zachowując zgodność dotychczasowych wywołań. GUI nowych paczek jawnie
włącza automat domyślnie, z możliwością wyłączenia i ręcznych wyjątków.
Rozwiązane ID i kategoria są częścią planu, a nie ukrytą decyzją widoku.
Flaga trybu nie zmienia odcisku treści; odcisk nadal obejmuje rzeczywisty
produkt/tryb nowej definicji, kategorię, ofertę i wartości parametrów.

Przed POST nowa automatyczna definicja może zostać zastąpiona jednoznacznym
istniejącym produktem. Po pewnym 422 możliwa jest jedna taka zmiana.
Każdy nowy plan musi przejść dotychczasową walidację. Nie wykonujemy
powtórzenia po nieznanym wyniku, błędzie wspólnym lub przy zachowanym wpisie
rejestru. Nie dotyczy to ręcznych definicji. Decyzję opisuje potwierdzenie.

Obserwator serii otrzymuje opcjonalny callback zmiany planu. GUI przyjmuje
go przez sygnał Qt; worker nie zmienia widgetów. Seria stosuje rzeczywisty
plan także do późniejszych kroków przelicznika, a GUI do sprawdzania wyników.
Brak zmiany transakcji katalogu lokalnego, schematu SQLite i formatu rejestru.

Na oddzielne polecenie właściciela usunięto pełne tła menu przy zachowaniu
znacznika po lewej. Jest to niezależna korekta warstwy wizualnej.
