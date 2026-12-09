# ADR-089 — masowa kontrola i odblokowanie nowych prób

Status: polecenie właściciela 2026-11-18: działającą akcję z ADR-088 wykonać
masowo. Zakres i ryzyko pojedynczego odblokowania pozostają takie same;
bez migracji, nowych bytów domeny i automatycznego POST/publikacji.

Wiele jawnie zaznaczonych pozycji w głównej tabeli albo Szczegółach wysyłki.
Szczegóły obsługują Ctrl/Shift i Zaznacz widoczne, przekazują dokładny wybór
z aktualnego filtra do akcji. Brak zaznaczenia nie oznacza całej paczki.

Neutralne DTO partii i wyników w przypadkach użycia. Każdy wiersz przechodzi
istniejące kontrole konta, SKU, ID, stanu operacji, duplikatów i technicznej
sygnatury. Jeden podgląd pokazuje pozycje do potwierdzenia i przyczyny odmowy.
Jedna jawna zgoda na dokładny zakres, domyślnie odznaczona; ostrzeżenie o
nieznanym wyniku i ryzyku duplikatu oraz konieczności sprawdzenia panelu
Allegro. Zablokowanych w podglądzie nie wolno odblokować w tej operacji.

Zgoda musi nastąpić do120s od zakończenia podglądu całej partii, a nie od
pierwszego wiersza długiego odczytu. Podczas potwierdzania każda pozycja
ponownie sprawdza konto i aktualny stan przed archiwizacją i zwolnieniem
rezerwacji. Aktualizowany wewnętrzny czas pojedynczej kontroli oznacza nowy
pełny odczyt przed zwolnieniem; nie pomija kontroli API ani porównania rejestru.
Po rozpoczęciu potwierdzonej partii czas wykonania kolejnych odczytów może
przekroczyć120s. Zmiana wcześniejszego rekordu nadal blokuje dany wiersz.

Operacja jest sekwencją niezależnych archiwizacji z wynikiem per SKU, nie
jedną transakcją całej partii. Błąd biznesowy jednej pozycji nie odbiera
wyników pozostałym. Anulowanie i błędy sesji/uprawnień/odczytu/rejestru
zatrzymują dalsze odblokowania; już wykonane pozostają w raporcie.
Wyłącznie odblokowane wiersze wracają do walidacji. Istniejące ID, stany
oraz plany pozostałych zachowane. Tworzenie INACTIVE wymaga późniejszego,
osobnego potwierdzenia według dotychczasowego procesu.

Testy: mieszane grupy, ponowne wykrycie oferty między odczytami, brak zgody,
wygaśnięcie zgody, odczyt dłuższy niż120s, anulowanie, błąd API, jeden podgląd
GUI i zaznaczenie wielu pozycji w Szczegółach. Oba motywy i brak nowego POST
podczas kontroli/odblokowania. Dane syntetyczne, bez prawdziwego konta.
