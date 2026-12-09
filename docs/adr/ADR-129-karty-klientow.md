# ADR-129 — osobne karty klientów Wiadomości

Status: zatwierdzone zakresem polecenia właściciela, 05.12.2026.

## Scenariusz i decyzja

Zbyt ciasne panele nie pozwalały czytać rozmowy i zamówienia. Kliknięcie
klienta w lewej liście otwiera osobną kartę. Skrzynka zachowuje KPI i filtry,
lecz usuwa dawną prezentację klienta i rozmowy ze środka. Każda karta
udostępnia historię, szkic odpowiedzi, notatkę oraz pełny odczyt zamówienia.
Właściciel wybrał „Na razie nowy układ i szkice”: bez rzeczywistej wysyłki.

## Granice i mapowanie

WatekAllegro → dotychczasowe odczyty wiadomości, ZamowienieAllegro → istniejące
kandydaci/szczegoly portu PowiazZamowienieRozmowy. Dane klientów i zamówień
pozostają modelem odczytu Allegro, nie nowym agregatem. GUI nie wykonuje HTTP
ani SQL. Karta automatycznie odczytuje zamówienia loginu; wybrany szczegół
nadal sprawdza tożsamość kupującego. Sam odczyt nie utrwala powiązania.
Ręczne Powiąż/Odłącz nadal używa istniejącego przypadku użycia i sidecara.
Niewczytane lub niedostępne dane nie są zgadywane. Kolejne strony po 20.

Każda karta ma oddzielny kontroler i szkic w RAM. Ponowne otwarcie tej samej
rozmowy skupia istniejącą kartę, zamknięcie zachowuje szkic do końca sesji.
Zmiana konta/sesji zamyka karty i czyści RAM; spóźnione odpowiedzi są odrzucane.
Automatyczny odczyt wyłącznie aktywnej karty, według istniejącego interwału.
Schematy katalogu13/GPSR1/powiązań1 bez zmian. Bez zapisu wiadomości do kanału,
nowych uprawnień, seedów, przechowywania PII na dysku lub migracji.

## Akceptacja

Osobne karty i szkice, ponowne otwarcie bez duplikacji, pełne pola i wszystkie
pozycje, odczyt bez zapisu relacji, stronicowanie i ponowienie błędu,
odrzucenie odpowiedzi zamkniętej karty oraz czyszczenie po zmianie sesji.
Oba motywy, 1536×1024 i 1366×768; dalsze kontrole w instrukcji przyrostu.
