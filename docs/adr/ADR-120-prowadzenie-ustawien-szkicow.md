# ADR-120 — prowadzenie przez ustawienia szkiców

Data: 03.12.2026. Przyjęte w zakresie poleceń właściciela: intuicyjne GPSR,
dostawa i warunki oraz mniej kliknięć w parametrach, potwierdzenie zastosowania.

## Decyzja

Trzy dotychczasowe sekcje GPSR/dostawy/warunków otrzymują stan uzupełnienia,
podsumowanie braków i nawigację. Błędy walidacji mają identyfikator pola
w przypadku użycia. Dotychczasowe sprawdz_ustawienia zachowuje kolejność i treść
komunikatów. GUI korzysta z tych samych reguł, kierując do pierwszego braku.
Uzupełnienie sekcji nie stanowi potwierdzenia prawnej zgodności GPSR ani odczytu
oferty z Allegro. Dopiero Zastosuj zatwierdza ustawienia w bieżącej paczce.

W parametrach zbiorczych jawna edycja pola automatycznie zaznacza je do zmiany.
Odznaczenie nadal pozwala zachować indywidualne wartości. Inicjalizacja formularza
nie wybiera pól. Przycisk SKU korzysta z istniejącego źródła per produkt, bez
kopiowania SKU pierwszej pozycji na całą paczkę. Przed zastosowaniem widoczny jest
licznik pól i ofert. Niezmienione ustawienie pomijania EAN pozostaje osobne dla
każdego produktu. Nie dodajemy automatycznego zgadywania wartości ani kategorii.

Po przyjęciu zmian komunikat w głównym ekranie wskazuje zakres i zatwierdzenie
w paczce. W osadzeniu jest widoczny także po odświeżeniu widoku. Następna zmiana
lub operacja czyści ten stan. Potwierdzenie nie wymaga dodatkowego kliknięcia.

## Konsekwencje i weryfikacja

Bez migracji, dodatkowych kopii i nowych żądań marketplace. Testy: nawigacja do
braku, zachowanie danych, aktualizacja postępu, automatyczny wybór edytowanego
pola, SKU jednym kliknięciem, indywidualny EAN i widoczność potwierdzenia w paczce.
