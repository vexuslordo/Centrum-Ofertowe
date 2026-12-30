# Odnowienie sesji bez unieważniania konfiguratora

Poprawka robocza po 0.103.16, po zgłoszeniu szybkiego komunikatu „Sesja nieaktualna”.
Dotychczas automatyczne odnowienie zapamiętanego połączenia korzystało z przywracania
logowania: ustawiano sesję na None i emitowano zmianę stanu. Konfigurator słusznie
reagował na brak konta, ale pozostawał trwale zablokowany także po odnowieniu tego
samego konta.

Zapamiętane połączenie jest teraz odnawiane w tle, od 120 sekund przed wygaśnięciem
przy wolnym panelu Allegro. Również spóźniony timer lub odrzucenie autoryzacji
panelu korzysta z tej ścieżki, jeśli istnieje zapamiętana sesja. Nie emituje się
chwilowego odłączenia ani nie przeprowadza Device Flow. Wykorzystywany jest
istniejący przypadek przywrócenia z rotacją refresh tokenu i kontrolą profilu.

Osobny sygnał odnowienia przekazuje poświadczenia konfiguratorowi. Zachowane
konto, środowisko i aplikacja/uprawnienia są warunkiem kontynuacji. Zmiana konta,
cofnięcie zgody i jawne rozłączenie nadal blokują operacje. Spóźniona odpowiedź
odnowienia po zmianie generacji nie przywraca połączenia.

Konfiguracja, plany i wyniki paczki nie są usuwane przy odnowieniu. Podczas pracy
konfiguratora nowy token czeka do zakończenia operacji; nie zmienia się poświadczeń
w jej środku ani nie ponawia POST/PATCH. Odczyty kolejnej operacji korzystają z
nowej sesji. Zakończenie operacji ze starym wygasłym tokenem może wymagać jawnego
ponowienia odczytu; zapisy o niepewnym wyniku nadal wymagają weryfikacji.

Przejściowy błąd sieci przed wygaśnięciem zachowuje ważną sesję i odracza następne
odnowienie o 60 s. Przy braku ważnego połączenia nadal wymagane jest ponowne
połączenie. Ręczne logowanie/zmiana uprawnień pozostają odrębnymi działaniami.
Bez migracji, nowych zależności i nowej paczki do osobnego polecenia.

Testy syntetyczne: odnowienie bez sygnału odłączenia, brak równoległych odnowień,
błąd sieci, spóźniony timer, odrzucenie innego konta i spóźnionej odpowiedzi,
odroczenie podmiany podczas pracy oraz rzeczywiste podłączenie sygnału w oknie
aplikacji. Bez zapytań lub zapisów na koncie użytkownika; natywny Windows poza
weryfikacją środowiska Linux.
