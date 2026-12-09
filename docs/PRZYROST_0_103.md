# VexLab 0.103 — produkty w centrum szczegółów zamówienia

07.12.2026. Reorganizacja układu i prezentacji na polecenie właściciela;
bez zmian logiki biznesowej, odczytów, trwałości lub schematów baz.

## Układ

KPI mają 80px. Obok numeru/kanału i dotychczasowych akcji są strzałki do
poprzedniego/następnego zamówienia klienta. Trzy kolumny mają proporcje 20/55/25.
Kupujący to zwarty profil z kontaktem, krajem i rozwijanymi Danymi adresowymi.
Dostawa i Płatność są podsumowaniami z ikonami, bez układu formularza.

Produkty zajmują większość środkowej kolumny i mają większy slot miniatury,
pełne zawijane nazwy, SKU, cenę jednostkową, ilość i odczytową sumę pozycji.
Wysokość wiersza dopasowuje się do tekstu, więc długie nazwy nie są obcinane.
Suma pozycji nie jest kwotą całego zamówienia: może nie obejmować kosztu dostawy,
rabatów i innych składników rozliczenia. Nie zmieniono cen lub kwoty zamówienia.

Poniżej jest wyraźna oś Historia i status zamówienia. Pokazuje znaną datę zakupu
lub aktualizacji oraz aktualny stan płatności i realizacji. Nieznane daty
historycznych zmian nie są zastępowane fikcyjnymi. W rozwijanych Pełnych danych
zamówienia pozostają wszystkie dotychczasowe informacje i pełny identyfikator.

Po prawej mini czat prezentuje do trzech ostatnich wiadomości wczytanej strony.
Pełną historię i szkic otwierasz dotychczasowym przyciskiem. VexAI i Dokumenty
mają pusty stan, dopóki brak ich danych/funkcji. Nie dodano demonstracyjnych analiz,
plików, zdjęć/EAN, liczby wcześniejszych zamówień lub dat rozpoczęcia relacji.

## Akcje

Odświeżenie, pełny tekstowy podgląd i odłączenie są w menu Więcej akcji.
Wiadomość i szkic działa w stałej stopce. Pozostałe wskazane na referencji
akcje, których ten widok dotychczas nie obsługiwał, są jawnie wyłączone
z podpowiedzią. Nie uruchomiono anulowania, wysyłania, fakturowania ani AI.
To układ interfejsu; zakres procesów pozostał dotychczasowy.

## Sprawdzenia

Pełne końcowe kontrole: 2013 testów zaliczonych, 1 pominięty (DPAPI tylko Windows).
Ruff, formatowanie, mypy (252 moduły), 7 kontraktów importów i Bandit poprawne.
Audyt runtime/dev bez znanych podatności. Świeża paczka: 29 testów nowego
układu, kart, szkiców i podglądu oraz kontrola skrótów akcji poprawne.
Start całej aplikacji na pustym katalogu danych i metadane 0.103.0.dev0 poprawne.
Kod ZIP porównany bajtowo z testowaną świeżą instalacją.
Kontrole obu motywów, 1366×768 i 1536×1024, rzeczywiste zrzuty Qt.
Linux/offscreen; odbiór Windows i prawdziwe konto Allegro nie były sprawdzane.
