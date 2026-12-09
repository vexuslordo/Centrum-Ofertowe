# 0.84.5 — status producenta przy wyłączonym zapisie lokalnym

Zgłoszenie właściciela 30.11.2026: po wyłączeniu zapisu produktów z paczki w lokalnej bazie tabela nadal pokazywała Brak producenta. Przyczyną było oznaczanie producent_wymagany na podstawie samej obecności usługi katalogu, bez uwzględnienia checkboxa zapisu. Klucz cache prezentacji także pomijał jego stan.

Prezentacja gotowości uwzględnia teraz włączony zapis lokalny. Zmiana checkboxa odświeża statusy, filtry, liczniki i panel bez ponownego sprawdzania paczki. Przy wyłączonym zapisie kontrola producenta lokalnego podaje Zapis lokalny wyłączony, również gdy w polu pozostała wcześniej wybrana nazwa. Po ponownym włączeniu zapisu pusty producent znów wymaga uzupełnienia. Etykieta braku jest jednoznaczna: Brak producenta lokalnego.

Nie zmieniono planów, wymaganych danych producenta/produktu Allegro, GPSR, EAN, API, wysyłki, zapisów lokalnych ani retencji kopii. Test osadzonego widoku sprawdza przełączenie w obie strony bez wymuszenia odświeżania, poprawny i błędny EAN, odznakę wiersza, zachowanie planów i brak wywołań API/zapisów producenta. Osobny test zachowuje błąd producenta produktu Allegro przy wyłączonym zapisie lokalnym.
