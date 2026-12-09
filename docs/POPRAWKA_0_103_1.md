# VexLab 0.103.1 — przegląd zamówienia dopasowany do ekranu

07.12.2026, zgłoszenie właściciela: nadal trzeba przewijać, cały ekran ma się mieścić.

## Zmiana

Usunięto przewijane kolumny. Nagłówek, wszystkie sekcje, podsumowania oraz stopka
mieszczą się w pełnym oknie aplikacji z belką, menu i zakładkami, także 1366×768.
Gęstsza typografia i odstępy; KPI 62px, krótsze nagłówki i zwarte karty po bokach.
Historia/status jest zwięzłym pasmem trzech potwierdzonych informacji. Żadne
nowe daty historycznych zdarzeń nie są wymyślane.

Długie wartości mają czytelny skrót z wielokropkiem, pełną podpowiedź i pełny
tekst po dwukrotnym kliknięciu lub Enter/Spacji. Okno tekstu pozwala kopiować
całość bez skracania. Dane adresowe i pełne dane zamówienia otwierają się
w osobnym podglądzie, zamiast rozpychać karty głównego ekranu.

Większe zamówienia mają strony produktów, dobierane do wysokości panelu.
Strzałki przy Produkty udostępniają wszystkie wczytane pozycje bez dodatkowych
żądań API. To zastępuje pionowe przewijanie listy, bez usuwania pozycji.
Mini czat ma do trzech zwięzłych dymków; pełną wiadomość można otworzyć,
a dotychczasowe okno rozmowy i szkic działa nadal.

Nie ukryto po prostu pasków przewijania. Kolumny są zwykłymi układami sekcji,
a widoczna strona produktów mieści się w wysokości swojego panelu. Obszerny
pełny tekst jest dostępny na żądanie w podglądzie; nie próbuje się wciskać
nieograniczonej ilości tekstu naraz w główny ekran.

## Zachowanie i kontrole

Bez zmian modeli, cen, statusów, odczytów, zapisu powiązań i schematów baz.
Nie uruchomiono nowych akcji Allegro. Obsługa klawiatury ma widoczny focus.

Test regresji używa rzeczywistego OknoVexLab z menu i belkami oraz dwiema
warstwami zakładek; obejmuje ciemny/jasny motyw oraz 1366×768, 1536×864 i 1920×1080.
Sprawdza granice wszystkich kart, brak przewijania widocznych produktów,
przejście przez wszystkie 12 pozycji bez nowych odczytów oraz pełny tekst
z klawiatury i kopiowanie bez utraty danych. Nie jest to sam wysoki dialog.

Pełne końcowe kontrole: 2016 testów zaliczonych, 1 pominięty (DPAPI tylko Windows).
Ruff, formatowanie, mypy (254 moduły), 7 kontraktów importów i Bandit poprawne.
Audyt runtime/dev bez znanych podatności. Świeża paczka: 40 testów dopasowania,
kart, podglądów i animacji poprawnych; start całej aplikacji na pustym
katalogu danych oraz metadane 0.103.1.dev0 poprawne. Kod ZIP porównany bajtowo
z testowaną świeżą instalacją.
Linux/offscreen; odbiór Windows i prawdziwe konto Allegro nie były sprawdzane.
