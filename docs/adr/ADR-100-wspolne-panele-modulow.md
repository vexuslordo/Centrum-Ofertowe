# ADR-100 — wspólne powierzchnie paneli i kolorowe menu

Status: zaakceptowane poleceniami właściciela 21.11.2026.

## Kontekst

Właściciel wskazał panele Dashboardu jako wzorzec koloru i kompozycji,
początkowo dla Cenników i Nowych ofert, następnie dla całego programu.
Dodatkowo wymaga czytelniejszego menu z kolorowymi ikonami.

## Decyzja

Warstwa premium dostarcza wspólne funkcje `tlo_panelu` i `styl_paneli`.
Styl globalny i lokalne style modułów korzystają z jednej definicji.
Dashboard zachowuje wygląd referencyjny. Przewijana zawartość inspektorów
pozostaje przezroczysta. Główne panele mają wyrównane marginesy i nagłówki;
wewnętrzna hierarchia, szerokości, kolejność kontrolek i tabele bez zmian.
Nie tworzymy nowego systemu komponentów ani równoległej ścieżki nawigacji.

Istniejąca mapa kolorów ikon menu ponownie określa barwy SVG, z osobnymi
wariantami dla obu motywów. Logotypy kanałów pozostają oryginalne.
Statusy i KPI zachowują barwy znaczeniowe.

## Konsekwencje

Zmiana wyłącznie prezentacyjna, bez API, przypadków użycia i migracji.
Testy renderowania wykrywają rozbieżne powierzchnie i utratę barw ikon.
Regresje GUI sprawdzają istniejące akcje, edycję i zaznaczanie.
