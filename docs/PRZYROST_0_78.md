# 0.78 — linie tabel i weryfikacja istniejących szkiców

## Tabele

Na polecenie właściciela wszystkie standardowe tabele otrzymały delikatne
pionowe separatory kolumn oraz linię pod nagłówkiem. Wspólny kolor ma
wariant ciemny i jasny. Warstwa pionowych linii jest niezależna od delegatów,
więc działa też przy niestandardowym rysowaniu produktów. Podąża za
szerokością, kolejnością, ukrywaniem kolumn i przewijaniem poziomym.
Nie przechwytuje myszy ani fokusu. Nie dodaje poziomej siatki wierszy.
Listy kart z ukrytym nagłówkiem zachowują wygląd listy.

## Wysłany szkic a zgodność danych

Istnienie szkicu i zgodność jego treści są oddzielnymi informacjami.
Jeśli zarejestrowana odpowiedź 201/ukończona 202 oraz GET potwierdzają
właściwe ID, konto, SKU i INACTIVE, a kontrola treści wykazuje różnicę,
GUI pokazuje „Szkic · sprawdź dane”. Komunikat wskazuje różniące się
pola, jeżeli można je ustalić, albo zakres dalszego porównania.
Nie opisuje takiego odczytu jako nieznanego wyniku utworzenia.
Status nadal wymaga sprawdzenia i nie uprawnia do ponownego POST.

Dodatkowe metadane zdjęcia w odpowiedzi i białe znaki na zewnętrznych
brzegach HTML opisu nie muszą oznaczać zmiany danych. Dla takich różnic
kandydat odczytu odtwarza opis z niezmienionego planu i odczytanych adresów
zdjęć. Najpierw porównuje typy, kolejność sekcji/elementów, tekst i adresy,
a następnie musi odtworzyć dokładny historyczny odcisk całego żądania.
Odciski rejestru nie są przepisywane. Rzeczywista zmiana zdjęcia, tekstu,
ceny, ilości, ID, SKU lub stanu nie jest w ten sposób akceptowana.
Brak możliwości takiego odtworzenia zachowuje dotychczasową blokadę.

Dla już wysłanych ofert wybierz **Sprawdź wyniki wysyłki**. Jest to odczyt,
bez tworzenia nowych ofert. Nie wykonano diagnozy na rzeczywistym koncie
właściciela; obsługę równoważnego formatu sprawdzono na testowych odpowiedziach.

## Zakres i kontrole

Wybór zakresu zamówień Dashboardu pozostaje bez zmian zgodnie z wycofaniem
tego polecenia przez właściciela. Bez migracji i zmiany endpointów API.
Jedyny pasek postępu, kolory skrótów, kwadraciki oraz końcowa walidacja
z poprzednich poprawek pozostają zachowane.

Kontrole statyczne, granice warstw i pełne testy z osobnymi procesami GUI;
regresje odcisku, blokady ponowienia, błędnego ID/SKU/stanu oraz linii tabel.
Renderowanie Qt w obu motywach. Bez rzeczywistych zapisów kanałów.
Windows/DPI pozostaje do ręcznego odbioru.
