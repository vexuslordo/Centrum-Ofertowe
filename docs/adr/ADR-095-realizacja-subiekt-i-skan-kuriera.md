# ADR-095 — reguły przyszłej realizacji zamówienia

Status: wymaganie właściciela z 2026-11-18, zapisane do roadmapy.
Integracja i automatyczne zmiany statusów NIE są wdrożone tym dokumentem.

Docelowe znaczenia:

- **Do wysyłki**: potwierdzony wydruk paragonu oraz potwierdzona realizacja
  tego samego zamówienia w Subiekcie. Oba warunki muszą być spełnione.
- **Wysłane**: potwierdzony pierwszy skan fizycznego przejęcia danej przesyłki
  przez kuriera, z wiarygodnego źródła śledzenia przewoźnika.

Samo utworzenie dokumentu, PDF-a, etykiety, numeru przesyłki lub zlecenia
odbioru nie dowodzi spełnienia tych warunków. Ponowne dostarczenie tego samego
zdarzenia nie może wywoływać kolejnego przejścia lub dublowania dokumentów.
Wymagana korelacja zamówienia, dokumentu Subiekta i przesyłki. Szczegóły
wielopaczkowości, anulowania i cofnięć pozostają do określenia przed wdrożeniem.

Aktualny widok nadal odczytuje natywne statusy Allegro. SENT z Allegro nie jest
w tym etapie niezależnym dowodem skanu kuriera, a READY_FOR_SHIPMENT nie jest
dowodem wydruku paragonu. Integracja ma przechowywać źródło potwierdzenia;
nie zastępować braku danych domysłem. Nie zmieniamy teraz schematu bazy ani
modelu domenowego i nie aktywujemy połączenia z Subiektem lub przewoźnikami.

Wiadomości: osobny przyszły etap integracji Allegro. Docelowo odczyt wątku
oraz wysyłanie bezpośrednio z programu po jawnej akcji użytkownika i uzyskaniu
właściwego uprawnienia. Przycisk Wiadomość do tego czasu jest nieaktywny;
nie kieruje na zgadywany lub niedziałający adres strony.
