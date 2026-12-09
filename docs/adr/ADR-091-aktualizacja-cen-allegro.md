# ADR-091 — zatwierdzana aktualizacja cen Allegro

Status: realizacja kolejnego kroku roadmapy na polecenie właściciela
2026-11-18 („Robimy dalej”), po porównaniu cen ADR-090. PrestaShop i Subiekt
pozostają odłożone. Implementacja możliwości zapisu nie jest zgodą na wykonanie
zmian na rzeczywistym koncie podczas prac deweloperskich.

Cennik użytkownika jest źródłem ceny docelowej, oferta konta Allegro właścicielem
aktualnej ceny. Produkt lokalny, import źródła i stawka VAT nie zmieniają się.
Do 500 zaznaczonych, różnych ofert ACTIVE, jednoznacznych po pełnym SKU,
z wynikiem Różnica i tą samą walutą. Oddzielny podgląd przed/po, jawny przycisk
Zapisz ceny w Allegro. Podgląd wygasa po 120 s od zakończenia przygotowania.
Ponowne pełne porównanie przed podglądem oraz odczyt szczegółów każdej oferty.
Wersja cennika, konto/środowisko, bieżąca cena, SKU i stan kontrolowane
ponownie przed zapisem. Skrót treści oferty wykrywa zmiany od podglądu.

PATCH /sale/product-offers/{id} zawiera wyłącznie sellingMode.price
(amount/currency), zgodnie z SaleProductOfferPatchRequestV1/SaleProductOfferRequestBase.
Nie ustawia publication, SKU, zdjęć, GPSR, stock ani additionalMarketplaces.
Transport dopuszcza wyłącznie taki osobny payload z dodatnią pełną kwotą.
Format BUY_NOW, bez aktywnej automatyzacji ceny głównej; nie odpinamy reguł.
Sprawdzamy też /sale/price-automation/offers/{id}/rules, ponieważ szczegóły
product-offers nie muszą zawierać automatyzacji. Bazowy rynek pochodzi
z publication.marketplaces.base.id. Odczyt reguł ograniczony do 5/s, bez
automatycznych ponowień; brak odczytu blokuje zapis.
Zależne kursowe reguły Allegro mogą przeliczyć ceny innych rynków — podgląd
informuje o tym. Nie deklarujemy atomowego compare-and-swap po stronie API:
odczyt przed zapisem ogranicza konflikt, lecz inne narzędzie może zadziałać
pomiędzy GET i PATCH.

Osobny techniczny dziennik SQLite w katalogu danych użytkownika (bez migracji
katalogu Produktów). Próba z kontem/środowiskiem, ID/SKU, kwotami, walutą,
źródłem/wersją, czasem, wynikiem i powodem zostaje trwale zarezerwowana przed
PATCH. Częściowy unikalny indeks blokuje równoległą oczekującą próbę.
Bez tokenów i sekretów w dzienniku. Po awarii/restrarcie Historia i wyniki cen
udostępnia wszystkie zapisane próby konta. Po niepewnym wyniku wyłącznie GET,
bez automatycznego ponowienia PATCH. Odrzucone i pewne niewysłane są terminalne;
niepotwierdzony odczyt po przyjęciu zapisu nigdy nie zwalnia blokady.
Gotowe dopiero po potwierdzeniu kwoty/waluty/SKU w GET, a dla otrzymanego ID
operacji również po sprawdzeniu jej zakończenia. Brak docelowej ceny nie jest
dowodem odrzucenia poprzedniego zapisu.

Seria działa w tle, można zatrzymać dalsze pozycje i nadal używać programu.
Wysłanego żądania nie cofamy. Wyniki per pozycja, dokładny powód błędu,
Historia w osobnym oknie, zerowanie starego raportu po wysyłce. Zmiana sesji
unieważnia podgląd i ukrywa dane poprzedniego konta. Sesja wymaga aktywnej
zgody na zapis ofert. Testy tylko na fixture i izolowanych dziennikach.
