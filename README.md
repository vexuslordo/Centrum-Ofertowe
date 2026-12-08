# VexLab — centrum ofert i obsługi sprzedaży

Aplikacja desktopowa dla Windows: produkty i cenniki, przygotowanie ofert Allegro, zamówienia oraz wiadomości klientów. Stos: Python 3.13, PySide6 i SQLite.

## Pobierz program

**Aktualna paczka: [VexLab 0.103.4](https://github.com/vexuslordo/Centrum-Ofertowe/releases/tag/v0.103.4)** — naprawy po audycie poprawności.

- [Pobierz VexLab-0.103.4.zip](https://raw.githubusercontent.com/vexuslordo/Centrum-Ofertowe/e76256e8056d8f038658cf45d1abd681edc2d5ec/pobieranie/VexLab-0.103.4.zip)
- [Suma SHA256](https://raw.githubusercontent.com/vexuslordo/Centrum-Ofertowe/e76256e8056d8f038658cf45d1abd681edc2d5ec/pobieranie/VexLab-0.103.4.zip.sha256)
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
| `main` | Dokumentacja projektu; źródła aplikacji nie zostały jeszcze włączone do tej gałęzi |
| `pobieranie/vexlab-0.15` | Zachowana historia paczek ZIP i SHA256 |

## Rozwój i jakość

[Zasady współpracy](CONTRIBUTING.md) opisują gałęzie, priorytety, testy i przegląd zmian. [Plan migracji źródeł](docs/PLAN_MIGRACJI_ZRODEL.md) określa następny krok: kod w Git i kontrole Windows/Linux.

**CI aplikacji nie jest jeszcze aktywne na tej gałęzi.** Gotowy projekt workflow znajduje się w `.github/workflow-plans/ci.yml.example`; aktywacja wymaga zatwierdzenia źródeł w repozytorium. Dotychczasowe wyniki wydania 0.103.4: 2049 testów w środowisku Linux, jeden test Windows DPAPI pominięty, dodatkowo 40 testów świeżej paczki. To nie jest wynik GitHub Actions ani potwierdzenie testów natywnego Windows.

## Dokumentacja

- [Mapa dokumentacji](docs/README.md)
- [Historyczna treść README](docs/ARCHIWALNY_PLAN_PROJEKTU.md)
- [Konstytucja architektury](ARCHITECTURE_CONSTITUTION.md)
- [Model domenowy](DOMAIN_MODEL.md)
- [Rejestr decyzji](ADR_INDEX.md)
- [System UI](UI_UX_DESIGN_SYSTEM.md)

Starsze dokumenty planistyczne opisują wcześniejsze etapy. Bieżące poprawki i ograniczenia programu podaje opis konkretnego wydania. Pominięcia ręcznie odłączonych zamówień w 0.103.4 obowiązują w bieżącym uruchomieniu programu, bez trwałego wyłączenia po restarcie.
