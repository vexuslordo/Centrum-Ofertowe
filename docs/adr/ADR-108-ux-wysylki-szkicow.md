# ADR-108 — czytelny przebieg wysyłki szkiców

Zakres właściciela z 30.11.2026: poprawić funkcjonalność i intuicyjność wysyłki szkiców Allegro. To zmiana prezentacji i obsługi kontrolek istniejącego scenariusza; nie zmienia domeny, planów ani zleceń zewnętrznych. Szczegóły [przyrostu 0.85](../PRZYROST_0_85.md).

GUI rozdziela gotowość przed wysyłką, postęp bieżącego etapu i wynik potwierdzonego tworzenia. Nowy pomocniczy moduł prezentacja_wysylki zawiera wyłącznie liczniki DTO i opisy etapów. Nie zna HTTP, SQLite ani nie zleca pracy. Podsumowanie przy potwierdzeniu używa dotychczasowego _mozna_wyslac oraz przechwyconego zakresu; nie zmienia walidacji biznesowej.

Przyciski prezentują bieżący zakres i dostępne działanie. Odczyt wyników jest aktywny tylko, gdy w tym zakresie są niepewne wyniki/ustawienia. Nie zmienia to przypadku użycia GET ani rejestru bezpieczeństwa. Nie uruchamiamy automatycznej wysyłki lub ponowienia po timeout/401/403/429, nie odblokowujemy ID, nie publikujemy ofert. Zatrzymanie nadal ustawia istniejący Event; aktualizujemy jedynie feedback kontrolki i komunikat.

Przelicznik zachowuje osobny etap i własną liczbę kwalifikujących się szkiców. Numer paczki nie jest przedstawiany jako licznik tego etapu. Nie zastępujemy modelu postępu, nie dodajemy drugiego paska i nie przywracamy osobnego okna.
