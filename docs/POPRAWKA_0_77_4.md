# 0.77.4 — jeden pasek postępu

Na polecenie właściciela stopka Nowych ofert ma jeden widoczny pasek.
Ten sam element pokazuje gotowość w spoczynku oraz liczbowy postęp
aktualnego etapu podczas operacji. Nie przełączamy widoczności między
dwoma paskami. Natywne zadanie nadal przekazuje postęp przez dotychczasowy
widget i sygnały, ale jego show() odbywa się w ukrytym kontenerze.
Kontener jest zwalniany po zakończeniu osadzenia, po odłączeniu widgetu.

Zachowane licznik, procent, etapy oraz obsługa błędu, zakończenia i zatrzymania.
Bez zmian API, walidacji, wysyłki, danych i workflow.
Weryfikacja: istniejący test postępu rozszerzony o jeden widoczny pasek
przed, podczas i po zakończeniu; regresje osadzenia i przygotowania GUI,
kontrole statyczne i renderowanie obu motywów.
