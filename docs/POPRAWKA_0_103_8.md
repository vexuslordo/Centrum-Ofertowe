# VexLab 0.103.8 — lista produktów i potwierdzenie szkiców

- Lista produktów konfiguratora korzysta z delegata trybu zaawansowanego: nazwa, SKU/EAN, cena, ilość, status oraz miniatura oferty.
- Zachowane zaznaczanie Ctrl/Shift i zakresy konfiguracji. Cena, ilość i status odświeżane z bieżącego planu.
- Miniatury widocznych wierszy korzystają z istniejącego mechanizmu pobierania i pamięci zdjęć.
- Okno potwierdzenia tworzenia szkiców ma wspólny ciemny/jasny styl ustawień, czytelne podsumowanie i polskie przyciski. Pełna treść skutków operacji zachowana; domyślne anulowanie oraz zamknięcie bez zgody nie wysyłają szkiców.

Bez zmian logiki biznesowej, schematów ani zależności. Weryfikacja: 67 testów GUI, Ruff i mypy. Testy Qt offscreen nie zastępują odbioru natywnego Windows/DPI; wcześniejsze ograniczenia Windows CI (#11) pozostają.

Zamknij program, rozpakuj ZIP do nowego folderu i uruchom „Uruchom VexLab.cmd”. Zachowaj katalog danych użytkownika. Paczka źródeł z uruchamiaczem, nie instalator Windows.
