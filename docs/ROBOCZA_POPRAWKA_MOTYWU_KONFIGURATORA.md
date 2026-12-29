# Przywrócenie spójnego wyglądu po 0.103.6

Polecenie właściciela 10.12.2026 po zrzucie jasnego konfiguratora wewnątrz ciemnej aplikacji: dopasować do całości programu i przywrócić wygląd Trybu zaawansowanego.

- Motyw widoków konfiguratora, wspólnych formularzy i paneli zaawansowanych pochodzi z ustawienia aplikacji, a nie lokalnej palety widgetu Qt. Zastosowanie motywu przechowuje jawny wybór; zmiana palety aplikacji odświeża istniejące widoki.
- Przywrócone tło Trybu zaawansowanego i kolor stopki; zewnętrzny przełącznik trybów nie narzuca już tła panelu na dawny widok. Dotychczasowe kontrolki, kolory paneli, tabela, menu i akcje zachowane.
- Konfigurator używa kolorów całego programu. Wyłączone checkboxy mają czytelny kolor tekstu w obu motywach; obszar przewijania ma spójne tło.
- Karta ustawień paczki ma wysokość treści, a lista produktów więcej szerokości. Karty pojedynczych kroków nie są sztucznie rozciągane na pełną wysokość.

Sprawdzenie: 41 testów integracyjnych GUI, dodatkowy test malowanych kolorów tła i stopki podczas zmiany motywu, oba motywy i responsywność; Ruff, formatowanie i mypy poprawne. Symulacja sprzecznej lokalnej palety (jasny widget przy ciemnym ustawieniu aplikacji) pokrywa regresję. Porównano wygląd z kodem sprzed konfiguratora. Testy Qt offscreen nie są odbiorem natywnego Windows.

Bez zmian ustawień ofert, zakresu, danych, walidacji i publikacji. Poprawka zawarta w wydaniu 0.103.7 na polecenie właściciela. Paczka 0.103.6 nie została podmieniona.
