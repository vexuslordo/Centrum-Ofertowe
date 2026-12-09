# VexLab 0.99.2 — sprawdzanie tylko wymagających pozycji

04.12.2026. Poprawka zakresu odczytu wyników i widoku Szczegóły wysyłki.

**Sprawdź wyniki (N)** sprawdza tylko pozycje wymagające kontroli w bieżącym
wyborze/filtrze. Potwierdzone wyniki oraz odrzucone oferty do poprawy są
pomijane. Liczba sprawdzanych ofert odpowiada licznikowi przycisku.
Nie musisz odznaczać potwierdzonych ofert z zaznaczonej całej paczki.
Odczyt Allegro nie uruchamia przy okazji PrestaShop ani tworzenia szkiców.

Raport **Szczegóły wysyłki** otwiera się w widoku **Do sprawdzenia**, gdy są takie pozycje:
niepewny wynik, przetwarzanie oraz niepotwierdzone ustawienia. Odrzucenia
znajdziesz w **Wymagające uwagi**, a pełny raport w **Wszystkie oferty**.
Gdy nie ma wyników do kontroli, raport nadal pokazuje błędy w widoku
Wymagające uwagi. **Zaznacz widoczne** działa tylko w aktualnym filtrze. **Sprawdź zaznaczone**
zachowuje wskazany zakres; **Sprawdź blokadę i ponów** pozostaje osobną akcją
z dotychczasowym potwierdzeniem i kontrolą duplikatów.

Źródłowe statusy i ID nie są przepisywane na sukces. Jeśli wszystkie pozycje
mają niepewny wynik, wszystkie pozostają w widoku Do sprawdzenia. Dalsza
kontrola ma wyjaśnić wynik — nie wysyła ich ponownie.

Schematy katalogu13/GPSR1/powiązań1 i dane użytkownika bez zmian.
Zachowaj dotychczasowy katalog danych przy aktualizacji programu.

## Prawy przycisk myszy

Zaznacz produkt albo dowolną liczbę pozycji kwadracikami i kliknij prawym
przyciskiem na zaznaczonym wierszu. Menu pokazuje licznik i opcje:

- **Sprawdź zaznaczone wyniki (N)** — odczyt dokładnie tych pozycji Allegro;
- **Sprawdź blokadę i ponów…** — kontrola i dotychczasowe potwierdzenie;
- **Szczegóły zaznaczonych wyników…** — raport tylko wskazanego zestawu.

Kliknięcie prawym na innej, niezaznaczonej pozycji wybiera tylko ją.
Na pustym miejscu nie uruchamia się sprawdzanie całej paczki.
Menu działa także z klawiatury. Nie ma limitu pięciu produktów — to przykład.
Zakres raportu pozostaje ograniczony do zaznaczonych także po zmianie filtra.

Główny przycisk pomija potwierdzone pozycje. Menu pozwala świadomie sprawdzić
konkretnie zaznaczony zestaw, także pojedynczy potwierdzony wynik.

## Sprawdzenia wydania

Pełne scripts/check.py --osobne-procesy-gui: 1943 testy zaliczone,
1 test Windows DPAPI pominięty w Linux. Ruff, formatowanie, mypy (244 moduły),
kontrakty importów, Bandit i diagnostyka poprawne. Audyt zależności produktu
oraz dev: bez znanych podatności.

Końcowa świeża paczka: 56 testów zakresu odczytu, raportu, menu i eksportu
oraz uruchomienie całej aplikacji na pustym katalogu danych poprawne.
Metadane wersji: 0.99.2.dev0. Natywny podgląd menu z pięcioma zaznaczeniami
potwierdzony na syntetycznych danych. Testy PPM obejmują 1, 5 i 8 pozycji,
wybór poza grupą, puste miejsce, klawiaturę i zmianę zaznaczenia po otwarciu menu.
Bez testów na prywatnym koncie Allegro i bez odbioru na Windows.
Decyzja: [ADR-127](adr/ADR-127-zakres-sprawdzania-wynikow.md).
