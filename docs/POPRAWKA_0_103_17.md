# VexLab 0.103.17 — odnowienie sesji bez blokowania konfiguratora

Wydanie na polecenie „paczka”. Zawiera całość 0.103.16 oraz poprawkę odnowienia
zapamiętanego połączenia Allegro. Odświeżanie tokenu nie usuwa chwilowo sesji
i nie unieważnia przez to otwartego konfiguratora. Rozpoczyna się w tle od
120 sekund przed wygaśnięciem, gdy panel Allegro nie jest zajęty.

Konfiguracja paczki pozostaje zachowana. Podczas operacji konfiguratora nowy
token oczekuje na jej zakończenie. Zmiana konta, środowiska lub aplikacji/uprawnień,
cofnięcie zgody oraz jawne rozłączenie nadal blokują dalsze żądania. Spóźniona
odpowiedź nie przywraca rozłączonego konta. Nie ponawia się automatycznie zapisów.

Szczegóły i ograniczenia: ODNOWIENIE_SESJI_KONFIGURATORA.md.
Bez migracji danych i nowych zależności. ZIP źródeł z launcherem Windows,
nie instalator. Weryfikacja poprawki: testy GUI połączenia, odnowienia i pełnego
okna aplikacji, przypadków użycia sesji oraz kontrole kodu zaliczone. Testy
syntetyczne Linux bez zapytań lub zapisów na koncie użytkownika; natywnego
Windows nie zweryfikowano.
