# VexLab 0.102.1 — lifting szczegółów zamówienia

05.12.2026. Właściciel przekazał referencję i wytyczne stylistyczne oraz
potwierdził wdrożenie w programie. Zakres: estetyka istniejącej karty;
zachowanie danych, sekcji, logiki i procesu. Poprzedni przyrost pozostaje
aktualny w zakresie podglądu, automatycznych powiązań i szkiców.

## Wygląd

Trzy kolumny o proporcjach 25/50/25. Inter: tytuł 32, nagłówki kart 18,
wartości 14, etykiety 13 i tekst pomocniczy 12px. Ciemna paleta z briefu:
tło #07111F, panele #101B2E, karty #16253D, tekst #F8FAFC/#94A3B8 i niebieski
akcent #3B82F6. Jasny motyw zachowany. Obramowania subtelne, karty zaokrąglone
14px, większe odstępy, nagłówki z lokalnymi ikonami Lucide.

KPI to wariant wspólnego komponentu programu: ta sama paleta i tło,
kompaktowy krój Inter oraz ikona po lewej. Stan płatności nadal pochodzi
z istniejącego wyliczenia. Produkty mają mniejsze wiersze z oddzieloną
nazwą, SKU, ceną jednostkową i ilością oraz neutralną ikoną. Wszystkie pozycje
i dotychczasowe informacje są dostępne. Pełny numer pozostaje w szczegółach,
podpowiedzi i kopiowaniu; nagłówek używa krótszej reprezentacji.

Przyciski mają wspólne obramowania i stany hover/focus/disabled; karty
rozjaśniają obrys po najechaniu. Natywne interakcje nie przesuwają formularza.
Prawa kolumna ma niezależne przewijanie, aby widok mieścił się także
przy wysokości 768px; stopka pozostaje widoczna. Stała stopka grupuje istniejące akcje i wyróżnia przejście do szkicu rozmowy.
Menu Więcej akcji jest skrótem do tych samych przycisków odświeżenia,
tekstowego podglądu i odłączenia, z ich aktualnymi stanami dostępności.
Przycisk Wiadomość i szkic otwiera tę samą istniejącą rozmowę.

## Zachowanie

Bez zmian modeli, API, trwałości powiązań, statusów, mechanizmu szkiców,
uprawnień, schematów baz lub migracji. Brak nowych operacji na Allegro.
Dotychczasowe sekcje Kupujący, Dostawa, Płatność, Produkty, Szczegóły,
Wiadomości zachowane. Ilustracyjne dane referencji o historii zdarzeń,
dokumentach i analizie AI nie stanowią nowych źródeł danych ani funkcji;
zakres odczytu pozostaje taki jak w 0.102. Nie wstawiono danych demonstracyjnych.

## Sprawdzenia

Pełne końcowe kontrole: 2002 testy zaliczone, 1 pominięty (DPAPI tylko Windows).
Ruff, formatowanie, mypy (251 modułów), 7 kontraktów importów i Bandit poprawne.
Audyt runtime/dev bez znanych podatności. Świeża paczka: 18 testów kart,
podglądu i szkiców oraz kontrola skrótów menu/stopki poprawne; start całej
aplikacji na pustym katalogu danych poprawny, metadane 0.102.1.dev0.
Dodatkowe sprawdzenie wysokości widoku w 768px zapobiega powiększaniu okna.
Kod paczki porównany bajtowo z testowanym.
Kontrole obu motywów, 1536×1024 i 1366×768, rzeczywiste zrzuty Qt.
Linux/offscreen; odbiór Windows i prawdziwe konto Allegro nie były sprawdzane.
