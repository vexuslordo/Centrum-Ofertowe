# ADR-131 — produkty jako główny element szczegółów zamówienia

Status: zatwierdzone zakresem polecenia właściciela, 07.12.2026.

## Decyzja i model

Reorganizacja wyłącznie warstwy prezentacji. Zachowane WatekAllegro,
WiadomoscAllegro, ZamowienieAllegro i PozycjaZamowienia, istniejące przypadki
użycia, odczyty i zapis lokalnych powiązań. Brak nowych API, tabel, migracji,
uprawnień, operacji na kanale lub trwałego zapisu kontaktów. Schematy 13/1/1.
Szkice i odczyty pozostają w dotychczasowym zakresie z ADR-130.

## Prezentacja

Trzy kolumny 20/55/25, KPI maksymalnie 80px. Profil kupującego i podsumowania
Dostawa/Płatność zastępują tabelę etykieta–wartość. Wszystkie wartości pozostają;
pełny pierwotny adres dostępny w rozwijanych Danych adresowych. Puste opcjonalne
wiersze nie zajmują miejsca. Produkty mają główną część szerokości i większość
wysokości środkowej kolumny. Wielkość wiersza wynika z długości nazwy i szerokości.
Suma pozycji jest wyłącznie projekcją ceny jednostkowej razy ilość (Decimal,
lokalny kontekst), bez zmian źródłowych cen i kwoty zamówienia. Niepoprawny
format nie jest zgadywany, a oryginalna cena pozostaje widoczna.

Historia/status pokazuje dostępny czas zakupu lub aktualizacji oraz bieżące
stany płatności i realizacji. Nie udaje kompletnej historii zdarzeń ani dat,
których DTO nie zawiera. Dotychczasowe pełne szczegóły są pod rozwijanym panelem.
Nie wymyślać statystyk wcześniejszych zakupów, roli sprzedającego dla kupującego,
EAN/zdjęć, analizy AI ani dokumentów. Większy slot miniatury pokazuje neutralny
symbol, gdy źródło nie dostarcza zdjęcia.

Mini czat prezentuje trzy ostatnie wiadomości z już wczytanej strony, z prawdziwym
autorem i rolą. Używa istniejącego bezpiecznego renderera bez zasobów HTML.
Pełna rozmowa i szkice pozostają w dotychczasowym oknie. Nie ma dodatkowych
żądań API przy renderowaniu, układaniu lub oglądaniu mini czatu.

Strzałki nagłówka wybierają sąsiednią pozycję istniejącej listy zamówień.
Odświeżenie, pełny tekstowy podgląd i odłączenie pozostają w Więcej akcji.
Stopka odzwierciedla referencję; niezaimplementowane operacje są wyłączone
z opisem dostępności, bez podpinania fikcyjnych zapisów. VexAI i Dokumenty
mają jawny pusty stan zamiast demonstracyjnych wyników lub plików.

## Kontrole

Precyzja i niezgadywanie sum, długie nazwy bez obcięcia, rozmiary kolumn/KPI,
strzałki listy, mini czat ograniczony do trzech wiadomości, brak zasobów HTML,
czyszczenie starych danych podglądu, dotychczasowe szkice i odczyty.
