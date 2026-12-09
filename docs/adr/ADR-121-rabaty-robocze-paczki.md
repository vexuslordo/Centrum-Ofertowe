# ADR-121 — rabaty procentowe cen roboczych

Data: 03.12.2026. Przyjęte na polecenie właściciela: rabat całej paczki i osobnego
produktu; właściciel wybrał rabat procentowy.

## Decyzja i zakres

Rabat jest ustawieniem przygotowywanej oferty, poza katalogiem Produktów.
Przypadek użycia przyjmuje niezmienne ceny robocze i zwraca cały podgląd albo błąd.
Bez SQL, HTTP, migracji i utrwalania nowego pola domenowego.

Zakresy to cała paczka (także ukryte wiersze), jawnie zaznaczone produkty lub
bieżący produkt. Podgląd wskazuje zakres, cenę bazową, procent, wynik i pominięcia.
Istniejące/niepewne szkice Allegro pozostają zablokowane; w PrestaShop pomijamy
wiersze bez przygotowanych danych lub z istniejącym wynikiem wysyłki. Zmiana
nie usuwa wyników ani ID i nie zleca wysyłki.

Cena bazowa i rabat są niezmienną historią roboczą per indeks, SKU, waluta,
precyzja i kanał w bieżącym formularzu. Ponowne 10% nie kumuluje rabatu, a 0%
przywraca bazę. Ręczna zmiana ceny lub waluty unieważnia tę bazę; następny rabat
liczymy od aktualnej ceny. Zmiana dla paczki zastępuje indywidualne rabaty w
wybranym zakresie. Nie dodajemy reguły automatycznej dla przyszłych produktów.

Allegro używa ceny brutto i dwóch miejsc po przecinku; PrestaShop własnej ceny
netto i sześciu miejsc. Każdy kanał ma osobny wybór, bazę i rezultat, bez wspólnej
zmiany zdjęć, tytułów, SKU, podatku czy kategorii. Sklep zachowuje active=0.

Walidacja procentu 0–99,99 i dodatniej ceny po zaokrągleniu jest w przypadku
użycia; arytmetyka Decimal/ROUND_HALF_UP. Błąd ceny jednego edytowalnego produktu
odrzuca cały podgląd. GUI przed zastosowaniem sprawdza aktualność danych i sesji.
Zatwierdzenie zmienia wyłącznie robocze ceny, unieważnia plan Allegro wymagający
ponownego przygotowania i pokazuje potwierdzenie. Źródłowy ZIP pozostaje bez zmian.

## Dowody

Testy wartości granicznych i zaokrąglenia, powtórnego rabatu/0%, zmiany bazy,
atomowości, osobnych cen kanałów, zachowania blokad i ID oraz anulowania/sesji.
GUI sprawdza także podgląd ceny w szczegółach produktu i zastosowanie bez API.
