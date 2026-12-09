# ADR-111 — kraj, kontakt i logo Producenta

Status: zatwierdzony zakres właściciela 01.12.2026, odpowiedź „działamy” na propozycję kraju, kontaktu i własnego logo. GPSR pozostaje osobnym etapem. Nie utożsamiamy Producenta z PodmiotemGPSR.

Scenariusz: dodawanie/edycja opcjonalnego kraju ISO 3166-1 alpha-2, e-maila, telefonu oraz logo importowanego z pliku. Zapis aktualizuje rzeczywistą datę modyfikacji UTC; brak danych dawnych rekordów nie udaje bieżącej aktualizacji. Pusty profil dopuszczalny. Logo jest częścią danych producenta, nie nowym agregatem. Bez pobierania danych/obrazów z Internetu, domysłów z nazw, seedów lub wysyłki do kanałów.

Właściciel pól: Producent; zapis danych i jego wersji jest jedną transakcją SQLite. Schemat 13 dodaje tabelę profilu z FK do producenta, bez przepisywania dotychczasowych tabel. Profil przechowuje tylko pomniejszony PNG do 256 px i 128 KiB; nie oryginał. Port importu obrazu realizuje adapter Qt, domena nie importuje Qt. Logo nie pojawia się w repr/logach. Stare wywołania edycji bez nowych pól zachowują nowe wartości; jawne puste wartości formularza je usuwają. Kontrola wersji chroni cały zapis.

Migracja 12→13: spójna sprawdzona kopia przed zmianą istniejącej bazy, zachowanie wcześniejszych sum migracji, BEGIN IMMEDIATE i ponowna kontrola wersji, integralność FK, atomowa zmiana schematu i wpisu rejestru. Wcześniejsze wersje przechodzą cały dotychczasowy łańcuch z jedną kopią źródła. Nowa instalacja pozostaje pusta i nie tworzy zbędnej kopii. Błąd kopii blokuje migrację; błąd DDL wycofuje transakcję. Przywracanie wyłącznie z kopii przy zamkniętym programie; brak obietnicy migracji w dół. Starszy program nie obsługuje schematu 13. Dotychczasowy limit trzech poprawnych automatycznych kopii pozostaje.

Dowody: testy walidacji danych/obrazu, trwałości i konfliktu wersji, kompletnego wycofania zapisu, migracji wspieranych schematów z zachowaniem ID/powiązań, niezmienności sum 1–12, awarii kopii/DDL, formularza i wyświetlania danych oraz logo. Bez testów na bazie użytkownika i bez żądań do kanałów.
