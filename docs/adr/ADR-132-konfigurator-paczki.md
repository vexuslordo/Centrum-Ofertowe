# ADR-132: Konfigurator paczki oparty na istniejącym przygotowaniu

Status: zatwierdzony do implementacji przez właściciela 10.12.2026 („Tak, zróbmy to”, ten sam styl, responsywny układ).

## Scenariusz i zakres

Po wczytaniu ZIP operator może przejść do zakładki Konfigurator paczki i kolejno ustawić: dane paczki, produkt Allegro, parametry, GPSR, dostawę/warunki, ceny/VAT oraz podsumowanie. Dotychczasowy widok pozostaje w Trybie zaawansowanym. Przełączenie trybu i kroków zachowuje aktywne ustawienia.

To prowadzenie procesu, nie nowy agregat. Produkt nadal należy do lokalnego katalogu; dane GPSR, parametry i ceny kanału pozostają ustawieniami istniejącego przypadku użycia przygotowania. Konfigurator nie dodaje reguł walidacji, SQLite, migracji ani drugiego klienta integracji.

## Decyzja

- Jedna instancja przygotowania, wspólne ustawienia i plany. Formularze i akcje delegują do istniejących scenariuszy.
- Cała paczka / zaznaczone produkty / jedna pozycja są jawnym zakresem. Pusty wybór nie oznacza całej paczki. Akcja na całej paczce odsłania także pozycje ukryte przez filtry. Waluta i domyślna ilość pozostają globalne, zgodnie z obecnym modelem.
- Krok można pominąć i odwiedzić ponownie; gotowość wysyłki ustala dotychczasowe końcowe sprawdzenie. Błędy są pokazywane per produkt. Wysyłka zachowuje osobne potwierdzenie i blokady niepewnego zapisu.
- GPSR/dostawa otwierają ten sam formularz na właściwym kroku, bez osobnego zapisu częściowego. Produkt z katalogu jest dobierany pojedynczo, parametry zbiorcze zachowują ograniczenie jednej kategorii.
- Punkt roboczy jest jawnym checkpointem RAM konfiguracji Allegro aktywnej sesji. Można go przywrócić przed wysyłką; po zmianie konta, rozpoczęciu operacji lub wynikach zapisu nie wolno nadpisywać stanu. Nie przechowuje tokenów, nie jest trwałym szkicem ani zapisem po zamknięciu programu. Ustawienia PrestaShop nadal edytuje Tryb zaawansowany.
- Cała nawigacja bez wywołań integracji. Wywołania wymagają jawnej akcji; zapisy do Allegro i lokalnego katalogu pozostają w obecnej warstwie przypadków użycia.

## Warstwy i testy

Zmiany w GUI oraz dokumentacji. Brak nowych importów do domeny, portów i schematów. Model postępu odczytuje istniejące walidatory; nie certyfikuje zgodności ani nie zastępuje walidacji Allegro.

Odbiór obejmuje oba motywy, zmiany rozmiaru, zachowanie danych między krokami/trybami, pusty zakres, zakres mimo filtrów, przywracanie rabatów, blokady po zmianie sesji i wysyłce oraz domyślne Nie w potwierdzeniu. Dotychczasowe testy kanałów nadal sprawdzają własny panel Allegro/PrestaShop, rozróżniony nazwą od nowego przełącznika trybów.
