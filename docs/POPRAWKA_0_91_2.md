# 0.91.2 — dokładne porównanie danych szkicu

Kontynuacja zgłoszeń właściciela 02.12.2026 po0.91.1. Ogólne „nie potwierdzono produktu” zastąpione raportem konkretnych pól; istniejący szkic i ostrzeżenie o danych pozostają rozdzielone.

## Użycie

W przygotowanej paczce wybierz **Sprawdź wyniki**, następnie otwórz **Szczegóły wysyłki** albo panel powodu wybranej pozycji. Program odczyta wcześniejszą próbę i pokaże szczegóły kontroli. Nie wykonuje ponownego tworzenia oferty.

Przy produkcie Katalogu Allegro raport rozróżnia:

- ID i nazwę produktu;
- kategorię produktu;
- odrzucenie/usunięcie produktu z katalogu;
- konkretny parametr (ID i values/valuesIds), brak wartości lub nieprawidłowy format odpowiedzi.

Dla różniącego się pola pojawią się **„wysłano”** i **„odczytano”**. Raport może wskazać kilka różnic jednocześnie, korzystając z tego samego pojedynczego GET produktu. Nie wykonuje dodatkowych żądań diagnostycznych. Błąd sieci lub brak dostępu nadal pozostaje błędem odczytu, bez zgadywania zawartości.

Przy opisie raport podaje liczbę sekcji/elementów albo pierwszą różniącą się sekcję i element, jego typ oraz fragment obu wartości tekstu lub adresu zdjęcia. Tytuł, cena, waluta i ilość również pokazują obie wartości. Znaki HTML i kontrolne są pokazane jako tekstowe sekwencje, np. `\u003c` oznacza `<`, a `\n` przejście do nowej linii. Długie podglądy są ograniczone i oznaczone jako skrócone.

Porównanie odbywa się nadal na pełnych wartościach. Zbieżność samych podglądów nie potwierdza zgodności całego pola. Jeśli historyczny rejestr nie zawiera mapy adresów wysłanych zdjęć, program nie zgaduje ich identyczności po nazwie lub podobnym URL; ogólna uwaga o historycznej reprezentacji może pozostać. Ta poprawka nie oznacza, że wszystkie ostrzeżenia muszą zniknąć — dostarcza konkretne dane do sprawdzenia rzeczywistej rozbieżności.

## Dane i sprawdzenia

Brak zmiany reguł zgodności, odcisku historycznego, ID próby i ochrony przed duplikatem. Poprawna późniejsza odpowiedź może potwierdzić wcześniejszy szkic samym odczytem. Zmienione nazwy, parametry, opis lub zdjęcia nie są automatycznie uznawane za zgodne. Nadal tylko INACTIVE, bez publikacji, automatycznej korekty lub ponownegoPOST. Schematy13/1 bez migracji i nowych wielkich kopii bazy. Flagi producentów i biblioteka GPSR zachowane.

Testy porównania pól produktu, braków i uszkodzonej struktury, typów/sekcji/elementów opisu, ograniczeń podglądu i pełnego porównania. Testy późniejszego potwierdzenia, niezmienionego rejestru i pojedynczegoPOST, wyświetlania pełnego raportu w GUI bez dodatkowych zadań. Pełna regresja i audyt na danych syntetycznych, bez rzeczywistych żądań do konta użytkownika. Odbiór Windows pozostaje do sprawdzenia na urządzeniu właściciela.
