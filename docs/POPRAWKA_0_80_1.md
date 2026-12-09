# 0.80.1 — osobna zakładka wiadomości Allegro

Na polecenie właściciela centrum odczytu rozmów jest dostępne także jako
**Sprzedaż → Allegro → Wiadomości**, obok Ofert i Zamówień. Nie wymaga wyboru
zamówienia. Zakładka pokazuje rozmowy konta bez wstępnego filtra loginu.

Pierwsze otwarcie zakładki pobiera stronę rozmów. Powrót zachowuje wybraną
rozmowę i filtr; nie uruchamia ponownego pobrania całej listy. Dostępne są
jawne Odśwież rozmowy/rozmowę i osobne strony obu list. Bez połączenia lub
zgody wyświetlana jest instrukcja włączenia dostępu, bez próby odczytu.

Po zmianie konta dane poprzedniej sesji są usuwane, a jej spóźnione wyniki
odrzucane. Widok nowego konta wymaga aktywacji zakładki lub odświeżenia.
Przycisk Wiadomość przy zamówieniu nadal otwiera okno z filtrem loginu;
oba miejsca używają wspólnego panelu i istniejącego przypadku użycia.

Dotychczasowe uprawnienie allegro:api:messaging wystarcza; nie trzeba
ponownie zatwierdzać zgody, jeśli wiadomości działały w 0.80. Nadal tylko
odczyt, bez wysyłania odpowiedzi, PUT /read, pobierania załączników,
zapisu danych klientów do bazy i migracji. Zakres filtra to bieżąca strona.

Weryfikacja: testy zakładek, zachowania rozmowy przy przełączaniu,
czyszczenia danych, starego okna oraz istniejącej paginacji i uprawnień.
Kontrole projektu i renderowanie obu motywów. Odbiór Windows/DPI pozostaje
ręczny, testy nie pobierają rzeczywistych wiadomości klientów.
