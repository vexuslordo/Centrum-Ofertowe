# GPSR — odnowienie po odrzuceniu autoryzacji

Poprawka robocza po 0.103.17. Screen pokazał błąd autoryzacji dla wszystkich sześciu
list. Częściowy odczyt słowników zamieniał HTTP401 w zestaw komunikatów i pustych
list, nie sygnalizując konieczności odnowienia tokenu. Konfigurator nie uruchamiał
z tego miejsca istniejącego odnawiania połączenia.

Odczyt słowników przerywa teraz po pierwszym AUTORYZACJA/WYGASLA/KONTO lub LIMIT.
Częściowe wyniki pozostają dostępne przy innych błędach pojedynczych rejestrów,
w tym brakujących uprawnieniach konkretnej listy. Nie są używane jako pełny cache.

Formularz GPSR/dostawy/warunków ma opcjonalną funkcję odnowienia połączenia. W
produkcyjnym konfiguratorze korzysta z istniejącego koordynatora Allegro. Po błędzie
AUTORYZACJA/WYGASLA oczekuje na odnowienie i raz ponawia wyłącznie odczyt list.
Koordynator najpierw przekazuje nową sesję konfiguratorowi, potem uruchamia dalszy
odczyt. Równoczesne prośby współdzielą jedno odnowienie. Wpisany tekst i ustawienia
formularza pozostają zachowane; nic nie jest wysyłane do ofert.

Drugie odrzucenie tokenu kończy próbę komunikatem. Brak zapamiętanego połączenia
wymaga połączenia konta w Ustawieniach. HTTP403 nadal wskazuje na uprawnienia i nie
uruchamia odnawiania. Zamknięty formularz nie ponawia odczytu po spóźnionym sukcesie.
Rozłączenie lub zmiana konta/konfiguracji nadal blokują dalsze żądania.

Testy syntetyczne obejmują: pojedyncze żądanie przed przerwaniem HTTP401, jedno
odnowienie i ograniczone ponowienie, wczytanie producentów, zachowanie instrukcji,
brak ponowienia po zamknięciu, kolejność token/listy oraz dotychczasowe formularze
i odnowienie sesji w pełnym oknie. Bez rzeczywistych zapytań lub zapisów na koncie
użytkownika. Weryfikacja Linux; natywnego Windows nie sprawdzono.

Bez migracji, nowych zależności i nowej paczki do osobnego polecenia.
