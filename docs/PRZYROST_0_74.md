# 0.74 — kompaktowe Cenniki według referencji

Na polecenie właściciela zmieniono wyłącznie prezentację Cenników.
Cztery KPI mają wysokość 88 px i dotychczasowe ikony 40 px. Od szerokości
1100 px pozostają w jednym rzędzie nad środkową tabelą. Prawy panel obejmuje
pełną wysokość obszaru pracy; nie jest wypychany poniżej KPI. Lista producentów
ma zwarte karty 86 px. Zachowane są lokalne loga użytkownika i wybór cennika.

Tabela ma wiersze 56 px, odrębną kolumnę SKU i opis pod nazwą, jeśli istnieje.
Wartości netto, VAT, EAN i pełny opis pozostają w szczegółach oraz kolumnach
źródłowych. Filtry korzystają z dotychczasowych statusów i całego indeksu.
Zakładki mają podkreślenie i rzeczywiste liczniki. Niewdrożone filtry wzrostu,
spadku i braku w katalogu nadal mają wyjaśnienie w Więcej filtrów; nie zmieniono
reguł klasyfikacji. Nie dodano fikcyjnej średniej, trendów ani dat 30-dniowych.

Szczegóły mają większe logo, nagłówek produktu i zwarte wiersze etykieta–wartość.
Zachowano dodatkowe pola użytkownika, źródło i cenę bazową. Istniejące akcje:
dodanie do katalogu, historia wydań, przejście do producenta, różnice i ustawienie
loga pozostają dostępne. Pokaż różnice i logo przeniesiono do Więcej akcji.
Historia wydań nie została przemianowana na nieistniejącą pełną historię cen.

Wersja zawiera również poprawkę stopki i lewego panelu ofert opisaną w
POPRAWKA_0_73_2.md, nieopublikowaną osobno. Bez zmian API, przypadków użycia,
źródeł danych lub schematu. Brak automatycznych operacji na Allegro.

Weryfikacja obejmuje istniejące testy zachowania, oba motywy, mniejszy obszar
roboczy oraz pełne kontrole w osobnych procesach GUI. Ręczny odbiór Windows/DPI
pozostaje do wykonania. Test responsywności dostosowano do wymagania, aby panel
szczegółów był widoczny również przy 1366 px, z zachowanym ręcznym zwijaniem.
