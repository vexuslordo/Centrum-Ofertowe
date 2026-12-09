# ADR-096 — zamówienia integracji na Dashboardzie i waluta obrotu

Status: polecenia właściciela 2026-11-18: ostatnie zamówienia Allegro i PrestaShop,
rzeczywiste kafelki zamówień i obrotu, wybór waluty oraz czytelne filtry.

Wdrażamy ograniczony, nietrwały model odczytu, a nie wspólną encję Zamówienie.
Rekord zachowuje źródło i numer z kanału. Nie deduplikujemy zamówień pomiędzy
systemami przez klienta, kwotę lub SKU i nie tworzymy rekordów biznesowych
na starcie. Dane i błędy odczytu są w RAM. Zmiana konta/sklepu usuwa odpowiadający
snapshot i unieważnia odpowiedzi starego kontekstu.

Allegro: Dashboard używa tego samego pełnego raportu co zakładka Zamówienia.
Po połączeniu odczyt automatyczny respektuje preferencję interwału/wyłączenia.
Okres Dzisiaj/7/30/90/Rok zleca odczyt odpowiednio 7/7/30/90/365 dni, bez
równoległych serii tego samego kontekstu. Zegar aktualizuje oba widoki.

PrestaShop 1.6.1.24: nowy GET orders z filtrem sklepu i daty, stronicowanie
200, limit 20 000, stała górna granica czasu, walidacja sklepu, dat, ID, kwot,
waluty i powtórzeń. GET currencies wymagany, order_states daje nazwy statusów
w wybranym języku; bez tego uprawnienia widzimy numer stanu. Klient z Presta
jest identyfikowany jako Klient #id_customer — nie pobieramy całej bazy klientów.
Brak PUT/POST/DELETE. Dotychczasowy transport TLS/Basic Auth bez przekierowań,
limity odpowiedzi i defusedxml są zachowane. Klucz nie trafia do Dashboardu
ani logów. Anulowanie kontrolowane pomiędzy stronami odczytu.

Daty PrestaShop, zwracane bez strefy, interpretujemy w lokalnej strefie programu;
sklep i program muszą mieć zgodną strefę. Dane różnych kanałów sortowane są
według chwili, a nie tekstowej postaci daty. Jeśli wybrany okres nie mieści się
w odczytanym zakresie lub brakuje dat, kafelki nie przedstawiają częściowego
wyniku jako pełnego. Ostatnie maksymalnie 20 pozycji pozostają podglądem danych
faktycznie odebranych; źródła i zakresy są jawne w opisach.

Obrót jest sumą brutto w walucie rozliczenia zamówienia, przed kosztami i zwrotami.
Allegro pomija anulowane statusy zakupu/realizacji. PrestaShop uwzględnia
zamówienia oznaczone przez sklep jako ważne (valid=1), bez hardkodowania ID
własnych statusów sklepu. Ta definicja jest opisana w podpowiedzi. Liczba
zamówień obejmuje wszystkie odczytane pozycje okresu, niezależnie od waluty.
Waluty są prezentowane osobno, bez niejawnych przeliczeń i bez kursów z kodu.
Marża pozostaje nieznana bez rzeczywistych kosztów; zero nie zastępuje braku
odczytu. Błędy to aktywne błędy obsługi/odczytu zamówień, nie historia odrzuconych
ofert ani anulowane zamówienia. Wykres szczegółowej sprzedaży nadal osobnym etapem.

Bez zmian reguł przyszłych statusów Subiekt/kurier z ADR-095 i bez operacji
wysyłania wiadomości. PrestaShop publikacja produktów nadal nie jest wdrożona.
