# ADR-138 — Kategorie nowych produktów wybierane ręcznie

Status: realizacja nowszej dyspozycji właściciela po zgłoszeniu limitu HTTP429:
„proponuję usunięcie automatycznego dobierania kategorii”. Zmiana robocza po 0.103.19.
Zastępuje część ADR-134 dotyczącą automatycznych sugestii/przypisań kategorii.

Decyzja: usunąć zbiorczy dobór kategorii i wyszukiwanie tytułów podczas przygotowania.
Zachować ręczny wybór oraz jednoznaczne dopasowanie istniejącego katalogu po EAN.
Kategorie wczytane wcześniej nie są kasowane lub przenoszone bez decyzji użytkownika.
Starsze pole automatyczny w ustawieniach pozostaje kompatybilne, ale nie zezwala
na odpytywanie sugestii kategorii podczas przygotowania.

Nie zmienia się model Produktu, struktura paczki ani rejestr zapisów. Wspólna
kategoria jest wyborem użytkownika dla jawnego zakresu. Brak kategorii nowego
produktu blokuje przygotowanie. Różne kategorie i grupowanie parametrów pozostają.

Alternatywa: dalsze automatyczne kontynuowanie sugestii po HTTP429 zostało
odrzucone przez nowszą dyspozycję. API nadal ma własne limity dla pozostałych
odczytów i zapisów. Szczegóły i dowody: ../RECZNE_KATEGORIE.md.
