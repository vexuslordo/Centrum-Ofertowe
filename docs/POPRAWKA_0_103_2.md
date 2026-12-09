# VexLab 0.103.2 — zbiorcze poprawki szczegółów zamówienia

2026-12-07. Paczka zbiorcza na wyraźne polecenie właściciela po zakończeniu bieżących edycji.

- Dostawa wykorzystuje wolną wysokość lewej kolumny. Nazwa metody, punkt odbioru i adres zawijają się zależnie od dostępnego miejsca. Kupujący ma minimalne marginesy.
- Lokalne loga PayU, Allegro Finance, InPost, Foxpost, DHL, DPD, GLS, UPS, FedEx i Allegro One. Zachowane nazwy źródłowe, bez zgadywania sprzecznych przewoźników i bez utożsamiania Finance z Allegro Pay.
- Produkty: zdjęcie z oferty po lewej, nazwa i SKU, trzy kolumny ceny jednostkowej, ilości i wartości pozycji. Zwarta lista z separatorami, bez strzałek zmiany stron.
- Panel dopasowuje wysokość do zawartości. Przewijanie wyłącznie wewnątrz listy po przekroczeniu dostępnego miejsca. Dwie standardowe pozycje mieszczą się przy 1366×768 bez przewijania. Historia ma zwartą wysokość.
- Miniatury pobierane w tle przez istniejący odczyt ofert, tylko dla widocznych pozycji. Pamięć podręczna w obrębie sesji, ochrona przed spóźnionymi odpowiedziami po zmianie zamówienia lub konta. Brak zdjęcia pozostawia ikonę zastępczą.

Nie zmieniono logiki zamówień, płatności, wysyłania wiadomości ani schematów baz (katalog 13, GPSR 1, powiązania 1). Dane użytkownika nie są częścią ZIP. Dotychczasowe dane i powiązania pozostają w katalogu użytkownika. Instalator Windows nie jest częścią wydania.

Weryfikacja wydania: 2022 testów zakończonych powodzeniem, jeden test Windows DPAPI pominięty na Linux. Ruff, formatowanie, mypy (256 modułów), granice importów, Bandit i diagnostyka poprawne. Audyt pełnych zależności runtime i developerskich: brak znanych podatności. Świeże rozpakowanie i instalacja z uv.lock, 32 dodatkowe testy tej kopii oraz uruchomienie pełnej powłoki Qt zakończone powodzeniem. ZIP sprawdzony pod względem struktury, CRC, zasobów i SHA256. Zmienione widoki sprawdzone przy 1366×768, 1536×864 i 1920×1080; rzeczywistego Windows i DPAPI w tym środowisku nie testowano.
