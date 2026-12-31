# Domyślne ustawienia nowych ofert Allegro — zmiana robocza po 0.103.18

W Ustawienia → Domyślne ofert połączone konto może zapisać:

- ilość na produkt (0–10 000 000);
- opcjonalną walutę bazową, gdy paczka nie określa swojej waluty;
- stawki VAT według kodów krajów, bez narzuconych wartości;
- regułę kursową Allegro i rynki docelowe wybrane dotychczasowym formularzem konta.

Wybierz Wczytaj zapisane dla połączonego konta, uzupełnij pola i Zapisz domyślne.
Puste stawki VAT są pomijane. Przywróć początkowe edytuje formularz do ilości 1,
bez VAT/przelicznika i bez narzuconej waluty; zapis wymaga osobnego kliknięcia.
Błędna liczba, powtórzony kraj lub reguła innego konta nie nadpisują zapisu.

Nowy konfigurator otrzymuje zapisane wartości przed pokazaniem paczki. Kolejna
zmiana domyślnych nie aktualizuje otwartego konfiguratora, jego ręcznych zmian,
ani istniejących ofert Allegro. Ręczne poprawki, wyjątki poszczególnych pozycji
i jawne przywrócenie punktu roboczego mają pierwszeństwo. Waluta jawnie przekazana
przez paczkę ma pierwszeństwo przed domyślną; przelicznik jest inicjalizowany tylko
przy bazowej walucie PLN. Jeżeli nie ustawiono domyślnej waluty i nie ma jej w
paczce, użytkownik nadal musi ją wybrać. Zmiana waluty po inicjalizacji podlega
istniejącej walidacji przelicznika.

VAT jest propozycją ustawień, nie oceną podatkową. Kategorie Allegro mogą wymagać
innych stawek, rodzaju sprzedaży lub podstawy zwolnienia: dotychczasowe sprawdzenie
metadanych kategorii i reguły kursowej pozostaje obowiązkowe przed zapisem.
Usunięta na Allegro reguła nie zostaje zastąpiona automatycznie inną.

Osobny JSON v1 w podkatalogu `domyslne_ofert` katalogu danych aplikacji. Klucz pliku to skrót
identyfikatora konta i środowiska; token, login i sekret aplikacji nie są zapisywane.
Odnowienie tokenu zachowuje preferencje. Inne konto lub środowisko nie przejmuje
ustawień. Zapis atomowy: przerwane zastąpienie nie niszczy poprzedniej wersji.
Uszkodzony zapis jest zgłaszany zamiast cichego rozpoczęcia paczki z innymi danymi;
można poprawić wartości i ponownie zapisać je w Ustawieniach.

Brak migracji SQLite, nowych zależności, automatycznych zapisów/publikacji Allegro
oraz nowego modelu Produktu. Pobranie listy przeliczników wymaga połączonego konta;
sam zapis/odczyt preferencji działa lokalnie. Zakres dotyczy nowych ofert Allegro.

Testy syntetyczne: ponowne utworzenie magazynu, izolacja kont/środowisk i tokenów,
walidacja, przerwany zapis, uszkodzony plik i naprawa, zapis/odczyt panelu, waluta
EUR bez przelicznika PLN, ochrona ręcznych zmian i odtworzenie roboczego punktu,
pełne okno z nową paczką i zmianą konta w trakcie odczytu. Bez rzeczywistych
zapisów Allegro; natywnego Windows nie zweryfikowano. Bez nowej paczki do polecenia.
