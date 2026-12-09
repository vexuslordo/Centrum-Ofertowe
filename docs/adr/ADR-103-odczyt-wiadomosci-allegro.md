# ADR-103 — odczyt wiadomości Allegro wewnątrz aplikacji

Zakres: kontynuacja roadmapy na polecenie właściciela 23.11.2026,
realizacja części dotyczącej odczytu rozmów z ADR-095. Wysyłanie wiadomości
pozostaje następnym etapem, niewdrożonym w tym przyroście.

## Scenariusz i granice

Zamówienia → szczegóły → Wiadomość otwiera centrum rozmów bieżącego konta.
W publicznym v1 lista wątków nie obsługuje filtra zamówienia/loginu.
Dlatego login kupującego jest wyłącznie lokalnym filtrem bieżącej strony.
Widok wyraźnie opisuje ten zakres; nie ustanawia relacji rozmowy z konkretnym
zamówieniem. Brak wyników filtra nie oznacza braku rozmowy na innych stronach.
Nie powstaje nowy model Klienta, Zamówienia ani migracja SQLite.

## Porty i uprawnienia

Osobny przypadek użycia z portem API sprawdza sesję, opcjonalną zgodę,
identyfikatory i granice stron. Adapter kanalu tłumaczy publiczne v1:
GET /messaging/threads oraz GET /messaging/threads/{threadId}/messages.
Strony po 20 wpisów; brak totalCount nie jest zastępowany sztucznym licznikiem.
Maksymalny offset listy to 15000000, wiadomości 15000, zgodnie z OpenAPI.
Nie używamy filtrów dostępnych wyłącznie w beta.

OAuth wymaga opcjonalnego allegro:api:messaging. Allegro nie udostępnia
osobnego scope odczytu: zgoda umożliwia również zapis po stronie Allegro,
ale VexLab w tym etapie używa tylko GET. Użytkownik widzi tę informację.
Flaga w zapamiętanym, szyfrowanym połączeniu jest domyślnie fałszywa,
także dla dawnych plików. Zmiana wymaga ponownego zatwierdzenia zgody.

## Prywatność i współbieżność

Treść i rozmówcy tylko w RAM. DTO ukrywają treść/login/załączniki w repr.
Nie ma SQLite, eksportu, logowania odpowiedzi, pobierania avatarów,
załączników ani interpretacji HTML. Wyświetlane są wyłącznie ich nazwy.
Błędy mapowania nie zawierają odpowiedzi API. Transport zachowuje istniejące
limity i klasyfikację błędów. Brak automatycznego retry.

GUI wykonuje I/O przez istniejący mechanizm zadań. Generacje stron i wyboru
wątku odrzucają spóźnione odpowiedzi. Zmiana sesji zamyka widok i czyści dane;
callback sprawdza tożsamość sesji również przed pokazaniem wyniku.
Otwieranie rozmowy nie wywołuje PUT /read. Brak edytora/wysyłania wiadomości.

## Weryfikacja

Testy portów, publicznych URL, zakresów, błędnych odpowiedzi, uprawnień,
zgodności dawnych połączeń, paginacji, czyszczenia danych i spóźnionych
callbacków. Testy z syntetycznymi danymi, bez dostępu do rzeczywistych rozmów.
Wymagany ręczny odbiór Windows/DPI i rzeczywistej zgody po stronie właściciela.
