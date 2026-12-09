# 0.77 — wspólne panele całego programu i kolorowe menu

Na polecenie właściciela z 21.11.2026 boczne panele oraz standardowe karty
modułów przyjmują powierzchnię widgetów Dashboardu. Jeden wspólny styl
określa delikatny gradient, zaokrąglenie 9 px, brak dodatkowej ramki
oraz nagłówki 13 px / 600. Główne panele Cenników i Nowych ofert mają
wyrównane wewnętrzne marginesy 12 px. Pozostałe karty i integracje korzystają
z tej samej powierzchni. Inspektory Allegro, PrestaShop i Zamówień,
formularze i ręczny edytor zachowują wspólne powierzchnie również
w jasnym motywie. Treść przewijana nie dodaje odmiennego tła.

Menu używa istniejących ikon SVG i przypisanych do modułów kolorów:
produkty — turkus, cenniki — złoty, producenci i AI — fiolet,
aktywne oferty — zieleń, szkice — bursztyn. Zachowane oryginalne
logotypy Allegro i PrestaShop, aktywny pasek, fokus oraz animacje.

Bez zmian tabel, kolumn, modeli, workflow, danych, API i komend.
Statusy oraz KPI zachowują kolory znaczeniowe. Nie dodano menu funkcji,
których dany moduł nie obsługuje. Przygotowanie paczki nadal waliduje
dopiero po jawnym końcowym przygotowaniu, zgodnie z 0.76.

## Weryfikacja

Kontrole statyczne i pełny zestaw testów z osobnymi procesami GUI.
Test porównuje renderowane powierzchnie paneli i kolory ikon w obu
motywach. Renderowanie Cenników i Nowych ofert w czterech rozdzielczościach.
Bez rzeczywistych zapisów na kanałach; odbiór Windows/DPI pozostaje otwarty.
