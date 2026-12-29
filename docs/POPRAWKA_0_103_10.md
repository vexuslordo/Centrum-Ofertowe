# VexLab 0.103.10 — status Opublikowane

- Odczyt ACTIVE z Allegro dla zapisanego ID i zgodnego SKU daje zielony status Opublikowane zamiast Sprawdź wynik.
- Stan ACTIVE nie jest już porównywany z oczekiwanym INACTIVE dawnego szkicu. Rozpoznanie publikacji nie potwierdza zgodności treści oferty z dawnym planem.
- Aktywne pozycje znalezione przy sprawdzaniu konta również oznaczane jako Opublikowane.
- Zachowane blokady ponownego utworzenia i kontekst konta. Niepewne wyniki pozostają Sprawdź wynik.
- Bez nowych zależności, migracji i operacji publikacji. Program nie uruchamia sprzedaży przez tę zmianę.

Weryfikacja poprawki: 112 testów integracyjnych/GUI, Ruff i mypy. Testy obejmują istniejący oraz nowy produkt katalogowy, rozpoznanie ACTIVE bez ponownego POST i odrzucenie niezgodnego SKU. Kontrole Qt offscreen nie zastępują odbioru Windows/DPI; znane ograniczenie Windows CI (#11) pozostaje.

Zamknij program, rozpakuj ZIP do nowego folderu i uruchom „Uruchom VexLab.cmd”. Zachowaj katalog danych użytkownika. Paczka źródeł z uruchamiaczem, nie instalator Windows.
