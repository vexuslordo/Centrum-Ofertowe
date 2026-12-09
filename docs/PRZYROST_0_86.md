# 0.86 — osobne oferty Allegro / PrestaShop i wspólna wysyłka

Zakres zatwierdzony przez właściciela 01.12.2026: dwa niezależne zestawy ustawień wszystkich obsługiwanych pól oferty, jedna wysyłka rozdzielająca ustawienia między kanały. PrestaShop 1.6.1.24: zawsze produkt nieaktywny (`active=0`).

## Jak używać

1. W Integracjach PrestaShop ustaw adres HTTPS sklepu, klucz Webservice, sklep i jego domyślny język. Zachowany istniejący mechanizm szyfrowania klucza DPAPI.
2. W Nowych ofertach wczytaj paczkę. Wybierz Allegro, PrestaShop albo oba kanały. Ustawienia Allegro pozostają w dotychczasowej zakładce.
3. W zakładce PrestaShop otwórz Ustawienia PrestaShop. Odczytywane są kategorie, producenci, reguły podatków oraz waluta i język domyślny wybranego sklepu.
4. Zaznacz wiersze lub zastosuj ustawienia do wszystkich: kategoria, producent, podatek, ilość i sposób przygotowania ceny netto. Kopiowanie ceny paczki wymaga potwierdzenia jej waluty. Przeliczenie brutto → netto używa jawnej stawki VAT; nie przelicza walut i nie zastępuje wyboru reguły podatku sklepu.
5. Dwuklik w wiersz otwiera pełną edycję PrestaShop: osobne SKU/reference, tytuł, opis, krótki opis, EAN, cena netto, ilość, kategoria, producent, podatek i lista zdjęć. Początkowa kopia danych z paczki nie jest wiążącym połączeniem z późniejszą edycją Allegro. Zdjęcia można zmieniać przez adresy HTTPS lub referencje istniejącej galerii VexLab.
6. Zachowaj ustawienia, przygotuj Allegro dotychczasową metodą, kliknij wspólną wysyłkę i sprawdź podsumowanie przed potwierdzeniem. Zakres to zaznaczone wiersze lub wszystkie widoczne. Etapy wykonują się kolejno: Allegro, potem PrestaShop. Jeden pasek postępu.
7. Kolumna PrestaShop i przycisk Wyniki PrestaShop pokazują osobny stan, powód i ID produktu; raport można skopiować. Sprawdź wyniki obu kanałów wykonuje odczyt, bez ponawiania POST.

Ustawienia obu kanałów są robocze, w pamięci otwartej paczki. Nie są synchronizacją ofert ani nowym katalogiem Produktów. Zapis produktów lokalnych dotyczy dotychczasowego przepływu Allegro; sama wysyłka PrestaShop nie kopiuje produktów do lokalnej bazy.

## Allegro bez EAN z paczki

W Parametrach pojedynczych lub masowych dostępne jest **Nie wysyłaj EAN do Allegro (zachowaj w paczce)**. Ta opcja pomija kod w parametrach oraz w automatycznym wyszukiwaniu produktu po EAN, także podczas kontroli przed samą wysyłką. Kod pozostaje w paczce i osobnej kopii PrestaShop. Odznaczenie pola parametru w masowej edycji nadal oznacza „nie zmieniaj”, a nie usunięcie wartości.

Po zaznaczeniu opcji kliknij Zastosuj, następnie Przygotuj do wysyłki. Jeśli kategoria wymaga EAN, program wyświetli ten konkretny wymóg; nie obchodzimy wymagań Allegro. Przy ręcznym trybie wybierz istniejący produkt albo kategorię nowego produktu. Błąd cyfry kontrolnej dotyczy poprawności kodu, nie jego rejestracji w Europie. Zmiana opcji nie resetuje rejestru wcześniejszych wysyłek i nie odblokowuje niepewnego POST.

## Uprawnienia Webservice PrestaShop

| Zasób | Uprawnienia |
|---|---|
| `shops`, `languages`, `categories` | GET |
| `manufacturers`, `tax_rule_groups`, `configurations`, `currencies` | GET |
| `products` | GET, POST |
| `stock_availables` | GET, PUT |
| `images` | POST |

Nie potrzeba PUT produktów, DELETE ani aktywacji. Klucza nie wpisujemy w URL. Odczyt konfiguracji ograniczony do `PS_LANG_DEFAULT` i `PS_CURRENCY_DEFAULT`. Cena `products.price` jest netto w bazowej walucie sklepu. W pierwszej wersji wymagany jest domyślny język, zwykły produkt bez kombinacji i niewspółdzielony stan magazynowy. Magazyn zaawansowany lub współdzielony wymaga ręcznego ustawienia ilości w sklepie.

## Bezpieczeństwo i niepełny wynik

- Istniejące SKU w PrestaShop są pomijane, bez nadpisywania produktów, stanów lub aktywności.
- Powodzenie Allegro i błąd PrestaShop pozostają osobnymi wynikami. Nie powtarzamy utworzonego szkicu Allegro.
- Osobny mały dziennik `prestashop/wysylka.sqlite3` przechowuje tylko skróty prób, ID i fazy, bez opisów, zdjęć lub klucza. Zachować go przy przenoszeniu profilu. Brak migracji katalogu i kopii wielogigabajtowej bazy przy każdej pozycji.
- Przed POST rezerwujemy próbę transakcyjnie. Timeout po utworzeniu produktu nie jest zgodą na ponowny POST. Samo znalezienie pasującego SKU nie dowodzi własności produktu: nieznany wynik bez ID wymaga kontroli panelu sklepu; automat nie dopisuje mu zdjęć ani stanu.
- Potwierdzony ID pozwala kontynuować tylko niepróbowane etapy. Niepewnego zdjęcia nie przesyłamy drugi raz. Niepewną ilość sprawdzamy GET, bez kolejnego PUT. Jawnie odrzucony POST 401/403 można ponowić po naprawie uprawnień, w nowej potwierdzonej operacji.
- Potwierdzamy `active=0` po utworzeniu i po zdjęciach. Jeśli moduł sklepu sam aktywuje produkt, operacja jest wstrzymywana; program nie maskuje tego i nie zmienia aktywności istniejących produktów.
- Zatrzymaj serię czeka na bieżące żądanie, zachowuje wyniki i nie cofa utworzonych produktów. Błędy wspólnego dostępu/transportu wstrzymują dalsze żądania do sklepu.

## Weryfikacja

Testy na izolowanej bazie i syntetycznym Webservice: oddzielne DTO, wybór kanałów, częściowe powodzenie, restart dziennika, wyścig procesów, nieznany POST, timeout ilości/zdjęcia, aktywacja przez moduł, waluta/język, niewspierany magazyn, anulowanie, edycja i spóźniony callback. Transport sprawdzony pod kątem listy zasobów, uwierzytelnienia, przekierowań, braku ponowień i bezpiecznego XML. Bez wysyłki do rzeczywistego sklepu lub Allegro. Odbiór Windows i zgodność z modułami konkretnego sklepu pozostają do sprawdzenia na urządzeniu właściciela.
