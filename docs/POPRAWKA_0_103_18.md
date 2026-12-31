# VexLab 0.103.18 — pobieranie list GPSR po odnowieniu autoryzacji

Wydanie na polecenie „paczka”. Zawiera całość 0.103.17 oraz poprawkę pobierania
list producentów GPSR, osób odpowiedzialnych, dostaw i warunków sprzedaży.

Odczyt zatrzymuje się po pierwszym odrzuceniu autoryzacji. Formularz korzysta
z istniejącego odnowienia zapamiętanego połączenia i raz ponawia pobranie list
po przekazaniu nowej sesji konfiguratorowi. Zachowuje wpisany tekst i ustawienia.
Powtórne odrzucenie kończy próbę błędem bez pętli. Brak zapamiętanego połączenia
lub cofnięta zgoda wymagają połączenia konta w Ustawieniach. HTTP403 nadal
wymaga sprawdzenia uprawnień, a zamknięty formularz nie ponawia odczytu.

Szczegóły: GPSR_ODNOWIENIE_AUTORYZACJI.md. Bez migracji danych, nowych zależności
oraz ponawiania zapisów ofert. ZIP źródeł z launcherem Windows, nie instalator.
Poprawka sprawdzona testami syntetycznymi GUI GPSR, odnowienia sesji i pełnego
okna aplikacji, adaptera słowników oraz kontrolami kodu. Weryfikacja Linux,
bez rzeczywistych zapytań lub zapisów na koncie użytkownika. Natywnego Windows
nie zweryfikowano.
