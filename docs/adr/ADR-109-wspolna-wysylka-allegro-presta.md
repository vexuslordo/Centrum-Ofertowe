# ADR-109 — niezależne ustawienia kanałów i wspólna wysyłka

Status: zatwierdzony zakres użytkownika 01.12.2026; techniczna realizacja w 0.86.

Właściciel zamówił wysyłkę jednej paczki do Allegro i PrestaShop jako nieaktywne produkty, z całkowicie osobnymi ustawieniami ofert. To jawne rozszerzenie dotychczasowego odczytu PrestaShop i odłożenia zapisu w ADR-083. Nie zatwierdza automatycznej publikacji ani aktualizacji istniejących produktów.

Produkt pozostaje lokalnym agregatem, bez zmiany modelu domenowego i schematu katalogu. `OfertaPresta` jest przejściowym DTO zewnętrznego kanału. Właścicielem pól przesyłanych do sklepu jest kopia robocza PrestaShop, niezależna od kopii Allegro. Punkt składania łączy port API, dostawcę przygotowanych zdjęć i osobny techniczny dziennik SQLite. GUI nie wykonuje HTTP ani SQL.

Jedna zgoda operatora uruchamia dwie sekwencyjne serie. Brak transakcji rozproszonej: wynik obu kanałów jest niezależny, bez rollbacku lub usuwania ofert. Zachowane blokady i rejestr Allegro; sklep ma rezerwację próby przed zapisem i CAS przy każdej zmianie fazy. Klucz to skrót adresu sklepu, ID sklepu i SKU bez rozróżnienia wielkości liter. Zmiana treści nie resetuje niepewnej próby. Bez automatycznych ponowień zapisu.

Cena PrestaShop jest netto, nie można interpretować ceny Allegro bez jawnego wyboru netto/brutto i potwierdzenia waluty. Waluta i domyślny język są odczytywane ze sklepu; obsługa innych języków, kombinacji, współdzielonych/zaawansowanych magazynów i aktualizacji istniejących produktów wymaga następnego zakresu. Dane biznesowe i pliki zdjęć nie są dublowane w rejestrze.

Źródła kontraktu PrestaShop 1.6.1.24:

- [Product.php](https://github.com/PrestaShop/PrestaShop/blob/1.6.1.24/classes/Product.php): pola Webservice, aktywność, ceny netto, języki, brak zapisu quantity w zasobie produktu.
- [StockAvailable.php](https://github.com/PrestaShop/PrestaShop/blob/1.6.1.24/classes/stock/StockAvailable.php): osobny zasób ilości, kontekst magazynu/sklepu.
- [WebserviceSpecificManagementImages.php](https://github.com/PrestaShop/PrestaShop/blob/1.6.1.24/classes/webservice/WebserviceSpecificManagementImages.php): multipart i odpowiedź image ID.

Dowody i instrukcja: [PRZYROST_0_86](../PRZYROST_0_86.md). Testy nie stanowią potwierdzenia rzeczywistego sklepu lub natywnego Windows.

Doprecyzowanie właściciela tego samego dnia: EAN obecny w paczce ma dać się jawnie pominąć wyłącznie w Allegro. Opcja per oferta i zaznaczony zakres w Parametrach; zachowane źródło/PrestaShop, wymogi kategorii oraz rejestr prób. Tryb bez EAN nie wykonuje dopasowania GTIN. Domyślne false nie zmienia odcisku starych prób.
