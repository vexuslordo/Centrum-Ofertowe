# ADR-126 — zamówienie widoczne w panelu klienta rozmowy

Status: zaakceptowane poleceniem właściciela, 04.12.2026.

Właściciel: „jak powiążę zamówienie z klientem to chce aby to zamówienie
się wyświetlało tutaj w tym panelu”, ze wskazaniem panelu klienta Wiadomości.

## Zachowanie

Pod listą powiązanych zamówień pokazujemy kartę wybranego zamówienia:
produkty, SKU, ilości i ceny jednostkowe, kwotę, datę zakupu, rzeczywiste
statusy zakupu/realizacji/płatności oraz metodę dostawy. Używamy istniejących
polskich etykiet i kolorów statusów, bez zmian ich znaczenia. Braki są jawne.
Trzy pierwsze pozycje są widoczne w karcie; resztę obejmuje licznik oraz
istniejący Pełny podgląd zamówienia. Lista pozwala zmieniać widoczne zamówienie.

Po potwierdzonym powiązaniu wykorzystujemy ZamowienieAllegro zwrócone
przez odczyt kontrolny z ADR-125, więc podgląd pojawia się od razu bez
kolejnego GET. Po zastosowaniu panel przewija się do nagłówka nowej karty.
Po ponownym otwarciu rozmowy czytamy zapamiętane identyfikatory i automatycznie
pobieramy szczegóły jednego wybranego zamówienia. Zastępuje to wcześniejszy
wyłącznie ręczny odczyt szczegółów z ADR-125, zgodnie z obecnym poleceniem.
Nie skanujemy całej historii klienta i nie pobieramy wszystkich powiązań w tle.
Zmiana wyboru i Odśwież zamówienie uruchamiają odczyt tylko wybranej pozycji.

## Warstwy, trwałość i bezpieczeństwo

To model prezentacji istniejącego zamówienia kanału, bez nowego Produktu,
Klienta lub Zamówienia domenowego. GUI korzysta z istniejącego przypadku
użycia szczegoly(), który kontroluje sesję, scope orders:read, UUID, login
rozmowy i zapamiętany buyer.id. HTTP pozostaje w adapterze, poza wątkiem GUI.
Nie ma zapisów Allegro ani nowych uprawnień. Cała treść prezentowana jest
jako PlainText, bez zasobów/HTML i bez ujawniania danych w logach.

Lista powiązań, sesja, rozmowa i wybrany identyfikator oraz numer żądania
chronią callbacki. Zmiana rozmowy/konta, odłączenie i nowszy odczyt unieważniają
stare odpowiedzi. Przy zmianie wyboru karta czyści stare dane; przy błędzie
pokazuje komunikat i Ponów/Odśwież, nie usuwa zapamiętanego powiązania.

Pełne szczegóły nadal tylko w RAM. Sidecar powiązań pozostaje w schemacie1,
katalog w13 i GPSR1; bez migracji i nowych kopii. Backup/odtworzenie i izolacja
konta/środowiska z ADR-125 bez zmian. Nie wyliczamy zakupów, wartości całego
klienta i daty początku relacji z podzbioru ręcznie powiązanych zamówień.

## Odbiór

Test GUI obejmuje natychmiastowy podgląd, ponowne otwarcie programu,
przełączanie zamówień i rozmów, błąd/ponowienie, odłączenie, zmianę sesji,
spóźnione odpowiedzi, zwykły tekst, długie nazwy, oba motywy i dwa rozmiary.
Zachowane testy kontrolnego odczytu kupującego oraz izolacji SQLite.
Testy i rendery wyłącznie na danych syntetycznych, bez prywatnych kont.
