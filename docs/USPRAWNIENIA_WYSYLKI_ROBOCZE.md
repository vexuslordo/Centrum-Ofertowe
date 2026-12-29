# Usprawnienia wysyłki nowych szkiców Allegro — zmiany robocze

Właściciel zatwierdził wszystkie trzy obszary: kontrola przed wysyłką, postęp i wyniki na żywo, poprawianie i ponawianie błędnych pozycji. Bez nowej paczki do osobnego polecenia.

## Przed wysyłką

„Kontrola przed wysyłką” korzysta z przygotowanych planów i tej samej kwalifikacji co zapis. Pokazuje SKU/sygnaturę, EAN (także świadome pominięcie), kategorię i produkt katalogowy, liczbę zdjęć oraz konkretne błędy. Rozróżnia kontrolę szkicu od pełnego zestawu danych publikacji. Nie wykonuje nowych żądań ani nie publikuje ofert.

## W trakcie

Obserwator przypadku użycia przekazuje początek żądania i jego rzeczywisty wynik dla konkretnej pozycji. GUI aktualizuje pojedynczy wiersz oraz liczniki po każdej odpowiedzi, przed zakończeniem całej serii. Postęp jest liczony dla faktycznego zakresu, nie wszystkich pozycji ZIP. Ostateczne zmiany przelicznika są również odzwierciedlane. Zatrzymanie nie cofa wykonanych zapisów.

## Poprawianie i ponowienie

Konfigurator (Podsumowanie) i Więcej działań udostępniają „Popraw błędne” i „Ponów poprawione”. Pierwsza akcja wybiera wyłącznie edytowalne pozycje z błędami. Druga wybiera ponownie sprawdzone, gotowe pozycje, które miały problem w tej sesji; nowe niepowiązane pozycje nie są dołączane. Wysyłka nadal wymaga dotychczasowego potwierdzenia. Udane i niepewne wyniki są wykluczone; rejestr pozostaje ostateczną ochroną. Akcja ponowienia dotyczy wyłącznie kanału Allegro, nie wysyła przy okazji produktów do PrestaShop.

Brak migracji i zależności. Historia wskazań do ponowienia jest sesyjna, nie tworzy drugiego rejestru wysyłki. Testy wyłącznie syntetyczne; bez zapisów na koncie właściciela.

## Weryfikacja

- Ruff, formatowanie, mypy (268 modułów), 7 kontraktów importów i Bandit: bez błędów.
- 1377 testów poza GUI przeszło; jeden natywny test DPAPI pominięty na Linuxie.
- 46 testów GUI konfiguratora, responsywności, motywów, podglądu i obsługi wyników przeszło. Dodatkowy test pokazuje W trakcie → Wysłane przed końcem serii.
- Końcowe 45 testów podglądu, poprawiania, nowych szkiców i walidacji przeszło po ostatnich osłonach. Obejmuje ukryty zakres oraz awarię zadania podczas obsługi pozycji. Zakończony zapis pozostaje zablokowany przed ponowieniem.
- Diagnostyka techniczna poprawna. Natywnego Windows i prawdziwej wysyłki do konta Allegro nie sprawdzano.
