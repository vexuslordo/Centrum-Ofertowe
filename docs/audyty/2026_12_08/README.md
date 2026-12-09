# Próby pogłębionego audytu VexLab 0.103.3

**Aktualizacja:** po poleceniu „Naprawiamy” rozpoczęto lokalne poprawki. Poniższe próby są historyczną charakterystyką wydanej wersji 0.103.3 sprzed napraw. Ich oczekiwania na aktualnie poprawionym kodzie mogą się nie spełniać. Docelowe testy poprawnego zachowania znajdują się w `tests/`; zakres i wyniki napraw opisuje `docs/NAPRAWY_PO_AUDYCIE_2026_12_08.md`. Nie zmieniono dawnych dowodów na niekorzystne dla audytu nowe wyniki.**

Dane są syntetyczne. Próby nie pobierają rzeczywistych ofert i nie zapisują do Allegro. SQLite i pliki JSON powstają wyłącznie w katalogach tymczasowych pytest. Kod aplikacji nie został zmieniony.

**To testy charakteryzujące zastane zachowanie, w tym usterki. Zielony wynik potwierdza odtworzenie danego problemu, nie jego naprawę.** Po naprawie odpowiednie oczekiwania trzeba odwrócić i przenieść do normalnego zestawu regresji.

Z katalogu głównego projektu:

```bash
QT_QPA_PLATFORM=offscreen XDG_CACHE_HOME=/workspace/.cache .venv/bin/python -m pytest -qs \
  docs/audyty/2026_12_08/proby_gui.py \
  docs/audyty/2026_12_08/proby_io.py \
  docs/audyty/2026_12_08/proba_dekodowania.py
```

Na Windows użyj interpretera projektu i pomiń linuksowe zmienne środowiskowe oraz prefiks `.venv/bin/`. Pliki celowo nie nazywają się `test_*.py`, aby standardowa kolekcja `tests/` nie włączyła oczekiwań obecnych usterek jako docelowej poprawności.

Wynik wykonania: 9 prób zakończonych powodzeniem. Macierz geometrii obejmuje 29 kolejnych rozmiarów okna, w tym powrót przez te same wysokości. Cztery wystąpienia wyjścia karty Dostawa poza rodzica dotyczą dwóch rozmiarów: 1920×780 i 1920×768. Wyniki w `wyniki_geometrii.json`; powtórzenia nie oznaczają czterech niezależnych błędów.

`metryki.json` pochodzi z analizy AST źródeł; `zlozonosc.json` z dodatkowego sprawdzenia C901 w Ruff. Próg 10 nie jest obecnie bramką projektu i nie oznacza, że wszystkie wskazane funkcje działają błędnie.
