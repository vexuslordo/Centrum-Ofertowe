# VexLab 0.99.1 — zamówienie bezpośrednio w panelu klienta

04.12.2026. Poprawka zgodna ze wskazanym przez właściciela panelem Wiadomości.

Po **Powiąż i zapamiętaj** w sekcji **Powiązane zamówienia** pojawia się karta:

- produkty, ilości, SKU i ceny jednostkowe;
- kwota i data zakupu;
- status zakupu, realizacji i płatności;
- metoda dostawy.

Przy kilku powiązaniach wybierz zamówienie z listy — jego karta ładuje się
poniżej. Po ponownym otwarciu rozmowy karta pierwszego zamówienia wczytuje się
automatycznie, bez używania przycisku Pokaż zamówienie. **Pełny podgląd** otwiera dodatkowe okno z wszystkimi pozycjami; karta pokazuje
pierwsze trzy pozycje i liczbę pozostałych.

**Odśwież** w karcie zamówienia pobiera jego bieżący stan. Błąd odczytu pokazuje się
w tym samym panelu i pozwala ponowić próbę. Powiązanie pozostaje zapisane.
Odłączenie lub zmiana rozmowy usuwa poprzednie dane z karty. Spóźniona
odpowiedź nie podmienia zamówienia wybranego później.

Dane szczegółowe są odczytywane z Allegro i pozostają w pamięci. Trwale
zapisywane są nadal tylko identyfikatory powiązań z 0.99; nie powstaje
kopia zamówień ani dodatkowe kopie katalogu Produktów. Schematy bez zmian.
Zachowaj istniejący katalog danych przy aktualizacji programu.

## Sprawdzenia wydania

Pełne scripts/check.py --osobne-procesy-gui: 1929 testów zaliczonych,
1 test Windows DPAPI pominięty w Linux. Ruff, formatowanie, mypy (244 moduły),
kontrakty importów, Bandit i diagnostyka poprawne. Audyt zależności produktu
oraz dev: bez znanych podatności.

Świeżo rozpakowana paczka: 27 testów powiązań i panelu, wersja z metadanych
0.99.1.dev0 oraz start całej aplikacji na pustym katalogu danych poprawne.
Rendery kontrolne prawdziwego GUI: ciemny/jasny motyw, 1366×768 i 1920×1080.
Sprawdzone zawijanie nazw, brak przewijania poziomego, kontrast i przewinięcie
do nowej karty. Wyłącznie syntetyczne dane testowe.
Bez testów na prywatnym koncie Allegro i bez odbioru na Windows.
Decyzja: [ADR-126](adr/ADR-126-zamowienie-w-panelu-klienta.md).
