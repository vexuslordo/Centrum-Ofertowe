# Czytelne błędy i kontynuacja wysyłki — roboczo po 0.103.19

Właściciel zatwierdził propozycję jasnych statusów, powodów, następnego kroku,
klikalnego podsumowania i akcji „Sprawdź poprawione i wyślij pozostałe”.

Warstwa prezentacji pokazuje: Do poprawy, Błąd wysyłki, Wstrzymane, Sprawdź wynik,
Szkic zapisany, Gotowe i Nie wysłano. Opublikowane i Już na Allegro pozostają
odrębnymi informacjami o ofertach istniejących. Źródłowe stany WynikTworzenia,
ID, rejestr zapisów i raporty nie zmieniają formatu. Nieznany status nie otrzymuje
etykiety sukcesu ani zgody ponownego tworzenia.

Potwierdzony szkic wymagający uzupełnienia w Allegro nadal jest zapisanym szkicem:
komunikat wyjaśnia uzupełnienie, a przycisk otwiera odczytowy podgląd po ID. Nie
kieruje do ponownego POST. Niepewność zapisu lub treści/ustawień zachowuje Sprawdź
wynik oraz dotychczasową weryfikację. ACTIVE nie jest liczone jako wynik niepewny.

Panel pozycji zachowuje pełny, kopiowalny powód. Jednoznaczne braki prowadzą do
istniejących formularzy GPSR, parametrów (także EAN, jeśli występuje w metadanych),
dostawy, warunków, VAT, kategorii lub danych oferty. Nie tworzy się zastępczych
danych. Wieloznaczne błędy nadal pokazują wybór rodzaju poprawki; zdjęcia/opisy
wymagające zmiany źródła nadal mają taką instrukcję. Problem autoryzacji ma przycisk
Sprawdź połączenie otwierający Integracje Allegro.

Podsumowanie podaje potwierdzony zapis szkiców, liczbę pozycji do poprawy,
odrzuconych i wymagających sprawdzenia. Przyciski grup zaznaczają ich pozycje i
odsłaniają szczegóły (jawnie czyszczą filtry). Nie zmieniają zakresu paczki ani
nie uruchamiają zapisu. Status gotowości w podsumowaniu uwzględnia zmianę danych
od ostatniego przygotowania i wymaganie producenta lokalnego. Gotowość całej
paczki przed pierwszą wysyłką nie wygląda jak potwierdzenie wysłania.

Sprawdź poprawione i wyślij pozostałe:

1. Zbiera wyłącznie edytowalne wyniki niewysłane, do poprawy, gotowe, odrzucone
   lub wstrzymane; pomija istniejące ID, niepewne wyniki i wykryte duplikaty.
2. Korzysta z dotychczasowego przygotowania całej paczki (odczyty/walidacja).
   Wyniki już zapisane lub niepewne pozostają chronione.
3. Do wysyłki kwalifikuje wyłącznie gotowe pozycje z zapamiętanego zakresu.
   Odrzucenie danych bez poprawki nie jest usuwane. Pewne odrzucenie limitem
   lub autoryzacją może być jawnie ponownie sprawdzone po przywróceniu dostępu.
4. Wyświetla standardowe końcowe potwierdzenie z domyślną odmową. Anulowanie,
   błąd przygotowania, zmiana konta lub brak gotowych pozycji nie zlecają zapisu.
5. Jeśli filtry ukrywają pozycje dokładnego zakresu, prosi o ich wyłączenie;
   pusty wybór nie przechodzi w przypadkową wysyłkę całej paczki.

Akcja dotyczy Allegro; przy wybranym PrestaShop prosi o wybór wyłącznie Allegro.
Osobne wyniki PrestaShop pozostają widoczne w podsumowaniu kanałów. Równoległość
zapisów, automatyczne ponowienia, publikacja oraz rejestr niepewnego zapisu nie
są zmieniane. Limit nadal wymaga odczekania; nie jest obchodzony przez nowy przycisk.

Testy syntetyczne obejmują etykiety, zapis z brakującym ID, grupy i ich zakresy,
kontynuację z odmową/zgodą, pojedynczy POST wyłącznie dla pozostałej pozycji,
sprawdzenie po limicie, blokady zapisanych/niepewnych wyników, podgląd po ID
w pełnym oknie, utratę gotowości po edycji i osobny wynik PrestaShop. Bez
rzeczywistych zapisów na koncie użytkownika, w środowisku Linux. Natywnego Windows
nie zweryfikowano. Bez migracji, nowych zależności i nowej paczki do polecenia.

Po zgłoszeniu niejasnego komunikatu „Wybierz rodzaj sprzedaży”: pomoc wskazuje
konkretne pole w „VAT według krajów” → „Rodzaj sprzedaży i zwolnienia”. Stawka VAT
nie zastępuje wyboru rodzaju sprzedaży. Raport ma przycisk otwierający właściwy
formularz dla jednej pozycji; zapisane/niepewne wyniki pozostają chronione.
Wartości podatkowe nadal wybiera użytkownik. Brak zmian walidacji lub zapisów API.
Weryfikacja: 71 testów pomocy/raportu/przepływu wysyłki, Ruff, mypy i 7 kontraktów importów.

Wykryte duplikaty mają wspólną prezentację w ręcznej kontroli i serii wysyłki.
Potwierdzony ACTIVE: Opublikowane; INACTIVE: Szkic na Allegro; ENDED: Zakończona;
ACTIVATING: W trakcie publikacji. Nie nazywamy szkicu gotowym bez walidacji.
Przy wielu wynikach aktywny ma pierwszeństwo, a jego ID odpowiada pokazanemu
statusowi. Wszystkie dopasowania pozostają w szczegółach, wybór celu aktualizacji
nadal wymaga potwierdzenia. Wynik nieznany pozostaje odrębny. Pole publikacja
jest odczytową informacją wyniku w RAM; bez migracji i zmiany rejestru zapisów.
Weryfikacja: 53 testy wyników, duplikatów, propozycji aktualizacji i serii.
