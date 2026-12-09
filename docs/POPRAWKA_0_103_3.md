# VexLab 0.103.3 — proporcje i wykorzystanie ekranu zamówienia

2026-12-08. Wydanie na polecenie właściciela po uwagach do wyglądu 0.103.2.

Na dużym ekranie produkty otrzymują większą szerokość, a wiadomości trafiają pod produkty i historię, wykorzystując pusty środek. VexAI i dokumenty pozostają obok rozmowy. Mniejsze okno zachowuje trzy kolumny. Sekcje nie są usuwane, adaptacja zależy od faktycznie dostępnego miejsca w aplikacji.

Kupujący i płatność mają wysokość ograniczoną do zawartości. Dostawa dopasowuje się do tekstu i miejsca pozostałego w kolumnie, zamiast rozciągać pustą kartę do stopki. Dodano wewnętrzne marginesy, większy tekst produktu oraz odstępy. Dymki wiadomości pokazują więcej linii, gdy jest miejsce; pusta rozmowa pozostaje zwarta. Pełny czat i podglądy danych nadal dostępne.

Zawiera wszystkie wcześniejsze poprawki: produkty ze zdjęciami ofert, lokalne znaki operatorów i kurierów, przewijanie listy produktów tylko po zapełnieniu panelu. Schematy 13/1/1 i logika operacji pozostają bez zmian. Brak zapisów do Allegro i danych użytkownika w ZIP. Dotychczasowy katalog danych użytkownika pozostaje zachowany. Brak instalatora Windows.

Weryfikacja wydania: 2023 testów zakończonych powodzeniem, jeden test Windows DPAPI pominięty na Linux. Ruff, formatowanie, mypy (257 modułów), granice importów, Bandit i diagnostyka poprawne. Audyt pełnych zależności runtime i developerskich: brak znanych podatności. Świeże rozpakowanie i instalacja z uv.lock, testy zmienionych widoków tej kopii oraz uruchomienie pełnej powłoki Qt zakończone powodzeniem. ZIP sprawdzony pod względem struktury, CRC, zasobów i SHA256. Rzeczywistego Windows i DPAPI w tym środowisku nie testowano.
