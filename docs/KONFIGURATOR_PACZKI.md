# Konfigurator paczki

W obszarze Nowe oferty wybierz zakładkę **Konfigurator paczki** obok **Trybu zaawansowanego**. Możesz wczytać ZIP w pierwszym kroku albo skorzystać z paczki już otwartej. Rozpocznij przygotowanie Allegro po połączeniu konta.

1. Paczka i produkty — zakres, waluta, ilość i opcjonalny zapis lokalny. Waluta i domyślna ilość nadal dotyczą całej paczki.
2. Produkty Allegro — automatyczny dobór przy sprawdzeniu, katalog dla jednej pozycji lub nowa kategoria dla zakresu.
3. Parametry — formularz zbiorczy jednej kategorii albo dane pojedynczej oferty.
4. GPSR — producent, osoba odpowiedzialna i instrukcje bezpieczeństwa.
5. Dostawa i warunki — ten sam formularz otwarty na dostawie; dalej warunki sprzedaży.
6. Ceny i VAT — edycja cen, rabaty, stawki krajowe i przelicznik. VAT i przelicznik są opcjonalne.
7. Podsumowanie — aktualne ceny, stan i powody błędów per produkt. Wykonaj sprawdzenie; wysyłka jest osobną akcją z dotychczasowym potwierdzeniem.

U góry wybierasz całą paczkę, zaznaczone w pierwszym kroku wiersze lub pojedynczy produkt. Puste zaznaczenie blokuje działanie. Cała paczka obejmuje także produkty ukryte filtrami w trybie zaawansowanym. Konfigurator ustawia ten sam zakres w oryginalnym przygotowaniu.

Kroki można przełączać dowolnie. W czasie operacji widać postęp i przycisk Wstrzymaj; edycja ustawień jest zablokowana do zakończenia bieżącego zadania. Stan „uzupełnione” nie zastępuje końcowej kontroli API. Braki nie blokują przejścia dalej, lecz pozostają w podsumowaniu; istniejąca logika może wysłać tylko prawidłowe pozycje, pozostałe pominąć. Wybrane kanały wysyłki są pokazane w podsumowaniu, a ich ustawienia są dostępne w trybie zaawansowanym.

**Zapisz roboczo (sesja)** zachowuje punkt ustawień Allegro, cen, rabatów, ilości i bieżącego kroku w RAM. **Przywróć robocze** odtwarza go i wymusza nowe sprawdzenie planu. Punkt nie jest zapisany na dysku: znika po zakończeniu przygotowania lub zamknięciu programu. Nie można go odtworzyć po zmianie konta, podczas operacji lub po wynikach wysyłki. Ustawienia PrestaShop pozostają w swoim edytorze.

Układ ma karty w jednej lub dwóch kolumnach, zawijany pasek kroków i dolne akcje poza obszarem przewijania. Listy produktów mają własne przewijanie; na małym ekranie formularz zachowuje dostęp do całej treści.

Zawarte w zbiorczym wydaniu 0.103.6 razem z pełnym oknem Parametrów/GPSR.

## Weryfikacja lokalna

Pełny przebieg kontroli Linux/Qt offscreen: 2070 testów poprawnych, jeden Windows DPAPI pominięty. Po końcowych korektach komunikatów i podsumowania: 15 testów konfiguratora i jego osadzenia w pełnej aplikacji poprawnych. Ruff, formatowanie, mypy, Bandit oraz siedem kontraktów architektury poprawne. Testy obejmują oba motywy oraz rozdzielczości 1366×768, 1536×864 i 1920×1080; dodatkowo węższy widok. Nie jest to wynik natywnego CI Windows.
