# 0.76.1 — jednolite tło listy producentów

Na polecenie właściciela z 21.11.2026 usunięto dodatkowe malowanie tła
okna pod kartami producentów w Cennikach. Prześwity i zaokrąglone narożniki
pokazują teraz powierzchnię panelu zamiast wyróżniających się czarnych
prostokątów. Karty, dane, wybór, przewijanie i akcje pozostają bez zmian.
Lista otrzymuje jawnie ten sam kolor powierzchni co panel w obu motywach.
Zmiana wyłącznie w rysowaniu i stylu listy; bez zmian API, danych i logiki.

Weryfikacja: kontrole statyczne i istniejące testy prezentacji Cenników,
renderowanie delegata w obu motywach. Bez rzeczywistych zapisów na kanałach.
