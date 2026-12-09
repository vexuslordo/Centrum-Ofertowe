# ADR-098 — wspólny system wizualny premium

Status: wdrożenie na wyraźne polecenie właściciela, 21.11.2026.

Właściciel zlecił pełny redesign wizualny w kierunku Linear/Vercel/Stripe,
z paletą #070B14/#0C1220/#121A2B i krojami Geist/JetBrains Mono.
Polecenie zastępuje starsze wytyczne kolorystyczne i typograficzne; zachowuje
układ informacji, moduły i workflow. Obraz UI_REFERENCE.png i oryginalne loga
pozostają niezmienione. Nie stanowią nowej wytycznej palety dla tego przyrostu.

Wspólne tokeny i prezentacyjne delegaty/style Qt, lokalne fonty OFL, subtelne
animacje bez przechwytywania wejścia. Żadnych zmian modeli domeny, API,
bindings/komend biznesowych, schematu lub danych. Dane nieznane nadal neutralne;
referencyjne liczby i trendy nie stają się seedami.

Skutek: wspólna czytelność i spójność całego programu przy zachowanej
kompatybilności. Wymagane regresje zachowania i kontrola obu motywów.
Szczegóły: ../PRZYROST_0_75.md.
