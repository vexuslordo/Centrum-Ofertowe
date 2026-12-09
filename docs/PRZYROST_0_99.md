# VexLab 0.99 — sprawy i powiązane zamówienia

03.12.2026. Implementacja natywna PySide6, nie wizualizacja.

## Powiązanie zamówienia

1. Otwórz Allegro → Wiadomości i wybierz rozmowę.
2. W panelu klienta wybierz **Powiąż zamówienie**.
3. Wybierz pozycję z listy zamówień tego loginu albo wklej pełny identyfikator.
4. Wybierz **Powiąż i zapamiętaj**. Po odczycie kontrolnym pojawi się potwierdzenie.
5. Zapamiętane zamówienia są w rozwijanej liście. **Pokaż zamówienie** odczytuje
   aktualne dane; **Odłącz od rozmowy** usuwa wyłącznie powiązanie lokalne.

Lista ma przycisk doładowania następnych zamówień. Dane kupującego są sprawdzane
przed zapisem; zamówienie innego klienta nie zostanie przypisane. Pierwsze
powiązanie jest weryfikowane po loginie, ponieważ API rozmowy nie podaje buyer.id;
stały buyer.id z zamówienia jest zapamiętany i sprawdzany przy dalszej pracy.
W razie braku dostępu włącz odczyt zamówień i wiadomości w Integracje → Allegro,
następnie połącz konto ponownie. Nie są wymagane nowe uprawnienia zapisu.

Powiązanie pozostaje po zamknięciu programu, osobno dla konta, środowiska
oraz rozmowy. Jest w małej bazie **wiadomosci/powiazania.sqlite3** w katalogu
danych VexLab. Zawiera wyłącznie identyfikatory i skrót loginu. Nie powiela
zamówień, czatów, kontaktów i bazy produktów. Przenosząc dane, zachowaj także
ten plik przy zamkniętym programie. Kopia samego katalog.sqlite3 go nie zawiera.
W razie błędu pliku program go nie usuwa ani nie zastępuje pustą bazą.

## Zwroty, reklamacje i dyskusje

Karty spraw są spójne wizualnie z Wiadomościami. Obok jest panel szczegółów,
a w reklamacji i dyskusji korespondencja w dymkach z rolą autora i datą.
Zwrot pokazuje jego pozycje, przesyłki i rzeczywisty stan bez pustego czatu.
KPI pozostają wspólnymi kafelkami programu; statusy i terminy z 0.98 zachowane.

Przewijaj historię w dół: następne wpisy doładują się bez usuwania poprzednich
oraz bez przeskoku przewinięcia. Możesz także użyć **Wczytaj dalszą historię**,
zwłaszcza po błędzie lub gdy wpisy mieszczą się na ekranie. Kolejność pochodzi
z API, które nie deklaruje sortowania. Odświeżenie aktualizuje odczytane wpisy;
zmiana sprawy/konta czyści jej historię i odrzuca spóźnione odpowiedzi.

Wysyłanie wiadomości, decyzji reklamacyjnych i zmian zamówień nie jest częścią
tego przyrostu. Odczyty spraw pozostają API beta Allegro.

## Sprawdzenia

Pełne scripts/check.py --osobne-procesy-gui: 1923 testy zaliczone,
1 test Windows DPAPI pominięty na Linux. Ruff, formatowanie, mypy
(243 moduły), kontrakty importów, Bandit oraz diagnostyka zakończone poprawnie.
Audyt zależności produktu i dev: brak znanych podatności.
Dodatkowo potwierdzono klawiaturę wyboru zamówienia, uruchomienie całej
aplikacji i podłączenie przypadku użycia w obu wejściach do Wiadomości.
Natywne rendery kontrolne: oba motywy, 1366×768 oraz 1920×1080; dane syntetyczne.
Nie wykonano testów na prywatnym koncie Allegro ani odbioru na Windows.
Decyzja: [ADR-125](adr/ADR-125-kontekst-zamowien-rozmowy.md).
