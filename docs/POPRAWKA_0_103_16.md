# VexLab 0.103.16 — kontynuacja doboru kategorii po limicie Allegro

Wydanie na polecenie „poporszę paczkę”. Zawiera wszystkie zmiany 0.103.15 oraz:

- zachowanie propozycji odczytanych przed HTTP429 i możliwość ich zatwierdzenia;
- kontynuację pozostałych pozycji po ponownym kliknięciu doboru;
- zachowanie ręcznych ustawień wstrzymanych pozycji;
- komunikat o pozostałym czasie oczekiwania i blokadę kolejnych odczytów tej sesji
  zgodnie z Retry-After (60 sekund, jeśli Allegro nie poda czasu).

Bez automatycznego ponawiania zapisów, migracji i nowych zależności. Ograniczenia
API mogą nadal wystąpić po odczekaniu. Szczegóły: LIMIT_DOBORU_KATEGORII.md.

Weryfikacja poprawki przed pakowaniem: 1408 testów poza GUI przeszło, jeden test
natywnego Windows DPAPI pominięty; testy GUI kategorii i równoległego przygotowania
oraz kontrole ruff, mypy, granic importów i Bandit zaliczone. Testy syntetyczne,
bez zapytań lub zapisów na koncie użytkownika. Nie zweryfikowano natywnego Windows.
Paczka źródłowa z dotychczasowym launcherem, nie instalator.
