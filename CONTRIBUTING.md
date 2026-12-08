# Praca nad VexLab

## Gałęzie i przegląd

- Jedna zmiana lub scenariusz na gałąź: `fix/...`, `feature/...`, `refactor/...`, `docs/...`.
- Zmiany trafiają do pull requestu; status draft oznacza, że nie są jeszcze gotowe do scalenia.
- Nie przepisujemy historii i nie usuwamy dawnych paczek przy porządkowaniu.
- Źródła aplikacji i aktywacja CI wymagają rozstrzygnięcia [zadania #1](https://github.com/vexuslordo/Centrum-Ofertowe/issues/1). Do tej chwili nie scalaj migracji kodu ani workflow do `main`.
- Nowa paczka programu powstaje na polecenie właściciela. Build CI lub draft PR nie oznacza zgody na publikację.

## Zadania

Zgłoszenie powinno mieć cel, zakres, kryteria zakończenia oraz odpowiednią etykietę. `priorytet:P1` oznacza pierwszy etap, `priorytet:P2` kolejny. Etykieta `refaktoryzacja` oznacza zachowanie funkcjonalności.

Nie zakładaj nowych reguł biznesowych na podstawie makiety. Zmiany modelu lub migracje opisuj osobno. Nie łącz poprawki błędu z masowym formatowaniem i przebudową innych ekranów.

## Sprawdzanie kodu

Po zatwierdzeniu źródeł w Git obowiązuje projektowy Python 3.13 i przypięte zależności z `uv.lock`:

```bash
uv sync --frozen
uv lock --check
uv run --frozen python scripts/check.py --osobne-procesy-gui
uv run --frozen python scripts/audit.py
```

Na Linux testy Qt korzystają z platformy offscreen, zgodnie ze skryptem projektu. Na Windows należy wykonać także natywne testy DPAPI. Podawaj rzeczywiście wykonane kontrole; pominięty test i brak sieci do audytu nie są wynikiem pozytywnym.

## Dane i bezpieczeństwo

Nie commituj `.venv`, plików `.env`, tokenów, baz użytkownika, kontaktów klientów, pełnych odpowiedzi API ani rzeczywistych zrzutów zawierających dane osobowe. Testy korzystają z danych syntetycznych i tymczasowych baz. Nie uruchamiaj testów integracji na aktywnych kontach sprzedaży.

Szczegóły podatności obejmujące sekrety lub dane klientów przekaż właścicielowi przez uzgodniony prywatny kanał — bez publikowania ich w publicznym issue. W tym repozytorium nie skonfigurowano jeszcze osobnego kanału zgłoszeń bezpieczeństwa.

## Wydania

Pobieranie kieruje do nazwanego ZIP-a i SHA256 w Releases. Aktualizacja opisu repozytorium lub szablonów nie tworzy nowej wersji aplikacji. Stare linki z gałęzi pobierania pozostają ważne. Szczegóły: [procedura wydań](docs/WYDANIA.md).
