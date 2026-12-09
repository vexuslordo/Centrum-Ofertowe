# ADR-116 — dokładne różnice weryfikacji szkiców

Status: kontynuacja zgłoszeń właściciela 02.12.2026 po0.91.1.

Scenariusz: w Szczegółach wysyłki użytkownik widzi konkretne pole produktu Katalogu Allegro, wartość wysłaną i wartość odczytaną, zamiast samego boolFalse. Raport techniczny portu ma tuple opisów i jawny wynik logiczny. Dotychczasowe adaptery testowe zwracające bool nadal są obsługiwane. Jedno wywołanie portu to nadal pojedynczy GET produktu, bez dodatkowych żądań diagnostycznych.

Zachowujemy dokładne warunki porównania UUID, nazwy, kategorii, publikacji i parametrów. Nie uznajemy zmienionej nazwy lub wartości za zgodne na podstawie podobieństwa. Brak lub nieprawidłowy format pola jest raportowany, a nie ignorowany. Podglądy wartości są ograniczone i prezentowane jako tekst, z escapowaniem znaków HTML/kontrolnych. Bez utrwalania surowych odpowiedzi, dodatkowych danych w rejestrze prób lub logowania treści.

Różnica opisu wskazuje liczbę sekcji/elementów lub pierwszą różniącą się sekcję i element, typ oraz podgląd tekstu/adresu. Dotychczasowe porównanie opisu, historyczny odcisk i blokada ponownegoPOST pozostają bez zmian. Ucięty podgląd jest oznaczony; jego zgodność nie jest dowodem zgodności pełnej wartości. Dla tytułu, ceny, waluty i ilości też pokazujemy parę wartości. Brak historycznej mapy adresów zdjęć nie jest zastępowany zgadywaniem; nie deklarujemy identyczności fotografii na podstawie podobnego URL.

Wiadomość istniejącego szkicu zawiera raport produktu; istnienie i kontrola danych pozostają rozdzielone jak wADR115. Brak migracji, zmian Produktów i operacji zapisu Allegro/PrestaShop. Testy rozróżniają wszystkie przyczyny, pełne porównanie mimo ograniczenia podglądu, niezmienny rejestr i pojedynczyPOST także po ponowieniu sprawdzania.
