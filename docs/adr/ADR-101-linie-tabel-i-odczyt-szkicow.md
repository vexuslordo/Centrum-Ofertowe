# ADR-101 — separatory tabel i zgodność odczytu szkiców

Status: zaakceptowane poleceniami właściciela 21.11.2026.

## Kontekst

Właściciel wybrał pionowe linie między kolumnami i poziomą pod nagłówkami
we wszystkich tabelach. Zgłosił też zgodne wizualnie szkice istniejące
na Allegro, dla których GUI wyświetla ogólne „Sprawdź wynik”.

## Decyzja

Wspólny styl nagłówka i lekka warstwa linii na viewportach tabel.
Brak ingerencji w model, delegaty komórek, wybór lub komendy. Warstwa nie
uczestniczy w klikaniu i klawiaturze, nie maluje list z ukrytym nagłówkiem.

Wynik odczytu uzyskuje opcjonalny znacznik `odczytany_szkic`, domyślnie
fałszywy. Jest ustawiany wyłącznie dla konkretnego konfliktu treści po
potwierdzeniu tożsamości i stanu odczytanej oferty oraz metadanych przyjęcia.
Nie zmienia kategorii „Wymaga sprawdzenia” ani zasad wysyłki. Wyłącznie
prezentacja odróżnia istniejący szkic od niepewnego wyniku utworzenia.

Równoważny format opisu/metadanych zdjęć może zostać uznany tylko po
sprawdzeniu równoważności treści i odtworzeniu identycznego zapisanego
historycznego odcisku. Bez zgadywania adresów, pomijania treści HTML,
zmiany zapisów rejestru lub automatycznego ponowienia POST.

## Konsekwencje

Brak migracji danych. Nie usuwamy ostrzeżeń, których przyczyny nie da się
potwierdzić jako sam format. Diagnoza konkretnych danych konta pozostaje
możliwa przez odczyt wyników i komunikaty; testy nie wykonują live POST.
Nowa informacja wyniku ma domyślną wartość i nie zmienia starych wywołań.
