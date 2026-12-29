# Wznawianie paczki i kontrola zdjęć — roboczo

1. „Zapisz roboczo” zapisuje konfigurację Allegro na dysku. Program zapisuje ją także przed tworzeniem szkiców oraz przy normalnym zamknięciu przygotowania/programu. Przy błędzie dysku okno pozostaje otwarte z komunikatem.
2. Po uruchomieniu wczytaj tę samą paczkę na tym samym koncie i środowisku Allegro. W konfiguratorze wybierz „Przywróć robocze”.
3. Wracają ustawienia, edycje produktów, kategorie, parametry, ilości, rabaty i krok. Kliknij „Sprawdź paczkę”. Wcześniejsze próby są oznaczone do sprawdzenia; odczytaj ich wyniki przed dalszym działaniem. Nie są ponawiane automatycznie.
4. Podczas sprawdzania pojawia się etap „Kontrola zdjęć”. Program pobiera i dekoduje obrazy galerii/opisu. Niedostępne i uszkodzone obrazy dają konkretny błąd pozycji. Po poprawie źródła ponownie sprawdź paczkę.

Pliki robocze: `przygotowanie_paczek` w katalogu danych VexLab. Zawierają dane produktów, nie tokeny. Rejestry tworzenia ofert są osobne i zachowują pierwszeństwo. Odczyt pliku nie wysyła ofert ani nie przywraca gotowych planów. Obrazy w Allegro mogą nadal zostać odrzucone przez dodatkowe reguły platformy; wcześniejsza kontrola ogranicza błędy źródeł, nie gwarantuje akceptacji.

Brak migracji i zależności. Dotychczasowy punkt RAM pozostaje dostępny w widokach bez podłączonego magazynu. Szczegóły: ADR-135. Bez nowej paczki do osobnego polecenia.

## Weryfikacja wdrożenia

- Ruff, formatowanie, mypy (271 modułów), 7 kontraktów importów i Bandit: bez błędów.
- Pełny przebieg poza GUI: 1387 testów przeszło, jeden DPAPI pominięty na Linuxie; dodatkowo przeszedł test rzeczywistego dekodowania PNG oraz odrzucenia HTML zamiast obrazu.
- 53 testy konfiguratora, osadzonego przygotowania i powłoki GUI przeszły. Osobno sprawdzono końcowy zapis przy zamykaniu programu z rzeczywistym workerem Qt.
- 38 testów wznowienia, nowych szkiców i poprawiania przeszło; końcowa grupa wznowienia/zamknięcia: 5 testów. Round-trip obejmuje rabaty, VAT, przelicznik i klucze punktów GPSR.
- Testy są syntetyczne. Nie sprawdzano natywnego Windows ani nie wykonywano zapisów na koncie Allegro właściciela.
