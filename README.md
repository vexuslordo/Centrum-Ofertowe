# VexLab — centrum ofert i obsługi sprzedaży

Aplikacja desktopowa dla Windows: produkty i cenniki, przygotowanie ofert Allegro, zamówienia oraz wiadomości klientów. Stos: Python 3.13, PySide6 i SQLite.

## Pobierz program

**Aktualna paczka: [VexLab 0.103.20](https://github.com/vexuslordo/Centrum-Ofertowe/releases/tag/v0.103.20)** — czytelne wyniki wysyłki, ręczne kategorie, prostsza aktualizacja i własna galeria Allegro.

- [Pobierz VexLab-0.103.20.zip](https://raw.githubusercontent.com/vexuslordo/Centrum-Ofertowe/v0.103.20/pobieranie/VexLab-0.103.20.zip)
- [Suma SHA256](https://raw.githubusercontent.com/vexuslordo/Centrum-Ofertowe/v0.103.20/pobieranie/VexLab-0.103.20.zip.sha256)
- [Wszystkie wydania](https://github.com/vexuslordo/Centrum-Ofertowe/releases)

Wybierz powyższy nazwany plik ZIP. Automatyczne archiwa „Source code” nie zastępują paczki programu. Rozpakuj ZIP do osobnego folderu i uruchom **Uruchom VexLab.cmd**. To paczka źródeł z uruchamiaczem, nie instalator Windows. Nie usuwaj katalogu danych użytkownika podczas aktualizacji.

Dotychczasowe [pobieranie przez gałąź archiwalną](https://github.com/vexuslordo/Centrum-Ofertowe/tree/pobieranie/vexlab-0.15/pobieranie) pozostaje dostępne; stare pliki i linki zachowano.

## Organizacja pracy

| Miejsce | Zawartość |
|---|---|
| [Issues](https://github.com/vexuslordo/Centrum-Ofertowe/issues) | Zadania, błędy i kryteria zakończenia |
| [Etap porządkowania](https://github.com/vexuslordo/Centrum-Ofertowe/milestone/1) | Priorytety prac po audytach |
| [Pull requests](https://github.com/vexuslordo/Centrum-Ofertowe/pulls) | Zmiany do przeglądu przed scaleniem |
| [Releases](https://github.com/vexuslordo/Centrum-Ofertowe/releases) | Paczki programu i sumy kontrolne |
| `main` | Źródła aplikacji, testy, skrypty i dokumentacja po migracji |
| `pobieranie/vexlab-0.15` | Zachowana historia paczek ZIP i SHA256 |

## Rozwój i jakość

[Zasady współpracy](CONTRIBUTING.md) opisują gałęzie, priorytety, testy i przegląd zmian. [Plan migracji źródeł](docs/PLAN_MIGRACJI_ZRODEL.md) opisuje import źródeł i kontrole Windows/Linux.

Workflow aplikacji znajduje się w `.github/workflows/ci.yml`: Windows/Linux, audyt zależności oraz ręczne budowanie artefaktu bez publikacji. Uruchamia się dla pull requestów i na żądanie. Wyniki GitHub Actions należy ocenić osobno — samo istnienie pliku CI nie jest zaliczeniem testów Windows. Dotychczasowe wyniki wydania 0.103.4: 2049 testów w środowisku Linux, jeden test Windows DPAPI pominięty, dodatkowo 40 testów świeżej paczki. To nie jest wynik GitHub Actions ani potwierdzenie testów natywnego Windows.

## Dokumentacja

- [Instrukcja aplikacji i historia zmian](docs/INSTRUKCJA_APLIKACJI.md)
- [Mapa dokumentacji](docs/README.md)
- [Historyczna treść README](docs/ARCHIWALNY_PLAN_PROJEKTU.md)
- [Konstytucja architektury](ARCHITECTURE_CONSTITUTION.md)
- [Model domenowy](DOMAIN_MODEL.md)
- [Rejestr decyzji](ADR_INDEX.md)
- [System UI](UI_UX_DESIGN_SYSTEM.md)

Starsze dokumenty planistyczne opisują wcześniejsze etapy. Bieżące poprawki i ograniczenia programu podaje opis konkretnego wydania. Pominięcia ręcznie odłączonych zamówień w 0.103.4 obowiązują w bieżącym uruchomieniu programu, bez trwałego wyłączenia po restarcie.

## Aktualizacja ofert Allegro z nowej paczki

Od wersji 0.103.11: w konfiguratorze (Produkty Allegro) lub Więcej działań wybierz „Aktualizuj istniejące oferty z paczki…”. Dopasuj oferty, wybierz tytuł/opis/zdjęcia/cenę/ilość, pobierz podgląd i zatwierdź. Zachowane ID i status publikacji; nie tworzy duplikatów. [Instrukcja i ograniczenia](docs/AKTUALIZACJA_OFERT_Z_PACZKI.md).

## Od 0.103.14: różne kategorie w paczce

Włączony automat dobiera kategorię Allegro osobno dla każdego produktu przy przygotowaniu, także po wcześniejszym wspólnym przypisaniu. „Dobierz kategorie przez Allegro…” pozwala wcześniej przejrzeć i zatwierdzić propozycje. Mieszana paczka jest konfigurowana bez rozdzielania ZIP; parametry uzupełnia się przez wybór grupy kategorii. [Instrukcja](docs/KATEGORIE_PACZKI_ALLEGRO.md).

## Od 0.103.15: kontrola i obsługa wysyłki Allegro

Kontrola danych przed wysyłką, wyniki pozycji na żywo oraz akcje Popraw błędne / Ponów poprawione. Zmiany zawarte w paczce 0.103.15. [Opis](docs/USPRAWNIENIA_WYSYLKI_ROBOCZE.md).

Dodano [trwałe wznawianie konfiguracji Allegro i kontrolę zdjęć](docs/WZNOWIENIE_PACZKI.md). Wczytaj tę samą paczkę i wybierz Przywróć robocze; wcześniejsze próby wymagają odczytu wyników.

W wydaniu 0.103.15: [mała partia szkiców Allegro z podglądem i osobną kontynuacją](docs/MALA_PARTIA_ALLEGRO.md).

W wydaniu 0.103.15: [parametry mieszanej paczki i uzupełnianie wyłącznie pustych pól](docs/PARAMETRY_MIESZANEJ_PACZKI.md).

W wydaniu 0.103.15: [ograniczone równoległe odczyty przygotowania paczki Allegro](docs/ROWNOLEGLE_ODCZYTY.md), z zachowaniem kolejności produktów i sekwencyjnego tworzenia szkiców.

Wykryta istniejąca oferta automatycznie otrzymuje podgląd aktualizacji; zapis po zatwierdzeniu podglądu. [Zakres wydania 0.103.15](docs/POPRAWKA_0_103_15.md).

[Poprawka 0.103.16 — limit doboru kategorii Allegro](docs/POPRAWKA_0_103_16.md).

[Poprawka 0.103.17 — odnawianie sesji konfiguratora](docs/POPRAWKA_0_103_17.md).

[Poprawka 0.103.18 — autoryzacja list GPSR](docs/POPRAWKA_0_103_18.md).

## Domyślne nowych ofert

Ustawienia → Domyślne ofert zapisują ilość, opcjonalną walutę, VAT według krajów i przelicznik cen Allegro z rynkami, osobno dla każdego konta i środowiska. Nowe paczki przejmują wartości; otwarte paczki i ręczne zmiany pozostają zachowane. [Instrukcja](docs/DOMYSLNE_OFERT.md). Dostępne od paczki 0.103.19.

[Zakres wydania 0.103.20](docs/POPRAWKA_0_103_20.md).

## Czytelne wyniki i kontynuacja wysyłki

Status wskazuje, czy poprawić dane, odczekać, sprawdzić niepewny wynik czy otworzyć zapisany szkic. Klikalne grupy zaznaczają właściwe pozycje, a Sprawdź poprawione i wyślij pozostałe prowadzi przez walidację i osobne potwierdzenie bez ponawiania zapisanych/niepewnych szkiców. [Instrukcja](docs/INTUICYJNA_OBSLUGA_WYNIKOW.md). Dostępne w paczce 0.103.20.

## Kategorie wybierane ręcznie

Na nowsze polecenie usunięto masowy automatyczny dobór kategorii. Nowe produkty wymagają ręcznego wyboru; pozostaje dopasowanie istniejącego katalogu po EAN oraz grupy parametrów różnych kategorii. [Instrukcja i zmiana wcześniejszych zasad](docs/RECZNE_KATEGORIE.md). Dostępne w paczce 0.103.20.
