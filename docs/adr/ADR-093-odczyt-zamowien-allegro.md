# ADR-093 — pierwszy odczyt zamówień Allegro

Status: kolejny niezrealizowany etap roadmapy, polecenie właściciela
2026-11-18. PrestaShop/Subiekt odłożone. Najpierw tylko lista, filtry,
szczegóły i rzeczywiste liczniki jednego aktualnie połączonego konta Allegro.

Dane są własnością zamówienia kanału/konta. Nie tworzymy lokalnego agregatu
Zamówienia ani Klienta, nie migrujemy SQLite, nie wysyłamy operacji realizacji,
płatności, wiadomości lub zmiany zamówień. DTO portu odczytu są niezależne
od surowego JSON Allegro. Konto/środowisko, zakres zakupów, czas odczytu to
kontekst listy. Połączenie i zgoda pozostają w dotychczasowej integracji.

Osobna domyślnie wyłączona opcja Odczyt zamówień dodaje orders:read do Device
Flow. Po zmianie użytkownik zatwierdza zgodę ponownie; dotychczasowe logowanie
bez tej opcji ma niezmienione scope. Flaga w dotychczasowym zaszyfrowanym
magazynie, stare wpisy domyślnie false. Brak uprawnienia = konkretna wskazówka.

GET /order/checkout-forms, limit 100, offset i filtr lineItems.boughtAt.gte/lte
wyznaczany na początku odczytu (7/30/90 dni). Wszystkie strony do 20 000,
bez częściowego raportu po błędzie/anulowaniu. Kontrola count/totalCount,
zmian totalCount i powtórzeń ID; to nie jest transakcyjny snapshot API.
Szczegóły na żądanie przez GET /order/checkout-forms/{uuid}, zgodność ID.
Nie implementujemy stronicowania API poprzez renderowanie tysięcy widgetów:
tabela ma model Qt. Filtry lokalne stosowane do pełnego pobranego zakresu.

Filtry oddzielają rzeczywiste kody statusu zakupu i fulfillment.status.
Nie wprowadzamy domyślnych wspólnych mapowań statusów Allegro/PrestaShop.
Typ płatności, paidAmount i status zakupu są osobnymi polami; pobranie nie
jest oznaczane jako opłacone. Fulfillment RETURNED nie oznacza zwrotu pieniędzy.
Reguły Po terminie i Indywidualne nadal wymagają ustalenia, brak zgadywania.
Liczniki z aktualnie filtrowanych wierszy, bez sumowania różnych walut.

Dane klientów wyłącznie w pamięci, bez lokalnego cache, eksportu i logowania
odpowiedzi. Błędy parsera są ogólne, bez danych klienta. Detale jako plain text.
Zmiana sesji czyści listę i szczegóły oraz blokuje spóźniony callback.
Odczyt w tle, postęp i anulowanie. Brak automatycznego odczytu konta w testach.
Nowa trasa Sprzedaż → Zamówienia; kafel Dashboard kieruje do niej. Pozostałe
pozycje menu zachowują względną kolejność. Warstwy składane w bootstrap.

Następne odłożone kroki: mapowania statusów i własne widoki jako dane użytkownika,
PrestaShop po odzyskaniu dostępu oraz osobno uzgodnione operacje realizacji.
