# Parametry mieszanej paczki — zmiana robocza

Polecenie właściciela „dalej” kontynuuje usprawnienia przygotowania ofert Allegro.

## Wybór grupy

Zaznacz zakres i otwórz zbiorcze uzupełnianie parametrów. Przy wielu kategoriach lub trybach pojawia się tabela: kategoria, nazwa, nowy produkt/katalog, liczba pozycji i gotowość bieżącego planu. Pod tabelą widać produkty wybranej grupy. Zatwierdzenie otwiera istniejący formularz tylko dla tej grupy; anulowanie niczego nie zmienia.

## Uzupełnianie braków

W formularzu zbiorczym zaznacz „Uzupełnij tylko puste pola — zachowaj istniejące wartości”, a następnie wybierz pola i wartości do zastosowania.

- Produkt z własną wartością zachowuje ją; wspólną wartość dostanie tylko pozycja z pustym polem.
- Ustawione źródła SKU/EAN, również domyślne źródła nowych produktów, są chronione. Nie zastępujemy indywidualnych kodów wspólnym kodem.
- Niepoprawne niepuste wartości wymagają zwykłej edycji. Tryb braków nie uznaje ich za puste i nie poprawia samodzielnie.
- Pomijanie EAN jest osobną, jawną opcją formularza.
- Standardowy tryb pozostaje domyślny: zmienia zaznaczone pola zgodnie z dotychczasowym działaniem.

Przykład: produkt A ma kolor „czarny”, produkt B nie ma koloru. W trybie braków wpisanie „niebieski” zachowa kolor produktu A i uzupełni kolor produktu B. Pozostałe kategorie, ceny, ilości i dane źródłowe nie są zmieniane. Formularz podaje liczbę zmienionych ofert; brak rzeczywistych zmian nie unieważnia planu.

Zmiany są przygotowywane dla całej grupy przed zastosowaniem. Zmiana konta lub danych wybranego zakresu podczas edycji blokuje zapis starego formularza. Po uzupełnieniu ponownie sprawdź paczkę. Gotowość wynika z walidacji planu, nie z samego otwarcia formularza.

Brak migracji i zależności. Bez zapisów na koncie Allegro i bez nowej paczki do osobnego polecenia.

## Weryfikacja

- Ruff, formatowanie, mypy (273 moduły), 7 kontraktów importów i Bandit: bez błędów.
- 1394 testy poza GUI przeszły; jeden test natywnego DPAPI pominięty na Linuxie.
- Końcowy łączny przebieg 71 testów GUI przeszedł, obejmując grupy kategorii, edycję zbiorczą, zachowanie własnych kodów, formularze sprzedaży i pomoc przy błędach.
- Testy izolowanych formularzy inicjalizują teraz motyw przed widgetami, zgodnie ze startem OknoVexLab. Usuwa to różnicę w kolejności startu testów, która powodowała natywną awarię Qt przy późnym ustawianiu Fusion w łącznym przebiegu. Reguły i wygląd aplikacji pozostają bez zmian.
- Dane testowe są syntetyczne. Nie wykonywano rzeczywistych zapisów Allegro ani testów na natywnym Windows.
