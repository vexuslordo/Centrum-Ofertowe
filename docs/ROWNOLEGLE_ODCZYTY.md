# Ograniczone równoległe odczyty Allegro — roboczo

Przygotowanie paczki nowych szkiców korzysta z maksymalnie trzech równoczesnych zadań odczytu. Każde zadanie wykonuje żądania GET kolejno. Dobór katalogu, kategorii i parametrów nadal jest osobny dla każdego produktu; wyniki wracają do kolejności paczki, również przy różnej kolejności odpowiedzi.

## Zatrzymanie

Zatrzymanie przez użytkownika lub zmiana konta blokuje uruchamianie kolejnych zadań i następnych GET. Bieżące żądania mogą jeszcze zakończyć się w ramach dotychczasowych limitów transportu. Nieukończona pozycja nie uzyskuje gotowości. Błędy autoryzacji, uprawnień, limitu lub serwera przerywają partię bez automatycznych ponowień.

Tworzenie szkiców, wysyłka obrazów i późniejsze zapisy nadal przebiegają dotychczasową ścieżką. Kontekst odczytów nie dopuszcza żadnej metody innej niż GET. Końcowa walidacja przed zapisem zachowuje świeże dane i rejestr chroniący duplikaty/niepewne wyniki.

## Pamięć i zakres

Wspólne kategorie i parametry mają blokady zapobiegające równoczesnemu pobieraniu tego samego zestawu metadanych. Dane cache pozostają ograniczone i odseparowane według konta, środowiska oraz sesji. Kolejka zawiera najwyżej trzy zadania, a nie wszystkie pozycje ZIP. Adapter bez jawnego wsparcia bezpiecznego kontekstu odczytów jest obsługiwany sekwencyjnie.

Optymalizacja dotyczy przygotowania nowych szkiców. Kontrola zdjęć pozostaje osobnym etapem. Nie jest to równoległa publikacja ofert ani nowa kolejka zadań w bazie. Brak migracji i zależności. Bez nowej paczki do osobnego polecenia.

## Weryfikacja

- Ruff, formatowanie, mypy (275 modułów), 7 kontraktów importów i Bandit: bez błędów.
- Pełny przebieg poza GUI: 1406 testów przeszło, jeden DPAPI pominięty na Linuxie. Dodatkowy test kontroluje indeksy pozycji po przerwaniu odczytu.
- 60 testów GUI przygotowania, doboru, poprawiania, końcowej walidacji, wznowienia i małej partii przeszło. Końcowy przebieg 41 testów obejmuje rzeczywisty adapter z syntetycznym transportem oraz GUI korzystające z równoległego przygotowania.
- Bariery w testach potwierdzają rzeczywistą współbieżność trzech zadań bez testów zależnych od czasu sieci. Sprawdzono deduplikację metadanych, zachowanie kolejności i różnych kategorii, 401/403/429/503, brak ponowień, blokadę POST w kontekście odczytów i powrót do zwykłego kontekstu po zakończeniu.
- Diagnostyka techniczna poprawna. Bez rzeczywistych żądań do konta Allegro; natywnego Windows nie sprawdzano.
