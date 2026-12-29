# VexLab 0.103.5 — ustawienia ofert

Zbiorcza paczka na polecenie właściciela z 10.12.2026.

- VAT, przelicznik cen, wybór produktu z katalogu, rabaty i edycja zbiorcza w stylistyce GPSR i parametrów: nagłówki, karty, marginesy, Inter/Lucide i stałe dolne akcje.
- Responsywne dwie kolumny oraz dopasowanie rozmiaru okna do dostępnego ekranu. Panel boczny ustępuje miejsca formularzowi na mniejszych ekranach.
- Formularze sprawdzone bez przewijania przy przestrzeniach roboczych odpowiadających ekranom 1366×768, 1536×864 i 1920×1080, w obu motywach. Długie listy zachowują własne przewijanie.
- Lokalne flagi w krajach VAT i rynkach przelicznika.

Logika, zakresy, ceny, odczyty API i zatwierdzenia zachowane. Brak migracji danych i nowych zależności. Wersja zawiera wcześniejsze naprawy 0.103.4.

Znane ograniczenia: pełne CI Windows poprzedniej wersji ujawniło timeouty i problem cyklu życia Qt w testach paczek (GitHub #11). Ta paczka zmienia prezentację formularzy i nie naprawia ani nie ukrywa tego problemu. Testy lokalne Linux/Qt offscreen nie zastępują odbioru Windows/DPI. Ręczne odłączenia powiązań zamówień nadal dotyczą bieżącego uruchomienia.

Aktualizacja: zamknij program, rozpakuj do osobnego folderu i uruchom „Uruchom VexLab.cmd”. Zachowaj katalog danych użytkownika. To ZIP źródeł z uruchamiaczem, nie instalator Windows.
