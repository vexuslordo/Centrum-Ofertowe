# Plan migracji źródeł do Git

Stan: przygotowane do decyzji właściciela, nie wdrożone. Zadanie: [#1](https://github.com/vexuslordo/Centrum-Ofertowe/issues/1).

## Punkt wyjścia

`main` zawiera starszą dokumentację i archiwalne ZIP-y, a gałąź `pobieranie/vexlab-0.15` historię dystrybucji. Aktualna paczka 0.103.4 zawiera kompletny kod, testy, skrypty i dokumentację. Dotychczasowa instrukcja brzmi: „Publikować wyłącznie ZIP+SHA, nie commitować źródeł aplikacji i nie zmieniać main”.

Repozytorium jest publiczne. Ten plan nie znosi wcześniejszego ograniczenia. Porządkowanie nie usuwa dawnych plików ani nie przepisuje historii.

## Przygotowany zakres następnego PR

1. Zaimportować dokładne źródła z zatwierdzonego ZIP-a 0.103.4 do osobnej gałęzi.
2. Zachować pliki planistyczne i wyraźnie rozdzielić ich historyczny status od aktualnej dokumentacji aplikacji.
3. Wykluczyć środowiska, cache, bazy, sekrety i dane użytkownika; sprawdzić zawartość względem manifestu paczki.
4. Włączyć workflow Windows/Linux na kodzie projektu. Projekt: `.github/workflow-plans/ci.yml.example`.
5. Uruchomić kontrole i testy oraz sprawdzić natywne DPAPI na Windows.
6. Udostępnić PR do przeglądu. Dopiero po akceptacji scalić do `main`.

Źródła pozostają w obecnym stosie Python/PySide6/SQLite. Nie zmieniamy logiki ani schematów w ramach migracji repozytorium.

## Docelowa struktura

```text
src/vexlab/       kod aplikacji i warstwy
tests/          testy syntetyczne i regresje
scripts/        kontrole, audyt, pakowanie
docs/           dokumentacja bieżąca i oznaczona historia
.github/        CI i szablony współpracy
pyproject.toml  metadane projektu
uv.lock         zablokowane zależności
```

## Zakres decyzji

Potrzebna jest zgoda na commitowanie źródeł aplikacji do tego publicznego repozytorium oraz na docelowe scalenie uzgodnionego PR do `main`. Do tej chwili draft z organizacją dokumentacji pozostaje osobną gałęzią. Nie wprowadzamy reguł ochrony gałęzi, które mogłyby zablokować właściciela, bez sprawdzenia działających kontroli.

## Weryfikacja projektu CI

Workflow ma odczytowe uprawnienia, przypięte rewizje akcji oraz osobne zadania Windows/Linux i audytu zależności. Ręczne `workflow_dispatch` może przygotować ZIP i SHA256 do krótkotrwałego artefaktu Actions; nie publikuje wydania. Pełnego workflow nie uruchomiono w GitHub, ponieważ źródeł nadal nie ma na tej gałęzi. Walidacja pliku YAML nie jest wynikiem testów Windows.
