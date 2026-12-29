# ADR-135 — Wznowienie konfiguracji paczki i kontrola zdjęć

Status: wymaganie zatwierdzone poleceniem właściciela „Działamy” po rekomendacji wznawiania paczki i kontroli zdjęć. Wdrożenie robocze, bez nowej paczki.

## Decyzja

Konfiguracja przygotowania jest oddzielnym lokalnym dokumentem roboczym. Nie tworzy Produktu, Oferty ani nowego rejestru wysyłki. Istniejący rejestr Allegro zachowuje wyłączną odpowiedzialność za blokady ponawiania POST.

Dokument zawiera ustawienia, edytowane dane paczki, rabaty, źródła parametrów i wskazówki poprzednich wyników. Nie zawiera sesji, tokenów, pełnych odpowiedzi API ani gotowych planów/metadanych API. Klucz uwzględnia konto, środowisko i dane pierwotnej paczki; ta sama paczka na innym koncie nie odtwarza ustawień.

Adapter zapisuje JSON wersji1 atomowo (plik tymczasowy, fsync, replace), limit32MiB. Odczyt przyjmuje wyłącznie statyczny schemat typowanych DTO, bez importowania typów z pliku i bez pickle. Uszkodzenie nie daje częściowo odtworzonego stanu. Brak migracji SQLite i nowych zależności.

Przywrócenie wymaga ponownego wczytania tej samej paczki i jawnej akcji. Gotowość nie jest przywracana. Istniejący wpis rejestru lub zapisany niepewny wynik blokuje wysyłkę do czasu odczytu Allegro. Pewne odrzucenia zachowują powód i wymagają poprawy. Zapis roboczy nie usuwa ani nie resetuje rejestru.

Zapis wykonywany przyciskiem, przed tworzeniem szkiców i przy normalnym zamykaniu przygotowania/programu. Zamknięcie czeka na zakończenie zapisu; awaria pozostawia okno otwarte. Awaria zasilania przed zapisaniem zmian może utracić niezapisane ustawienia, ale rejestr wysyłki nadal zabezpiecza wykonane próby.

Kontrola obrazów korzysta z istniejącego bezpiecznego transportu i dekodera (HTTPS/lokalne kopie, limity rozmiaru i pikseli). Sprawdza galerię i obrazy opisu poza wątkiem GUI, raz na adres w partii; nie przechowuje całej galerii w RAM. Błąd blokuje właściwe pozycje, pozostałe mogą zostać przygotowane. Zatrzymanie nie oznacza pominiętych zdjęć jako poprawnych.

## Ograniczenia

Dotyczy konfiguracji Allegro; nie zapisuje sekretów/połączeń PrestaShop. Wiele instancji ma atomowy ostatni zapis dokumentu roboczego; nie zastępuje to rezerwacji wysyłki. Pliki zawierają dane produktów i powinny podlegać kopii katalogu danych użytkownika. Dokument roboczy można usunąć bez usuwania rejestru Allegro.
