# Wiele kategorii w jednej paczce nowych ofert Allegro

> Opis historyczny: nowsza dyspozycja usuwa automatyczny dobór kategorii. Zobacz [ręczne kategorie](RECZNE_KATEGORIE.md) i ADR-138.

Jedna paczka może zawierać produkty różnych kategorii. Konfigurator i tryb zaawansowany korzystają ze wspólnego przygotowania.

## Automatyczne przygotowanie

Włącz „Kategorie Allegro automatycznie dla każdego produktu paczki”. Przygotowanie pyta Allegro osobno o każdy tytuł, również po wcześniejszym przypisaniu wspólnej kategorii. Nie przenosi jednej kategorii na całą paczkę. Jednoznaczny istniejący produkt katalogowy dopasowany po poprawnym EAN ma pierwszeństwo. Jawnie wybrany produkt katalogowy pozostaje zachowany.

Brak lub kilka kategorii wymaga ręcznego wyboru; program nie wybiera pierwszej propozycji. Aby zachować własne kategorie, wyłącz automat. Ręczny wybór bez opcji zbiorczej zmienia jedną pozycję. Parametry uzupełnia się osobno dla grup kategorii.

## Przegląd kategorii

Akcja „Dobierz kategorie przez Allegro…” ponownie ocenia wcześniejsze przypisania i pokazuje tabelę propozycji do zatwierdzenia. Anulowanie pozostawia ustawienia bez zmian. Odrzucona propozycja nie jest narzucana ponownie przez przygotowanie; ponowne włączenie automatu resetuje te wyłączenia. Zmiana kategorii usuwa niezgodne parametry.

## Istniejący katalog i bezpieczeństwo

Dopasowanie po unikalnym poprawnym EAN działa również przy ręcznej kategorii. Pominięcie EAN jest respektowane. Niejednoznaczny katalog wymaga decyzji użytkownika. Pewne odrzucenie HTTP422 pozwala jednokrotnie sprawdzić istniejący produkt; timeout i niepewny POST nie są ponawiane. Rejestr wysyłki zachowuje pierwszeństwo.

Dobór kategorii wykonuje odczyty GET. Zapis nowych szkiców nadal wymaga dotychczasowego potwierdzenia i walidacji parametrów, GPSR oraz dostawy. Nie zmienia kategorii już aktywnych ofert. Brak migracji i nowych zależności. Wydanie 0.103.14.
