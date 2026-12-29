# Pełne okna parametrów i GPSR (10.12.2026)

Na polecenie właściciela Parametry oraz GPSR/dostawa/warunki otwierają się jako zmaksymalizowane zwykłe okna, z zachowaniem systemowego paska tytułu, przywracania i zmiany rozmiaru. Wykorzystują dostępny ekran bez zasłaniania paska zadań.

Parametry wymagane i grupy dodatkowe przechodzą pomiędzy jedną, dwiema i trzema kolumnami. Na niższym ekranie nagłówek i marginesy są mniejsze; pomoc nagłówka pozostaje w podpowiedzi. Źródła, zaznaczenia, wartości, EAN i zastosowanie nie zmieniają znaczenia. Długie listy pozostają przewijalne, aby wszystkie pola były dostępne także dla kategorii ze 100 parametrami.

GPSR układa producenta i osobę odpowiedzialną obok bezpieczeństwa na szerokim ekranie, a pionowo w węższym oknie. Na niskim ekranie boczne opisy są dostępne w podpowiedziach, a edytor ma mniejszą wysokość. Dostawa i warunki używają etykiet obok pól, jeśli pozwala szerokość. Nawigacja, stan, tekst bezpieczeństwa i walidacja pozostają zachowane.

Testy obejmują otwarcie zmaksymalizowane, przywrócenie okna, zmianę liczby kolumn bez utraty wartości, widoczną stopkę oraz GPSR ze szablonami i dostawę z własnym adresem nadania. Pomiar odbywa się w Qt offscreen; nie zastępuje testu natywnego Windows i DPI.

Bez migracji, API i nowych zależności. Zmiany po 0.103.5 zawarte w zbiorczym wydaniu 0.103.6 na polecenie właściciela.
