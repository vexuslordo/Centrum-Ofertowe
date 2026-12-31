# VexLab 0.103.20 — wysyłka, aktualizacja i galeria Allegro

Zbiorcza paczka na polecenie „robimy paczke”, obejmująca całość 0.103.19.

- Usunięty automatyczny dobór kategorii i zbiorcze zapytania po tytułach.
  Kategorie wybierasz ręcznie, osobno dla produktów lub zaznaczonej grupy.
  Dopasowanie istniejącego produktu po EAN pozostaje. Wcześniejsze przypisania
  kategorii zachowano do ręcznej weryfikacji.
- Czytelne wyniki wysyłki, powody i bezpośrednie poprawki; klikalne podsumowanie
  oraz „Sprawdź poprawione i wyślij pozostałe”. Udane i niepewne zapisy są chronione.
  HTTP429 oznacza Wstrzymane; nie jest błędem danych wszystkich produktów.
- Komunikat o rodzaju sprzedaży wskazuje konkretne pole VAT; raport ma przycisk
  otwierający właściwy formularz.
- Wykryte aktywne oferty mają status Opublikowane, istniejące szkice — Szkic na
  Allegro, zakończone — Zakończona. Niepewny wynik nadal wymaga sprawdzenia.
- Wykryta oferta automatycznie dostaje dopasowanie i podgląd aktualizacji tytułu,
  opisu i zdjęć. Brak zdjęć/opisu zachowuje obecne dane; cena i ilość są opt-in.
  Zapis po zatwierdzeniu podsumowania SKU/ID/pól. Kilka celów wymaga wyboru.
- Dla istniejącego produktu katalogowego wysyłane jest product.images=[],
  aby Allegro nie dokładało zdjęć za własną galerią i banerami. Dotyczy też
  zmiany produktu przez EAN. Kolejność ZIP pozostaje niezmieniona; definicja
  nowego produktu nadal zawiera wymagane własne zdjęcia.

Już wystawione galerie wymagają zatwierdzonej aktualizacji. Zapisane wcześniej
błędne kategorie należy sprawdzić ręcznie. Limit API może nadal wystąpić przy
innych odczytach — nie jest całkowicie usuwany przez wyłączenie doboru kategorii.

Bez migracji SQLite i nowych zależności. Zachowane ID, status publikacji,
rejestry zapisów i ochrona niepewnych wyników. Testy na danych syntetycznych,
Linux/offscreen; bez rzeczywistych zapisów Allegro i natywnego testu Windows.
ZIP źródeł z dotychczasowym launcherem Windows, nie instalator.

Weryfikacja wydania: 1419 testów poza katalogiem GUI zaliczone, jeden test DPAPI
pominięty (wymaga Windows); test startu przekroczył 30 s przy równoległych
kontrolach, a odrębne uruchomienie całego modułu startu dało 3/3 zaliczone.
121 testów GUI zmienianych ścieżek zaliczone. Ruff, formatowanie, mypy,
siedem kontraktów importów, Bandit i diagnostyka zaliczone. Archiwum sprawdzone
przez CRC, kontrolę wymaganych plików i diagnostykę z rozpakowanych źródeł.
