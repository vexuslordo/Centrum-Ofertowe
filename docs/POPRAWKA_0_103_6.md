# VexLab 0.103.6 — konfigurator paczki i pełne okna

Zbiorcze wydanie na polecenie właściciela z 10.12.2026.

## Zmiany

- Nowe oferty → Konfigurator paczki: siedem kroków od danych paczki przez produkty, parametry, GPSR, dostawę/warunki, ceny/VAT do podsumowania.
- Jawny zakres: cała paczka, zaznaczone produkty lub jedna pozycja. Dotychczasowy widok pozostaje w Trybie zaawansowanym. Oba tryby pracują na tych samych ustawieniach.
- Sesyjny punkt roboczy konfiguracji Allegro z przywracaniem przed wysyłką. Nie jest zapisem na dysku i nie przetrwa zakończenia przygotowania lub zamknięcia programu.
- Widoczne stany kroków, podsumowanie cen/ilości i powodów błędów, postęp operacji oraz Wstrzymaj. Zachowane końcowe sprawdzenie, potwierdzenia i blokady zapisu.
- Parametry oraz GPSR/dostawa/warunki otwierają się zmaksymalizowane. Adaptacyjne kolumny i kompaktowy układ na niższych ekranach.
- Wszystkie wcześniejsze zmiany 0.103.5, w tym wspólna stylistyka i flagi krajów.

Bez migracji danych, nowych zależności i automatycznej publikacji ofert. Ustawienia PrestaShop nadal są dostępne w trybie zaawansowanym. Długie listy pozostają przewijalne; stopka jest dostępna niezależnie od treści.

## Weryfikacja i ograniczenia

Pełne kontrole kodu konfiguratora na Linux/Qt offscreen: 2070 testów poprawnych, jeden Windows DPAPI pominięty. Po końcowych korektach 15 testów konfiguratora i pełnej powłoki poprawnych. Ruff, formatowanie, mypy, Bandit i siedem kontraktów architektury poprawne. Układ sprawdzony w obu motywach przy 1366×768, 1536×864 i 1920×1080.

Znany problem natywnego CI Windows z timeoutami/cyklem życia Qt w testach paczek pozostaje w GitHub #11; nie ukryto go ani nie deklarujemy pełnego odbioru Windows/DPI. Ręczne odłączenia powiązań zamówień nadal dotyczą bieżącego uruchomienia.

Aktualizacja: zamknij program, rozpakuj do osobnego folderu i uruchom „Uruchom VexLab.cmd”. Zachowaj katalog danych użytkownika. To ZIP źródeł z uruchamiaczem, nie instalator Windows.
