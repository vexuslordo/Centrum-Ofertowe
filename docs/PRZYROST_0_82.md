# 0.82 — Wiadomości Premium 2.0

Natywne wdrożenie kompozycji z przekazanego PDF i zrzutu ekranu.
Zachowane Allegro → Wiadomości oraz działające pobieranie prawdziwych rozmów.
Nie wymaga nowych uprawnień ani ponownego łączenia konta.

## Obsługa

- Pięć kompaktowych KPI z kolorowymi ikonami. Dwa pierwsze pokazują liczbę
  rozmów i nieodczytanych na pobranej stronie. Oczekiwanie, rozwiązanie 24h,
  czas odpowiedzi i trendy nie mają źródła danych w obecnym API: pozostają „—”.
- Wszystkie/Nieodczytane oraz lokalny zakres dat ostatniej aktywności.
  Wyszukiwanie obejmuje login i pobrany temat/fragment bieżącej strony.
  Kategorie Zwroty/Reklamacje/Spory/Archiwum są przygotowane wizualnie,
  nieaktywne do wdrożenia właściwego źródła klasyfikacji.
- Cztery kolumny: karty rozmów, informacje o rozmówcy, konwersacja z edytorem,
  panel VexAI. Węższe okna zwijają panele; przyciski Klient/VexAI pozwalają
  je otworzyć lub zamknąć. Na mniejszych szerokościach wyszukiwarka jest osobno.
  W niższym oknie edytor rozwija przycisk, aby pozostawić miejsce na historię.
- Karty: inicjał, login, czas, oznaczenie nieodczytania i źródło Allegro.
  Temat i fragment pojawiają się po otwarciu rozmowy, bez masowego GET w tle.
- Wiadomości rozmówcy po lewej, własnego konta po prawej na niebieskim tle.
  Strona czytana chronologicznie, najnowsza wiadomość na dole. Dostępne
  dotychczasowe strony starszych i nowszych wiadomości.
- Panel klienta pokazuje rzeczywisty login, platformę, flagę odczytu i ostatnią
  aktywność. Brak historii zakupów i powiązanych zamówień jest opisany jawnie.
- Edytor Odpowiedź/Notatka wewnętrzna: robocze formatowanie B/I/U/lista,
  oddzielna treść dla każdego wątku. Przycisk + Notatka otwiera właściwą kartę.
  Treść jest zachowywana tylko w pamięci otwartego widoku. **Nie jest wysyłana**
  i znika po zamknięciu widoku albo zmianie/odnowieniu sesji. Zapisz roboczo potwierdza
  właśnie ten zakres. Nie jest to trwały szkic w Allegro.
- VexAI BETA: Analiza/Sugestie/Szablony i komplet sekcji przygotowanych
  wizualnie. Brak backendu AI, wygenerowanych danych i płatnych żądań.
  Wyślij, Generuj AI, załączniki, linki, tagi, rozwiązanie i powiązanie zamówienia
  są nieaktywne i opisane jako niewdrożone w tym etapie.

## Granice

Dane z PDF są referencją projektu, nie statystykami konta. Brak produkcyjnych
mocków, migracji, nowych wywołań API, PUT /read, wysyłania odpowiedzi lub zmian
zamówień. PrestaShop/Amazon pozostają przyszłymi kanałami. Nie wymieniono
PySide6 na React i nie zmieniono pozostałych modułów ani menu aplikacji.
Zdalne treści nadal escapowane, bez pobierania obrazów/załączników i otwierania
linków. Dane klientów, podglądy i szkice są czyszczone po zmianie sesji.

## Weryfikacja

Testy filtrów bez dodatkowego HTTP, paginacji, odświeżania, osobnych szkiców,
notatek i czyszczenia konta, placeholderów bez fikcyjnych KPI/AI, układu i
zwijania paneli. Renderowanie obu motywów przy 1366×768, 1536×1024,
1920×1080 i 2560×1440. Kontrole całego projektu, audyt, czysta instalacja ZIP.
Wyłącznie syntetyczne rozmowy w testach. Windows/DPI i rzeczywiste konto
pozostają do ręcznego odbioru.
