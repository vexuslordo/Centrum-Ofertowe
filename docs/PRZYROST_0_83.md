# 0.83 — przewijanie rozmów, polskie znaki i wspólny styl KPI

Zmiany na polecenia właściciela 23.11.2026 po sprawdzeniu Wiadomości 2.0.

## Lista bez przycisków stron

Rozmowy doładowują się przy przewijaniu do dolnej krawędzi. Każda porcja
zawiera do 20 wątków, zgodnie z API. Nie ma Poprzednie/Następne przy liście.
Kolejne wątki są dopisywane bez kasowania listy, zmiany otwartej rozmowy,
pozycji przewijania, szkicu lub notatki. Powtórzone ID między porcjami nie
powodują duplikatów. Jednocześnie trwa najwyżej jeden odczyt listy.

Filtry i KPI dotyczą **wszystkich wczytanych rozmów**, co opisują etykiety.
Nie jest to łączna liczba całej skrzynki przed jej odczytaniem. Daty, login
oraz pobrane podglądy filtrujemy lokalnie. Przewijanie filtrowanej listy
może wczytać kolejną porcję; samo wpisanie frazy nie pobiera reszty skrzynki.

Błąd doładowania zachowuje już wczytane rozmowy. Ponów wczytywanie wykonuje
jawną kolejną próbę; nie ma pętli automatycznych ponowień po błędzie lub
limicie Allegro. Odśwież resetuje listę do pierwszej porcji. Zmiana konta
czyści dane i odrzuca spóźnione wyniki poprzedniej sesji.

Przyciski starszych/nowszych wiadomości wewnątrz samej rozmowy pozostają
bez zmian; polecenie dotyczyło listy rozmów po lewej.

## Polskie znaki

Jedna warstwa encji HTML z treści i tematu jest odkodowywana do zwykłego
tekstu: np. `&oacute;` → ó, encje numeryczne → odpowiadające litery. Poprawka
obejmuje bąbelki, temat, podgląd na liście i wyszukiwanie. Następnie tekst
jest nadal escapowany do szablonu widoku. Zakodowane znaczniki nie stają
się aktywnym HTML, nie pobierają zasobów i nie otwierają linków.
Nie zmieniamy oryginalnych danych z API i niczego nie odsyłamy do Allegro.

## Styl

Pięć KPI wykorzystuje ten sam KafelekKPI co Dashboard: gradient, duża liczba,
kolorowa ikona w tle i wspólna typografia. Zachowano pięć kart oraz brakujące
wartości „—”. Panel klienta ma kolorowe ikony zakupów, wartości, daty i logo
Allegro, z delikatnym tłem. Oba motywy pozostają obsługiwane.

## Weryfikacja

Testy encji nazwanych i numerycznych, pojedynczego dekodowania i zachowania
blokady HTML; przewijania, deduplikacji, zachowania pozycji/szkiców, błędów,
jawnego ponowienia, zmiany konta i niezależnych odczytów listy/wiadomości.
Kontrole projektu, audyt zależności i czysta instalacja. Testy tylko z danymi
syntetycznymi. Windows/DPI pozostają do ręcznego odbioru.
