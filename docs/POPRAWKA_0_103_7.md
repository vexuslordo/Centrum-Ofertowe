# VexLab 0.103.7 — przywrócony wygląd

Wydanie na polecenie właściciela z 10.12.2026 po zgłoszeniu jasnego konfiguratora wewnątrz ciemnej aplikacji i zmienionego wyglądu zaawansowanego.

- Przywrócone wcześniejsze tło, panele i stopka Trybu zaawansowanego.
- Konfigurator korzysta z motywu wybranego w całym programie. Lokalna paleta widgetu Qt nie przełącza go na jasny wariant.
- Poprawne przełączanie motywu również w już otwartym oknie i czytelne wyłączone opcje.
- Węższa karta ustawień o wysokości treści oraz więcej przestrzeni na listę produktów.
- Zachowane funkcje konfiguratora, zakresy, sesyjny punkt roboczy i potwierdzana wysyłka. Zawiera też pełne okna parametrów/GPSR i wcześniejsze poprawki.

Bez zmian danych, schematów i zależności. Punkt roboczy nadal istnieje tylko w aktywnej sesji.

Weryfikacja poprawki: 41 testów integracyjnych GUI, dodatkowy test malowanych kolorów tła i stopki przy zmianie motywu, oba motywy oraz responsywność; Ruff, formatowanie i mypy poprawne. Test regresji odtwarza jasną lokalną paletę Qt przy ciemnym ustawieniu programu. Porównano wygląd zaawansowany z wersją sprzed konfiguratora.

Znane ograniczenia wcześniejszych wydań pozostają: problem natywnego CI Windows z timeoutami/cyklem życia Qt w testach paczek (GitHub #11) i sesyjne pominięcia ręcznie odłączonych zamówień. Kontrole Qt offscreen nie zastępują odbioru natywnego Windows/DPI.

Zamknij program, rozpakuj ZIP do nowego folderu i uruchom „Uruchom VexLab.cmd”. Zachowaj katalog danych użytkownika. To paczka źródeł z uruchamiaczem, nie instalator Windows.
