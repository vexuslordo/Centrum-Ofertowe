# VexLab 0.100.4 — nowy wygląd uzupełniania danych szkicu

04.12.2026, polecenie właściciela: wygląd według dwóch pierwszych screenów
i uniwersalny formularz parametrów według wklejonych wytycznych. Natywne
PySide6, zachowana logika parametrów Allegro.

## Widok

Karta produktu z rzeczywistą nazwą i ID kategorii, zdjęciem z istniejącej
pamięci podręcznej albo neutralną ikoną przy braku wczytanego zdjęcia.
Otwarcie formularza nie pobiera dodatkowych zdjęć ani ścieżki kategorii.
Panel informacji i osobna karta opcji pomijania EAN. Dwie zakładki
z rzeczywistą liczbą prezentowanych parametrów: Wymagane i Dodatkowe.

Każdy parametr ma kartę, czytelną nazwę, oznaczenie wymagania oraz informację
o wartości wpisanej lub źródle z paczki. To opis stanu kontrolki, nie
potwierdzenie walidacji całej paczki. Zaznaczenie do zmiany działa jak
wcześniej: zmiana wartości wybiera pole, odznaczenie zachowuje dotychczasowe
wartości. Nazwę pola można kliknąć, a checkbox obsługiwać klawiaturą.

Dodatkowe parametry są grupowane prezentacyjnie po nazwach: producent,
logistyka, handel międzynarodowy, stan i grupa pozostałych parametrów.
To układ interfejsu, nie nowe metadane API ani przypisanie właściciela danych.
Nieznane nazwy trafiają do grupy pozostałych. Na szerokim oknie grupy są
w dwóch kolumnach, na mniejszym w jednej; każdą można zwinąć bez utraty pól.
Lista pól jest przewijana, podsumowanie i akcje pozostają w stałej stopce.
Inter, lokalne ikony Lucide i ciemna paleta; jasny motyw zachowany.

## Zachowane działanie

Bez zmian wymagań parametrów, serializacji, wyboru produktów i kategorii,
źródeł SKU/EAN, ceny pojedynczej oferty, pomijania EAN oraz zakresu zmiany.
Zachowane jawne Użyj SKU, źródła zaawansowane, zapisane taryfy i poprzedni
powód odrzucenia. Formularz pokazuje tylko parametry otrzymane z kategorii;
bez przykładowych pól lub jednostek ze screena. Istniejące typy kontrolek
i modeli pozostają bez zmian, bez dodawania nieobsługiwanych typów danych.
Istniejąca biblioteka taryf pozostaje biblioteką taryf — nie udaje nowych
profili kompletnego formularza. Zastosuj nadal zmienia dane robocze paczki,
nie wysyła ofert; anulowanie nie zmienia ustawień. Brak migracji i nowych
baz/kopii. Okno wyboru kategorii z 0.100.3 bez zmian.

## Sprawdzenia

Kontrole wykonane w częściach: 1968 testów zaliczonych, 1 pominięty (DPAPI tylko
Windows). Po dodaniu liczników dostosowano starszą asercję nazw zakładek.
Wykryto też konflikt przeliczania układu podczas pierwszej zmiany stylu Qt;
przeliczanie kart i kolumn odroczono z kontekstem obiektu do kolejki Qt.
Testy zmiany stylu i motywów ponownie przechodzą bez izolowania pojedynczych
testów lub wyłączania zachowania.

Ruff, formatowanie, mypy (247 plików), 7 kontraktów importów i Bandit poprawne.
Audyt zależności produktu i dev bez znanych podatności. Świeża paczka:
54 testy parametrów, źródeł, EAN, taryf i ustawień oraz start całej aplikacji
na pustym katalogu danych poprawne; metadane 0.100.4.dev0.

Sprawdzone formularze 1, 10, 50 i 100 parametrów, oba motywy oraz
1536×1024, 1366×768 i 760×640: brak poziomego przewijania, dostępna stopka,
zachowanie wartości po zwinięciu grup, przełączeniu źródła i zakładek.
Anulowanie nie zmienia ustawień/zaznaczenia, istniejące testy obejmują
pomijanie EAN, automatyczny wybór zmienionych pól i Użyj SKU. Zrzuty
rzeczywistych widgetów sprawdzone w Linux/offscreen. Natywny odbiór Windows
i prawdziwe konto Allegro nie były sprawdzane.
