# ADR-104 — natywny interfejs Wiadomości 2.0

Źródło: polecenie właściciela 23.11.2026, PDF
VexLab_Premium_Modul_Wiadomosci_2_0.pdf i załączony wzór ekranu.
Dokument opisuje frontend React i dane mock. Realizujemy wzór wizualny
wewnątrz istniejącej aplikacji PySide6, bez wymiany stosu i bez zastępowania
działającego odczytu Allegro danymi demonstracyjnymi.

## Granice

Cztery kolumny: rozmowy, klient, konwersacja z edytorem, VexAI.
Pięć kompaktowych KPI i filtry nad obszarem roboczym. Natywne panele można
zwijać; w węższym oknie asystent jest domyślnie zwinięty, dostępny przyciskiem.
Zakładka nadal znajduje się wewnątrz Allegro, z zachowaniem starego wejścia
przez szczegóły zamówienia. Nie przenosimy całej nawigacji aplikacji z mockupu.
Mobilny klient React nie jest częścią natywnej aplikacji Windows.

GUI rozdzielone na widok układu, komponenty paneli, prezentację listy/bąbelków
i kontroler odczytu. Dotychczasowy przypadek użycia, port i adapter API bez
zmian. Brak migracji SQLite, nowego agregatu Klienta i lokalnego CRM.

## Dane rzeczywiste i nieustalone

API public v1 dostarcza login, flagę przeczytania i datę ostatniej aktywności.
Temat/fragment są widoczne dopiero po pobraniu rozmowy; nie dodajemy GET
każdego wątku dla wypełnienia kart. Metadane podglądu tylko w RAM i czyszczone
przy odświeżeniu listy lub zmianie konta. Wyszukiwanie dotyczy loginu i już
pobranego podglądu bieżącej strony, a okres filtruje datę ostatniej aktywności.

Nie znamy liczby nieprzeczytanych wiadomości w pojedynczym wątku, statusów
obsługi, zamówień klienta, daty rozpoczęcia relacji, wartości klienta ani SLA.
Dlatego nie pokazujemy fikcyjnych liczników, trendów, powiązań lub analiz.
Rozmowy i nieodczytane liczymy wyłącznie dla pobranej strony. KPI oczekiwania,
rozwiązania 24h i czasu odpowiedzi pokazują brak danych. Kategorie obsługi,
powiązanie zamówienia, tagi i oznaczenie rozwiązania są nieaktywne, z wyjaśnieniem.

## Edytor i VexAI

Odpowiedź i notatka robocza są oddzielne dla każdego ID wątku i sesji.
Szkic jest tylko w pamięci, co opisuje stała etykieta. Zapis roboczy nie
wykonuje zapisu Allegro, pliku ani SQLite. Zamknięcie widoku lub zmiana konta
usuwa szkice, notatki i podglądy. Formatowanie podstawowe jest lokalne;
linki, pliki, szablony i wysyłka pozostają oznaczonymi elementami podglądu.
Nie interpretujemy HTML ze zdalnych wiadomości. Edytor przyjmuje zwykły
tekst podczas wklejania; własne formatowanie przechowuje wyłącznie w RAM.

VexAI to panel BETA bez backendu, wysyłania danych klienta, analizy lub
wygenerowanych sugestii. Brak modeli, RAG, embeddings, usług płatnych i
zewnętrznych źródeł pomocy. Nie przedstawiamy tekstów z mockupu jako analizy.

## Kontrola

Blokowanie sygnałów podczas przebudowy listy zapobiega przypadkowym GET
przy filtrowaniu/odświeżeniu. Istniejące generacje nadal odrzucają spóźnione
odpowiedzi. Timer przewijania jest dzieckiem widgetu i jest zatrzymywany
przy czyszczeniu, aby callback nie działał po zniszczeniu widoku.
Testy z danymi syntetycznymi; żadne konto lub przykładowe rozmowy nie są seedem.
