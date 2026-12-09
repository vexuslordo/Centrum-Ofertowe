# ADR-099 — końcowa walidacja paczki i metadane edycji

Status: zaakceptowane poleceniami właściciela 21.11.2026.

## Kontekst

Operator uzupełnia wiele ustawień paczki. Automatyczne uruchamianie pełnej
walidacji po każdym zapisie opóźnia pracę. Formularze parametrów i VAT
korzystały z planów walidacji, a akcja nowego produktu była ukryta w menu.

## Decyzja

Zapis ustawień wyłącznie unieważnia gotowość do wysyłki. Pełną walidację
uruchamia jawna akcja końcowego przygotowania. Ten sam istniejący przypadek
użycia, kontrole i potwierdzenie wysyłki pozostają bez zmian.

GUI przechowuje osobno metadane edycji, identyfikowane przez kategorię,
wybrany produkt lub wcześniej dopasowany EAN. Formularze pobierają tylko
brakujące metadane wybranych kategorii lub produktów, poza wątkiem GUI.
Nie szukają automatycznie wszystkich produktów paczki. Metadane nigdy nie
są planem walidacji i nie uprawniają do wysyłki. Formularz używa aktualnych
wartości roboczych, nie odtwarza starych ustawień z planu.

Callback pobrania kontroluje sesję, zatrzymanie, wiersz, zaznaczenie i dane
robocze przed ponownym otwarciem formularza. Wyniki zapisane/nieznane oraz
niezmienione odrzucenia zachowują ochronę przed ponowieniem.

Istniejący przycisk nowego produktu i jego handler są widoczne bezpośrednio
w lewym panelu, obok wyboru produktu z katalogu. Wybór kategorii nowego
produktu nie jest operacją POST. Rzeczywiste utworzenie nadal wymaga
końcowej walidacji oraz dotychczasowego potwierdzenia.

## Konsekwencje i dowody

Zmiana ograniczona do koordynacji GUI; bez migracji i zmiany portów/API.
Testy obejmują brak walidacji podczas edycji, pobieranie/cache metadanych,
zmianę kategorii, zmianę konta/zaznaczenia, ochronę odrzucenia/unknown,
VAT przed walidacją i bezpośrednią dostępność nowego produktu.
