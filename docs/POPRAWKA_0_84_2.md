# 0.84.2 — wybór kopii przy usuwaniu produktów

Na polecenie właściciela 24.11.2026 potwierdzenie usuwania zaznaczonych lokalnych produktów lub wszystkich wyników ma checkbox „Zachowaj kopię bazy przed usunięciem (zalecane)”. Domyślnie zaznaczony; Anuluj pozostaje domyślnym przyciskiem. Wyłączenie pomija utworzenie nowej kopii, nie usuwa wcześniejszych kopii. Komunikat po operacji podaje lokalizację kopii albo informację o jej pominięciu.

Zakres obejmuje produkty i ich dotychczasowe zależne zdjęcia, ceny i powiązania. Producenci, cenniki oraz inne słowniki pozostają. Istniejąca blokada dla produktów z lokalnymi szkicami i osobne potwierdzenie ich wspólnego usunięcia pozostają zachowane; wybór kopii obowiązuje również wtedy. Nie zmieniono innych operacji usuwania, ofert w Allegro ani schematu SQLite.

Port i adapter usuwania mają opcję zachowaj_kopie=True. Pominięcie kopii nie omija kontroli wersji ani transakcji: konflikt lub błąd nadal wycofuje usuwanie całego zakresu. Kopia, jeśli wybrana, musi zakończyć się przed pierwszym DELETE. Odtworzenie wymaga wskazania zachowanej kopii w osobnym katalogu danych. Brak nowej kopii nie pozwala cofnąć operacji z okna usuwania.

Testy używają wyłącznie syntetycznej bazy: oba warianty, zachowanie producenta i niewybranych produktów, nienaruszanie starej kopii, domyślne zabezpieczenia i anulowanie dialogu oraz przekazanie wyboru przez GUI do rzeczywistego usuwania.

## Opcjonalny zapis paczki w katalogu lokalnym

Na dodatkowe polecenie właściciela w Ustawieniach paczki jest checkbox „Zapisz produkty z paczki w bazie lokalnej”. Domyślnie zaznaczony, zachowuje poprzednie działanie. Po odznaczeniu podczas wysyłki nie wywołuje się zapisu lokalnych produktów, producenta, zdjęć i cen ani ich nowych powiązań. Nie jest wtedy wymagany producent lokalny. Potwierdzenie wysyłki wyraźnie podaje wybrany tryb. Ponowne zaznaczenie przywraca zapis; wybór obowiązuje dla bieżącej paczki i nie zmienia już zapisanych produktów. W trakcie operacji wybór jest zablokowany i przechwycony dla uruchomionej serii. Nie zmienia planów Allegro ani nie uruchamia walidacji. Rejestr bezpieczeństwa wysyłki szkiców nadal działa niezależnie od zapisu do katalogu produktów.
