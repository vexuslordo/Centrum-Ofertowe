# Ustawienia ofert — spójne formularze (10.12.2026)

Na polecenie właściciela okna VAT według krajów, przelicznika cen, produktu z katalogu, rabatów i edycji zbiorczej otrzymują wspólną prezentację zgodną z GPSR i parametrami. Zachowane są istniejące pola, operacje, zakresy, walidacja, odczyty i zatwierdzenia. Przypisz GPSR/Ustaw VAT/Masowe parametry nadal otwierają te same formularze co ich odpowiedniki w Ustawieniach Allegro. Opcje dotąd niewdrożone pozostają nieaktywne. Automatyczny dobór i Dane do publikacji pozostają przełącznikami.

Wspólny komponent GUI daje nagłówek, zakres, karty, lokalne ikony Lucide i Inter, nawigację oraz dolne akcje poza obszarem treści. Okno dobiera rozmiar do dostępnego ekranu. Dwie kolumny i mniejsze odstępy na niższym ekranie pozwalają pokazać formularz bez przewijania. Panel boczny ustępuje miejsca polom na mniejszych ekranach. Długie listy podglądu zachowują własne przewijanie; nie obcinamy rekordów ani pól, aby ukryć przepełnienie. Przy nietypowo małym oknie awaryjne przewijanie zachowuje dostęp do treści.

VAT i rynki przelicznika mają flagi z istniejących lokalnych SVG. Nazwy, kody i waluty pozostają tekstem, flaga nie zastępuje etykiety. Brak nowej zależności lub odczytów sieciowych do flag.

Weryfikacja obejmuje rzeczywiste formularze w jasnym/ciemnym motywie, przestrzenie robocze 1326×680, 1496×776, 1380×860 odpowiadające monitorom 1366×768, 1536×864 i 1920×1080 z miejscem na systemowe belki. Sprawdzane są brak przewijania formularza, widoczność stopki, cztery kraje VAT i brak zmiany danych po anulowaniu wyboru produktu. Testy dotychczasowych akcji pozostają bez zmian. Natywny Windows/DPI wymagają osobnego sprawdzenia; pomiar Qt offscreen nie jest odbiorem Windows.

Schematy SQLite, model domenowy, publikacja Allegro oraz wersja paczki bez zmian. Zmiany robocze, bez tworzenia i publikacji nowej paczki.
