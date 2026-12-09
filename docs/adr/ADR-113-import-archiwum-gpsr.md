# ADR-113 — przywracanie archiwum dokumentów GPSR

Status: kontynuacja modułu Producenci na polecenie właściciela 02.12.2026.

Scenariusz: operator wybiera istniejącego producenta, odczytuje ZIP wyeksportowany przez VexLab 0.89+, ogląda plan i zatwierdza przypisanie plików do tego producenta. Anulowanie nie zmienia biblioteki. Nie tworzymy producentów z archiwum ani nowych ról domenowych.

Port odczytu weryfikuje manifest v1, UUID jednego producenta źródłowego, unikalne nazwy wpisów, formaty, sumy SHA-256, rozmiary, daty UTC i stany aktywności. Nie rozpakowuje ZIP do systemu plików. Limity: 100 dokumentów, 100 MiB treści, 10 MiB na dokument, manifest 256 KiB, ZIP 110 MiB. Brak nadmiarowych wpisów, ścieżek, szyfrowania i dowiązań. Walidacja formatu treści współdzielona ze zwykłym dodawaniem.

Plan przechowuje zweryfikowane oryginały w RAM do potwierdzenia, bez ponownego odczytu zmiennego ZIP. Zapis całej paczki w jednej transakcji biblioteki GPSR: limity i duplikaty sprawdzane ponownie pod blokadą. Błąd dowolnego dokumentu wycofuje całość. Identyczny SHA-256 w obrębie docelowego producenta jest pomijany bez zmiany jego nazwy, daty i aktywności. Nowe dokumenty otrzymują nowe lokalne ID; zachowują źródłowe nazwy, rodzaj, czas i aktywność. UUID źródła służy wyłącznie do prezentacji. Operator świadomie wskazuje odbiorcę, także gdy katalog odtworzono z innymi ID.

Katalog produktów pozostaje w schemacie13, biblioteka w schemacie1. Brak zmian pól producenta, automatycznej certyfikacji i wysyłki do kanałów. Kopia samego katalogu nadal nie zawiera dokumentów. Testy obejmują pełny eksport/import, duplikaty, uszkodzenia, limity, rollback oraz potwierdzenie i anulowanie GUI.
