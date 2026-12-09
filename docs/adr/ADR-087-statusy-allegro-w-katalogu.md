# ADR-087 — zielone kropki Allegro w Produktach

Status: polecenie właściciela 2026-11-17. Produkty mają pokazywać aktywną
ofertę na połączonym koncie; brak lokalnego powiązania nie dowodzi braku
oferty. Dostępność lokalna nadal ręczna, niezależna od publikacji i zapasu.

Pełny GET listy konta w tle, istniejące stronicowanie i walidacja kompletności.
Oddzielna instancja stanu stronicowania zapobiega kolizji z importem. Neutralny
model odczytu i dopasowanie w przypadkach użycia: pełne SKU po trim/casefold
zgodnie z unikalnością lokalnego SKU, nigdy skrócony tekst, tytuł lub sam EAN.
ACTIVE daje zieloną kropkę. Inne stany albo brak dopasowania: szara; podpowiedź
z kontem, środowiskiem, czasem UTC, ID i statusami. Szara nie oznacza braku
asortymentu. Liczba aktywnych ofert w danych dostępności odczytu, bez SQL w GUI.

Odczyt po połączeniu, ręczne Więcej akcji → Sprawdź Allegro / Odśwież oraz co 5 minut.
Przy początku odczytu, błędzie, anulowaniu i zmianie/rozłączeniu konta brak
zielonego potwierdzenia. Spóźnione wyniki starej sesji/generacji ignorowane.
Widoczny postęp w pasku stanu i podpowiedzi przycisku, przycisk zatrzymania.
Nie blokuje edycji katalogu. Przechowywanie tylko w pamięci do następnego
odczytu, nie historia magazynu i nie potwierdzenie aktualnego zapasu sztuk.

Nie zmienia bazy, producentów, lokalnej dostępności ani ofert Allegro. Filtry
zapisanych powiązań pozostają lokalne i są tak nazwane, nie udają filtra
bieżącego odczytu. PrestaShop pozostaje odłożony zgodnie z poleceniem.
Nagłówek checkboxa i zdjęć wyrównany; brak zaznaczania nagłówka i ramki fokusu
w wąskiej komórce zaznaczenia. Fokus pozostałych komórek zachowany.
