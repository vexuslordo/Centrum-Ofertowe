# VexLab 0.103.12 — podgląd i kody aktualizacji ofert

- Klikalny wybór przez checkbox z nazwą SKU, zaznaczanie wszystkich, odznaczanie i Tylko dopasowane.
- Niedopasowane lub błędne wiersze nie blokują pozostałych. Podsumowanie i potwierdzenie podają zakres aktualizacji oraz pominięcia. Nieaktywna akcja ma czytelny wygląd i opis.
- Wizualny podgląd rzeczywistych zdjęć, galerii i sformatowanych sekcji: Obecna oferta / Po aktualizacji. Lista zmian pozostaje w osobnej zakładce. Układ Allegro może się różnić od podglądu.
- „Zmień EAN i sygnatury (SKU)…” otwiera istniejący edytor kodów dla dopasowanych ID. Można zmienić EAN, sygnaturę albo oba naraz, ręcznie lub z paczki. Sygnatura Allegro oznacza external.id, czyli SKU oferty. Puste kody nie kasują danych. Zmiana EAN wymaga dopasowania produktu katalogowego zgodnie z istniejącą walidacją i podglądem.
- Paczka bez zdjęć zachowuje obecną galerię również przy zaznaczonym polu Zdjęcia; można aktualizować sam opis.

Bez migracji i nowych zależności. Zachowane ID, kontekst konta, potwierdzenia i blokady niepewnego zapisu. Testy są syntetyczne, bez zapisu na koncie użytkownika. Kontrole Qt offscreen nie zastępują odbioru Windows/DPI; znane ograniczenie Windows CI (#11) pozostaje.

[Instrukcja](AKTUALIZACJA_OFERT_Z_PACZKI.md).

Zamknij program, rozpakuj ZIP do nowego folderu i uruchom „Uruchom VexLab.cmd”. Zachowaj katalog danych użytkownika. Paczka źródeł z uruchamiaczem, nie instalator Windows.
