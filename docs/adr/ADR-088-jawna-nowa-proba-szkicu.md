# ADR-088 — jawne odblokowanie nowej próby szkicu

Status: polecenie właściciela 2026-11-17: szkicu nie ma, a zapis innej wersji
blokuje dalszą pracę. Dotychczasowe domyślne zachowanie ADR-060/084/085 zostaje:
nieznany wynik i zmiana danych nigdy nie powodują automatycznego nowego POST.

Nowy, jawny wyjątek operatorski: Sprawdź blokadę i ponów dla pojedynczego SKU.
Najpierw odczyt właściwego konta/środowiska, zapisane ID (tylko HTTP404 oznacza
brak), stan operacji (202 w toku blokuje; błędy odczytu też), pełne wyniki
wyszukiwania SKU i tytułu/EAN oraz technicznej sygnatury starej próby.
Istniejąca oferta w jakimkolwiek statusie, możliwy duplikat, brak uprawnień,
błąd lub niepełna odpowiedź blokują. Brak odczytów nie jest dowodem odrzucenia.

Po kontroli program pokazuje konto, SKU, poprzednie ID i wyraźną informację,
że opóźnienie odczytu po nieznanym wyniku nadal może spowodować duplikat.
Operator musi także sprawdzić brak w panelu Allegro i jawnie zaakceptować
ryzyko nowej próby (domyślnie Nie). To nie jest potwierdzenie odrzucenia przez
API. Wymaga osobnego zatwierdzenia operatorskiego, nigdy automatycznej zgody.

Ponowna kontrola przed zmianą lokalnego rejestru; ważność podglądu do120s,
zgodność konta/SKU/planów i niezmienność starej próby. Poprzedni rekord jest
najpierw trwale archiwizowany pod nowym kluczem istniejącego atomowego rejestru;
dopiero potem zwalniana jest bieżąca blokada. Przy błędzie archiwum nic nie
zwalniać. Ponowne użycie tej samej kontroli blokowane. Bez nowego schematu.

Samo odblokowanie nie wysyła POST ani nie publikuje sprzedaży. Wymagane są
zwykła walidacja, kontrola duplikatów i osobne zatwierdzenie tworzenia nowego
INACTIVE. Zapisana przeszła próba nie jest wymazywana z archiwum. Produkt,
ceny i istniejące oferty nie są modyfikowane przez odblokowanie.

HTTP404 operacji może oznaczać wygasłą historię, nie odrzucenie. Przy braku
oferty i duplikatów dopuszcza wyłącznie opisane jawne potwierdzenie ryzyka
nowej próby. Domyślny odczyt wyniku nadal nie resetuje żadnej rezerwacji.
