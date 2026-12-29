# Wydania i pobieranie

## Aktualny stan

Bieżąca paczka: [VexLab 0.103.7](https://github.com/vexuslordo/Centrum-Ofertowe/releases/tag/v0.103.7) — przywrócony wygląd zaawansowany i spójny motyw konfiguratora. Pobierz nazwany ZIP i SHA256 ze strony wydania. Wydanie zachowuje wcześniejsze paczki 0.103.5 i 0.103.4.

## Historia porządkowania repozytorium

VexLab 0.103.4 ma stronę GitHub Releases z linkami do nazwanego ZIP-a i pliku SHA256 w zachowanym commicie dystrybucyjnym. To ta sama paczka, która została wcześniej opublikowana na gałęzi pobierania. Nie przebudowano jej podczas porządkowania repozytorium.

Tag `v0.103.4` wskazuje commit dystrybucyjny `e76256e8056d8f038658cf45d1abd681edc2d5ec`. Historia gałęzi pobierania oraz istniejące linki pozostają zachowane.

## Kolejna paczka

1. Polecenie właściciela ustala, że przygotowujemy wydanie.
2. Zaktualizować numer aplikacji, blokadę i opis zmian.
3. Wykonać wymagane kontrole projektu; podać platformę i testy pominięte.
4. Zbudować ZIP bez środowiska, cache, baz, sekretów i danych klientów.
5. Sprawdzić CRC, wymagane pliki, SHA256 oraz instalację po świeżym rozpakowaniu.
6. Opublikować nazwane artefakty i opis wydania; nie zastępować istniejącego numeru inną zawartością.
7. Pobrać publiczne pliki i porównać je z zatwierdzonymi artefaktami.

Automatyczne archiwa „Source code” tworzone przez GitHub nie są paczką aplikacji, dopóki tag wskazuje historię dystrybucyjną. Nie kierujemy użytkownika do nich zamiast do nazwanego ZIP-a.

Po zatwierdzeniu źródeł w Git można zautomatyzować budowanie artefaktów w CI. Publikacja pozostaje osobną, jawną operacją; samo przejście testów nie publikuje nowej paczki.
