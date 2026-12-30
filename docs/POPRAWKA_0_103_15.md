# VexLab 0.103.15 — zbiorcze usprawnienia Allegro

Wydanie na polecenie „przygotuj paczkę”. Obejmuje zmiany od 0.103.14:

- kontrolę danych i zdjęć przed wysyłką, wyniki na żywo oraz poprawianie i ponawianie odrzuconych pozycji;
- zapis konfiguracji do wznowienia po ponownym wczytaniu tej samej paczki, bez przywracania gotowości do zapisu;
- ograniczony cache odczytów i świeżą walidację przed zapisem;
- małą partię próbną i osobną kontynuację pozostałych pozycji;
- grupowanie parametrów według kategorii i trybu, opcję uzupełniania wyłącznie pustych pól;
- przygotowanie przez maksymalnie trzy równoległe odczyty, bez równoległych zapisów;
- propozycję aktualizacji istniejących własnych ofert: odmowa pozostawia ofertę bez zmian,
  zgoda otwiera istniejący edytor z wyborem pól, podglądem i odrębnym zatwierdzeniem.

Zachowane ID i status publikacji aktualizowanych ofert. Paczka bez zdjęć zachowuje
obecną galerię. Niepewne zapisy wymagają sprawdzenia wyniku i nie są automatycznie
ponawiane. Wykrycie produktu w katalogu Allegro nadal korzysta z istniejącego dopasowania.
Bez migracji bazy i nowych zależności. ZIP źródłowy z dotychczasowym launcherem Windows;
nie jest instalatorem. Testy korzystają z danych syntetycznych, bez rzeczywistych zapisów
na koncie Allegro. Natywnego uruchomienia Windows nie zweryfikowano w środowisku Linux.

Szczegóły: USPRAWNIENIA_WYSYLKI_ROBOCZE.md, WZNOWIENIE_PACZKI.md,
MALA_PARTIA_ALLEGRO.md, PARAMETRY_MIESZANEJ_PACZKI.md, ROWNOLEGLE_ODCZYTY.md,
AKTUALIZACJA_OFERT_Z_PACZKI.md.
