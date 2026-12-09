from dataclasses import replace

from PySide6.QtCore import Qt

from tests.gui.test_sprawy_allegro import zakoncz
from tests.integration.test_powiazania_rozmow import serwis
from tests.integration.test_wiadomosci_allegro import Czas, Transport, watek
from vexlab.gui.wiadomosci_allegro import OknoWiadomosci
from vexlab.kanaly.wiadomosci_allegro import WiadomosciAllegroAPI
from vexlab.przypadki_uzycia.wiadomosci_allegro import OdczytajWiadomosciAllegro


def okno(qtbot, tmp_path):
    uc, api, repo, s, w = serwis(tmp_path)
    t = Transport({"threads": [watek(login=w.login)], "offset": 0, "limit": 20})
    msg = OdczytajWiadomosciAllegro(WiadomosciAllegroAPI(t), Czas())
    jobs, account = [], [s]
    dialog = OknoWiadomosci(msg, lambda *a: jobs.append(a), lambda: account[0], "", powiazania=uc)
    qtbot.addWidget(dialog)
    dialog.show()
    zakoncz(jobs)
    p = dialog.panel
    p.lista.setCurrentRow(0)
    # Lokalny odczyt powiązań i niezależny odczyt rozmowy.
    zakoncz(jobs)
    t.payload = {"messages": [], "offset": 0, "limit": 20}
    zakoncz(jobs)
    while jobs:
        zakoncz(jobs)
    return dialog, p, uc, api, repo, jobs, account


def test_wybor_potwierdzenie_trwalosc_podglad_i_odlaczenie(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    assert p.klient.powiaz_przycisk.isEnabled()
    p.klient.powiaz_przycisk.click()
    d = p.okno_powiazania
    zakoncz(jobs)
    assert d.lista.count() == 1 and api.row.pozycje[0].nazwa in d.lista.item(0).text()
    d.lista.setCurrentRow(0)
    d.ident.setFocus()
    qtbot.keyClick(d.ident, Qt.Key.Key_Return)
    zakoncz(jobs)
    zakoncz(jobs)
    assert "Powiązano" in p.stan.text()
    assert p.klient.karta_zamowienia.isVisible()
    assert api.row.pozycje[0].nazwa in p.klient.karta_zamowienia.produkty.text()
    assert not jobs  # Odczyt kontrolny z przypisania służy od razu do karty.
    assert p.klient.powiazane_lista.currentData() == api.row.id
    assert p.klient.podglad_zamowienia.isEnabled()
    p.klient.podglad_zamowienia.click()
    zakoncz(jobs)
    assert p.klient.podglad_zamowienia.isEnabled()
    dialog.close()
    dialog2, p2, uc2, api2, repo2, jobs2, account2 = okno(qtbot, tmp_path)
    assert p2.klient.powiazane_lista.currentData() == api2.row.id
    assert p2.klient.karta_zamowienia.isVisible()
    assert api2.row.kwota == p2.klient.karta_zamowienia.kwota.text()
    p2.klient.odlacz_zamowienie.click()
    zakoncz(jobs2)
    zakoncz(jobs2)
    assert p2.klient.powiazane_lista.count() == 0
    assert "Odłączono" in p2.stan.text()
    assert not p2.klient.karta_zamowienia.isVisible()


def test_zmiana_sesji_odrzuca_spoznione_listy_i_nie_wysyla_zapisu(qtbot, tmp_path):
    dialog, p, uc, api, repo, jobs, account = okno(qtbot, tmp_path)
    p.klient.powiaz_przycisk.click()
    d = p.okno_powiazania
    fn, ok, error = jobs.pop(0)
    value = fn()
    account[0] = replace(account[0], token="nowa-sesja")
    ok(value)
    error("HTTP", "stara odpowiedź")
    assert d.lista.count() == 0 and "stara odpowiedź" not in d.info.text()
    d.ident.setText(api.row.id)
    d.powiaz()
    assert not jobs and not repo.plik.exists()
