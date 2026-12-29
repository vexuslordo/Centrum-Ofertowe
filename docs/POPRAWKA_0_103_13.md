# VexLab 0.103.13 — różne kategorie w jednej paczce

- „Dobierz kategorie przez Allegro…” w kroku Produkty Allegro konfiguratora i Więcej działań Trybu zaawansowanego.
- Podpowiedź Allegro pobierana osobno dla każdego tytułu. Automatyczne przypisanie tylko jednej odrębnej propozycji; brak lub kilka wymaga ręcznego wyboru.
- Zachowane wcześniejsze ręczne wybory. Metadane pobierane raz dla każdej kategorii w partii.
- Jedna paczka może zawierać różne kategorie. Formularz parametrów pozwala wybrać grupę kategorii i trybu produktu; nie zmienia innych grup.
- Kategoria widoczna w liście produktów konfiguratora i kolumnie produktu Allegro.

Bez tworzenia lub publikacji podczas doboru: tylko GET i lokalne ustawienia robocze. Końcowe przygotowanie, walidacja i zgoda na wysyłkę pozostają wymagane. Bez migracji i zależności. Zawiera wcześniejsze poprawki podglądu, kodów i aktualizacji istniejących ofert.

Testy syntetyczne obejmują dwa produkty różnych kategorii, końcowe plany i izolację parametrów, ręczne wybory, niejednoznaczność i zmianę kontekstu/zatrzymanie. Kontrole kodu poprawne. Nie wykonywano zapisów na koncie użytkownika. Qt offscreen nie zastępuje odbioru natywnego Windows/DPI; znane ograniczenie Windows CI (#11) pozostaje.

[Instrukcja](KATEGORIE_PACZKI_ALLEGRO.md).

Zamknij program, rozpakuj ZIP do nowego folderu i uruchom „Uruchom VexLab.cmd”. Zachowaj katalog danych użytkownika. Paczka źródeł z uruchamiaczem, nie instalator Windows.
