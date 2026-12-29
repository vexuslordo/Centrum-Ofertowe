# VexLab 0.103.9 — proste statusy

Produkty paczki w konfiguratorze i trybie zaawansowanym mają krótkie statusy: Wysłane, Błąd, Do poprawy, Gotowe, Nie wysłano, W trakcie i Wstrzymano. Niepotwierdzony wynik zachowuje Sprawdź wynik oraz dotychczasową blokadę ponowienia. Szczegóły wyniku i błędów pozostają w podpowiedzi.

Zmiany wyłącznie prezentacyjne; bez nowych zależności, migracji i zmian zasad wysyłki. Zawiera wcześniejszą listę produktów z miniaturami i okno potwierdzenia szkiców. Wymaganie X13 zapisane wyłącznie w planie, bez implementacji.

Zamknij program, rozpakuj ZIP do nowego folderu i uruchom „Uruchom VexLab.cmd”. Zachowaj katalog danych użytkownika. Paczka źródeł z uruchamiaczem, nie instalator Windows. Kontrole Qt offscreen nie zastępują odbioru Windows/DPI; znane ograniczenie Windows CI (#11) pozostaje.
