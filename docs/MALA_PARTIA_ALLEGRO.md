# Mała partia szkiców Allegro — zmiana robocza

Polecenie właściciela „dalej” kontynuuje usprawnienia przesyłania ofert.

## Użycie

1. Sprawdź paczkę. Wybierz zakres (zaznaczenie lub widoczne pozycje).
2. W Podsumowaniu konfiguratora albo Więcej działań wybierz „Wyślij małą partię…”.
3. Wskaż liczbę od1 do10 gotowych pozycji (domyślnie3 lub mniej). Podgląd pokazuje dokładne SKU, produkty i kategorie pierwszych gotowych pozycji w aktualnym zakresie.
4. „Przejdź do potwierdzenia” otwiera dotychczasowe końcowe potwierdzenie. Dopiero zgoda tworzy rzeczywiste szkice INACTIVE i może utworzyć definicje katalogowe zgodnie z tym potwierdzeniem. To nie jest symulacja ani automatyczna publikacja.
5. Sprawdź wyniki małej partii. „Wyślij pozostałe…” wymaga potwierdzonych wyników pilota; błąd lub niepewny wynik wymaga najpierw poprawy/odczytu.
6. Pozostałe oznaczają tylko gotowe, niewysłane pozycje z pierwotnego zakresu. Akcja ma osobne potwierdzenie; udane i niepewne pozycje nie są wysyłane ponownie.

## Spójność

Obie akcje korzystają ze wspólnej kwalifikacji, walidacji, rejestru i istniejącego procesu wysyłki. Anulowanie potwierdzenia przywraca wcześniejsze zaznaczenie i filtr. Ukrycie wymaganych pozycji blokuje działanie zamiast uruchomić wysyłkę innego zakresu. Zmiana planu lub konta w trakcie podglądu nie pozwala wysłać starego wyboru.

Dotyczy wyłącznie Allegro. Stan ostatniej małej partii i jej zakres są sesyjne. Po restarcie można przywrócić konfigurację paczki i kontynuować zwykłą wysyłką gotowych pozycji, po ponownej walidacji oraz odczycie wyników. Rejestr chroni wcześniejsze próby niezależnie od trybu wysyłki.

Brak migracji i zależności. Bez nowej paczki do osobnego polecenia. Testy wyłącznie syntetyczne.

## Weryfikacja

- Ruff, formatowanie, mypy (272 moduły), 7 kontraktów importów i Bandit: bez błędów.
- 1391 testów poza GUI przeszło, jeden DPAPI pominięty na Linuxie.
- 25 testów konfiguratora, powłoki i małej partii przeszło, w tym responsywność i oba motywy. Końcowe 10 testów pilota potwierdza osobne zgody, brak duplikatów, mieszane kategorie w podglądzie, blokadę niepewnych/odrzuconych wyników, filtrów i drugiego kanału.
- Testy syntetyczne. Bez zapisów na koncie właściciela; natywnego Windows nie sprawdzano.
