# 0.75 — wspólny redesign wizualny VexLab

Na polecenie właściciela z 21.11.2026 odświeżono całą warstwę prezentacji,
zachowując moduły, kolejność informacji, ekrany, wybór i dotychczasowe komendy.
Nie zmieniono API, serwisów, przypadków użycia, schematu, źródeł lub danych.

## System powierzchni i typografia

Ciemny motyw: tło #070B14, nawigacja #0C1220, powierzchnia #121A2B,
najechanie #172235, aktywna powierzchnia #1D2A40. Główne akcje #3B82F6,
najechanie #60A5FA, akcent #06B6D4, sukces #10B981, ostrzeżenie #F59E0B,
błąd #EF4444. Jasny i systemowy motyw zachowano z odpowiednim kontrastem.

Lokalne Geist oraz JetBrains Mono w wagach 400/500/600/700, licencje OFL
w src/vexlab/gui/zasoby/fonty. Krój techniczny obejmuje odpowiednie kolumny,
pola identyfikatorów i wartości liczbowe; nazwy produktów pozostają w Geist.
Delegat zmienia wyłącznie opcję malowania, zachowując oryginalne edytory/model.

## Komponenty

KPI: liczba do 36 px, opisy i ikona w tle o kryciu 12%, subtelna poświata,
bez zwiększania dotychczasowych wysokości. Długie kwoty dopasowują rozmiar kroju
zamiast obcinać wartość. Nie dodano fikcyjnych trendów ani wyników synchronizacji.

Sidebar: zwarte grupy, brak ramek nagłówków, spokojne własne ikony SVG,
niebieska linia i poświata przy aktywnej pozycji. Trasy i zwijanie bez zmian.
Tabele: bez siatki i silnych pasów, subtelne najechanie i wybór; zachowane
sortowanie, edycja, klawiatura, wielokrotny wybór oraz wszystkie kolumny/dane.
Inspektory: powierzchnie i odstępy zamiast nadmiaru linii, zaokrąglone zdjęcia
bez modyfikowania źródeł. Brak przypisanego logo cennika nie rezerwuje dużego
pustego pola zdjęcia. Zachowane marginesy
przewijania i wszystkie akcje. Nie przywrócono bloku pod tabelą ani logotypów
przewoźników wycofanych przez właściciela.

Primary oznacza główne akcje, secondary pozostałe kontrolki, ghost historię
i przejścia. Animowane najechanie/fokus i delikatne wejście menu mają 180 ms;
Qt, bez nieobsługiwanej deklaracji CSS transition. Warstwa animacji nie
przechwytuje myszy i nie opóźnia komend. Respektuje system ReducedMotion
oraz właściwość aplikacji ograniczAnimacje. Bez ciężkich efektów na tabelach.

## Weryfikacja

Pełny check.py --osobne-procesy-gui i statyczne kontrole projektu, testy
fontów/znaków rynków, zachowania oryginalnych edytorów, wyboru i kliknięć.
Renderowanie obu motywów, 1366×768, 1920×1080, 2560×1440, 3440×1440 oraz
reprezentatywnych okien. Nie wykonano rzeczywistych zapisów kanałów.
Odbiór Windows/DPI pozostaje do wykonania; testy Qt na Linuksie go nie zastępują.
