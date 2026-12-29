# ADR-133 — Aktualizacja istniejących ofert Allegro z paczki

Status: zakres zatwierdzony przez właściciela 11.12.2026, prośba o aktualizację gotowej oferty nową paczką i doprecyzowanie „Na Allegro”.

Oferta pozostaje prezentacją Produktu, nie powstaje nowy agregat ani kartoteka. Paczka jest źródłem wybranych danych oferty; bieżąca oferta Allegro jest bazą podglądu. Operator zatwierdza każde zastępowane pole przed efektem zewnętrznym.

Wybór: osobny przypadek użycia i wąski adapter PATCH, wykorzystujący istniejący transport, kontrakt PATCH/statusu asynchronicznego, dopasowanie i trwały rejestr. Wspólny klucz rejestru z edycją oferty blokuje równoległy/niepewny zapis do tego samego ID. Nie rozszerzamy tworzenia szkiców o ukryty tryb nadpisania i nie obchodzimy jego blokad.

Pierwszy zakres: tytuł, opis, zdjęcia, cena, ilość. Pozostałe pola nie są odsyłane do API. Automatyczny cel tylko po jednoznacznym dokładnym SKU. Inne dopasowanie wymaga świadomego wyboru ID i podglądu. Konflikt zmiany bazy blokuje PATCH. Plan i pełne odczyty pozostają w pamięci; na dysku tylko istniejący dziennik skrótów i identyfikator operacji. Bez migracji.

Odbiór: odczytowy podgląd, default Nie, sukces zachowujący ID/publikację/chronione pola, błędna waluta i dane, zmiana konta, współbieżna edycja, konflikt po zdjęciach, brak dopasowania i duplikaty, HTTP odmowa, timeout/202 bez ponowienia, zatrzymanie i oba motywy. Szczegóły: [instrukcja](../AKTUALIZACJA_OFERT_Z_PACZKI.md).
