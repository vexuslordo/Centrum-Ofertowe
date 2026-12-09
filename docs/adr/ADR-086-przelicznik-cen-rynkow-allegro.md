# ADR-086 — kursowy przelicznik cen rynków Allegro

Status: polecenie właściciela 2026-11-17. Zakres: okno Przygotuj oferty
Allegro, wybrane pozycje albo wszystkie widoczne; reguła kursowa dla Czech,
Słowacji, Węgier, baza PLN/allegro.pl. Bez zmian Produktu, cenników, VAT,
modelu domenowego, migracji i automatycznej publikacji sprzedaży.

Właścicielem reguły jest konto Allegro; właścicielem wyboru w planie jest
użytkownik. DTO w przypadkach użycia, mapowanie w kanale, istniejący
transport HTTPS i atomowy rejestr w adapterach. GUI zleca odczyty/zapisy
w tle. Nowe opcjonalne pole repr=False, odcisk rozszerzony tylko dla wybranego
przelicznika, aby zachować odciski wcześniejszych planów bez tej opcji.

Kontrakt sprawdzono 2026-11-17: https://developer.allegro.pl/swagger.yaml.
GET /sale/price-automation/rules: tylko default=true, type=EXCHANGE_RATE,
bez dodatkowej configuration. Rzeczywiste ID pobierane z konta, bez seedów.
Reguły najniższej ceny i Top oferta nie są kursem walut.
POST /sale/offer-price-automation-commands z własnym UUID, modification.set
(marketplace.id, rule.id), offerCriteria.CONTAINS_OFFERS. Bez configuration
(niedozwolona dla EXCHANGE_RATE), price ani polecenia publikacji. Potwierdzenie
przez GET /sale/price-automation/offers/{offerId}/rules, pełny zakres rynków.
Błędy przetwarzania z GET /sale/offer-price-automation-commands/{id}/tasks.

Polecenie dopiero po potwierdzeniu treści INACTIVE, konta, ID i rynku bazowego.
Najpierw trwała rezerwacja w istniejącym rejestrze tworzenia, osobny klucz
PRZELICZNIK-CEN-V1 + środowisko/konto/ID. Rekord zawiera tylko odciski/ID/UUID.
Istniejąca próba oznacza wyłącznie odczyt, także po timeout, odmowie albo
restarcie. Nie resetuje rezerwacji tworzenia oferty. Brak potwierdzenia reguły
nie oznacza braku oferty: ID i wynik utworzenia zostają, ustawienia wymagają
sprawdzenia. Błąd jednej reguły nie zatrzymuje wysyłki pozostałych ofert.

Zapis jest częścią potwierdzanej wysyłki, wykonywaną na końcu serii. Jeśli
utworzenie jest nadal asynchroniczne, jawne Dokończ przypinanie z tego samego
menu po sprawdzeniu wyniku. Sam przycisk Sprawdź wyniki wysyłki zawsze tylko
GET. Jawna rezygnacja z wyboru usuwa opcję w planie nowych szkiców; nie odpina
istniejących reguł. Bez hurtowej modyfikacji istniejących aktywnych ofert.

Testy: mapowanie i zakres reguł, konto/waluta/rynek, payload, brak potwierdzenia,
202, anulowanie, niezgodne dane, timeout i restart bez ponowienia POST; GUI
obu motywów, klawiatura, brak reguł, błąd, zamknięcie przed odpowiedzią,
ustawienie bez zapisu oraz zlecenie po utworzeniu. Brak dostępu do prawdziwego
konta i Windows: testy izolowane; wynik rzeczywistego konta wymaga odczytu API.
