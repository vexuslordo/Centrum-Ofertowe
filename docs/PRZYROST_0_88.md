# 0.88 — dane kontaktowe i własne logo producenta

Polecenie właściciela 01.12.2026: kolejny krok po panelu Producenci — kraj, dane kontaktowe i własne logo. Zachowany wygląd panelu, karty, wspólne KPI oraz istniejące przypisania Produktów. GPSR pozostaje osobnym etapem, bez automatycznego uznawania kompletności lub przekazywania tych danych jako PodmiotuGPSR.

## Użycie

W Dodaj producenta / Edytuj dostępne są opcjonalne kraj (ISO), e-mail, telefon i logo z pliku. Strona WWW oraz aktywność pozostają. Wczytaj logo przygotowuje podgląd; Usuń logo usuwa tylko kopię roboczą z formularza. Zmiany trafiają do bazy dopiero po Zapisz lokalnie. Anuluj pozostawia poprzedni zapis. Błąd lub konflikt wersji zachowuje formularz i wybrany obraz.

Obsługiwane są pojedyncze PNG, JPEG i WebP do 8 MiB / 16 megapikseli, do 8192 px na bok. Program zachowuje jedynie pomniejszony PNG, maksymalnie 256 px i 128 KiB, z przezroczystością. Oryginał nie jest zmieniany, kopiowany do archiwum ani usuwany. Nie pobieramy logo z sieci. Zapisany obraz jest dostępny po usunięciu pliku źródłowego; nie ma zależności od jego ścieżki. Metadane pliku źródłowego nie są przenoszone.

Karty i inspector pokazują własne logo, kraj, kontakt i rzeczywistą datę zapisu w czasie lokalnym. Pełny czas UTC pozostaje w podpowiedzi. Przy braku logo pozostaje dotychczasowe oznaczenie tekstowe. Wyszukiwanie obejmuje nazwę, kraj, e-mail, telefon oraz stronę WWW. Nieobsługiwane dokumenty GPSR i usuwanie producenta pozostają nieaktywne.

Dawne rekordy nie dostają wymyślonego kraju, kontaktu, logo lub daty. Data pojawia się po rzeczywistym zapisie przez formularz. Sama obecność danych kontaktowych nie potwierdza zgodności GPSR. Nie są automatycznie wysyłane do Allegro lub PrestaShop.

## Aktualizacja bazy i odtworzenie

Pierwsze otwarcie katalogu nową wersją aktualizuje schemat do **13**. Zamknij wcześniejszą wersję programu. Przed zmianą istniejącej bazy tworzona jest jedna spójna, sprawdzona kopia źródła w `kopie_migracji`. Potrzeba wolnego miejsca na tę kopię. Dotychczasowy limit trzech poprawnych automatycznych kopii pozostaje; nie tworzymy nowej kopii przy każdej edycji producenta. Świeża instalacja pozostaje pusta i nie tworzy zbędnej kopii.

Schemat 13 dodaje małą tabelę profilu z FK do istniejącego producenta, bez przepisywania dotychczasowych tabel. Zachowane ID, wersje, Produkty, cenniki, media i szkice. Dane profilu oraz wersja producenta zapisują się w jednej transakcji. Błąd profilu wycofuje także nazwę i wersję, błąd kopii blokuje migrację, błąd DDL wycofuje zmianę schematu. Nie dokonujemy automatycznej naprawy uszkodzonej bazy.

Starszy program nie obsługuje schematu 13. Odtworzenie: przy zamkniętym programie zachowaj bieżącą bazę, przywróć sprawdzoną kopię i otwórz ją odpowiednią wersją. Przywrócenie kopii cofa także dane dodane później; nie obiecujemy migracji w dół ani odzyskania niezapisanych zmian. Kopia całej bazy po aktualizacji zawiera również profile i małe logo, bez dodatkowych plików do zbierania.

## Weryfikacja

Testy walidacji pól, importu rastrów / ograniczeń / przezroczystości, trwałości, restartu, atomowości i konfliktów. Migracje z wcześniejszych wspieranych schematów, kontrola niezmienionych sum 1–12, kopia i jej odtworzenie, awarie DDL/kopii, równoległe otwarcie i uszkodzony rejestr. Testy formularza, podglądu, wyszukiwania, braku zapisu po anulowaniu i wyświetlania danych w jasnym/ciemnym motywie. Wszystko na izolowanych danych; bez bazy użytkownika i żądań do kanałów. Odbiór Windows pozostaje do sprawdzenia na urządzeniu właściciela.
