from dataclasses import replace

from tests.integration.test_wiadomosci_allegro import Czas, Transport, sesja, watek, wiadomosc
from vexlab.gui.wiadomosci_allegro import OknoWiadomosci
from vexlab.kanaly.wiadomosci_allegro import WiadomosciAllegroAPI
from vexlab.przypadki_uzycia.wiadomosci_allegro import OdczytajWiadomosciAllegro


def okno(qtbot, login=""):
    t = Transport(
        {"threads": [watek(), watek("thread-2", "drugi_testowy")], "offset": 0, "limit": 20}
    )
    uc = OdczytajWiadomosciAllegro(WiadomosciAllegroAPI(t), Czas())
    jobs, account = [], [sesja()]
    w = OknoWiadomosci(uc, lambda *a: jobs.append(a), lambda: account[0], login)
    qtbot.addWidget(w)
    w.show()
    return w, t, jobs, account


def zakoncz(jobs):
    fn, ok, error = jobs.pop(0)
    ok(fn())


def test_filtr_biezacej_strony_odczyt_plaintext_i_brak_zapisu(qtbot):
    dialog, t, jobs, _ = okno(qtbot, "rozmowca_testowy")
    w = dialog.panel
    zakoncz(jobs)
    assert w.lista.count() == 1 and not w._ma_wiecej
    assert "tylko wczytane rozmowy" in w.stan.text()
    t.payload = {"messages": [wiadomosc()], "offset": 0, "limit": 20}
    w.lista.setCurrentRow(0)
    zakoncz(jobs)
    assert "<b>bez HTML</b>" in w.tresc.toPlainText()
    assert "test.txt" in w.tresc.toPlainText() and w.tresc.isReadOnly()
    assert all(c[0] == "GET" for c in t.calls)
    w.filtr.clear()
    assert w.lista.count() == 2 and not w.tresc.toPlainText()
    w.parent().reject()
    assert not w.lista.count() and not w.filtr.text()


def test_spozniona_odpowiedz_poprzedniej_rozmowy_nie_nadpisuje_wybranej(qtbot):
    dialog, t, jobs, _ = okno(qtbot)
    w = dialog.panel
    zakoncz(jobs)
    w.lista.setCurrentRow(0)
    t.payload = {"messages": [wiadomosc()], "offset": 0, "limit": 20}
    fn, old_ok, old_error = jobs.pop(0)
    old = fn()
    w.lista.setCurrentRow(1)
    old_ok(old)
    old_error("HTTP", "stary blad")
    assert not w.tresc.toPlainText() and "stary blad" not in w.stan.text()
    t.payload = {
        "messages": [dict(wiadomosc(thread="thread-2"), text="Druga rozmowa")],
        "offset": 0,
        "limit": 20,
    }
    zakoncz(jobs)
    assert "Druga rozmowa" in w.tresc.toPlainText()


def test_zmiana_konta_czysci_i_odrzuca_spozniony_wynik(qtbot):
    dialog, _, jobs, account = okno(qtbot)
    w = dialog.panel
    fn, ok, error = jobs.pop(0)
    result = fn()
    account[0] = replace(account[0], konto=replace(account[0].konto, id="inne"))
    w._sprawdz_konto()
    ok(result)
    error("HTTP", "spozniony blad")
    assert not w.isVisible() and w._sesja is None
    assert w.lista.count() == 0 and not w.tresc.toPlainText() and not w.stan.text()


def test_zamkniecie_podczas_odczytu_i_blad_pozwalaja_ponowic(qtbot):
    dialog, _, jobs, _ = okno(qtbot)
    w = dialog.panel
    fn, ok, error = jobs.pop(0)
    error("LIMIT", "Limit Allegro")
    assert "Limit Allegro" in w.stan.text() and w.odswiez.isEnabled()
    w.odswiez.click()
    fn, ok, error = jobs.pop(0)
    result = fn()
    w.parent().reject()
    ok(result)
    assert not w.lista.count()


def test_doladowywanie_watkow_i_strony_wiadomosci_maja_osobne_offsety(qtbot):
    dialog, t, jobs, _ = okno(qtbot)
    w = dialog.panel
    t.payload["threads"] = [watek(f"thread-{i + 1}") for i in range(20)]
    zakoncz(jobs)
    assert w._ma_wiecej
    w._doladuj_liste()
    t.payload = {"threads": [watek("thread-21")], "offset": 20, "limit": 20}
    zakoncz(jobs)
    assert w.lista.count() == 21 and not w._ma_wiecej
    w.lista.setCurrentRow(0)
    t.payload = {
        "messages": [wiadomosc(f"message-{i}") for i in range(20)],
        "offset": 0,
        "limit": 20,
    }
    zakoncz(jobs)
    assert w.starsze.isEnabled()
    w.starsze.click()
    t.payload = {"messages": [], "offset": 20, "limit": 20}
    zakoncz(jobs)
    assert w.nowsze.isEnabled() and not w.starsze.isEnabled()
    assert w._offset_watkow() == 20


def test_blad_doladowania_zachowuje_liste_i_jawne_ponowienie(qtbot):
    dialog, t, jobs, _ = okno(qtbot)
    w = dialog.panel
    t.payload["threads"] = [watek(f"thread-{i + 1}") for i in range(20)]
    zakoncz(jobs)
    w._doladuj_liste()
    jobs.pop(0)[2]("HTTP", "Błąd testowy")
    assert w.ponow_liste.isVisible() and w._offset_watkow() == 0
    w.ponow_liste.click()
    t.payload = {"threads": [watek("thread-21")], "offset": 20, "limit": 20}
    zakoncz(jobs)
    w.lista.setCurrentRow(0)
    jobs.pop(0)[2]("HTTP", "Błąd rozmowy")
    assert w.odswiez_rozmowe.isEnabled()
    w.odswiez_rozmowe.click()
    t.payload = {"messages": [wiadomosc()], "offset": 0, "limit": 20}
    zakoncz(jobs)
    assert "Treść syntetyczna" in w.tresc.toPlainText()


def test_przycisk_zamowienia_otwiera_rozmowy_i_zmiana_konta_zamyka(qtbot):
    from tests.integration.test_zamowienia_allegro import API
    from vexlab.gui.zamowienia_allegro import StronaZamowien
    from vexlab.przypadki_uzycia.zamowienia_allegro import OdczytajZamowieniaAllegro

    jobs, account = [], [sesja()]
    messages = OdczytajWiadomosciAllegro(WiadomosciAllegroAPI(Transport({})), Czas())
    page = StronaZamowien(
        OdczytajZamowieniaAllegro(API(), Czas()),
        lambda *a: jobs.append(a),
        lambda: account[0],
        wiadomosci=messages,
    )
    qtbot.addWidget(page)
    assert not page.panel.napisz.isEnabled()
    page.pobierz_liste()
    zakoncz(jobs)
    page.tabela.selectRow(0)
    assert page.panel.napisz.isEnabled()
    page.panel.napisz.click()
    dialog = page.okno_wiadomosci
    assert dialog is not None and dialog.panel.filtr.text() == "kupujacy_testowy"
    account[0] = None
    page.polaczenie()
    assert page.okno_wiadomosci is None and dialog.panel._zamkniete


def test_kpi_dotycza_strony_a_filtr_nie_zmienia_zrodlowych_licznikow(qtbot):
    dialog, t, jobs, _ = okno(qtbot)
    w = dialog.panel
    assert all(card.liczba.text() == "—" for card in w.kpi.values())
    t.payload["threads"][1]["read"] = True
    zakoncz(jobs)
    assert w.kpi["rozmowy"].liczba.text() == "2"
    assert w.kpi["nieprzeczytane"].liczba.text() == "1"
    w.filtr.setText("brak")
    assert w.lista.count() == 0 and w.pusto.isVisible()
    assert w.kpi["rozmowy"].liczba.text() == "2"
    w.filtr.clear()
    w.lista.setCurrentRow(0)
    t.payload = {"messages": [wiadomosc()], "offset": 0, "limit": 20}
    zakoncz(jobs)
    assert "1 wiadomości" in w.strona_wiadomosci.text()
    dialog.reject()
    assert all(card.liczba.text() == "—" for card in w.kpi.values())
    assert not w.tresc._rows


def test_podglad_escapuje_html_i_blokuje_zasoby_oraz_zachowuje_tekst(qtbot):
    from PySide6.QtCore import QUrl

    from vexlab.gui.prezentacja_wiadomosci import STATUSY

    dialog, t, jobs, _ = okno(qtbot)
    w = dialog.panel
    zakoncz(jobs)
    w.lista.setCurrentRow(0)
    payload = '<img src="https://example.invalid/test"><script>test</script>'
    t.payload = {"messages": [dict(wiadomosc(), text=payload)], "offset": 0, "limit": 20}
    zakoncz(jobs)
    assert payload in w.tresc.toPlainText()
    assert STATUSY["DELIVERED"] in w.tresc.toPlainText()
    assert not w.tresc.openLinks() and not w.tresc.openExternalLinks()
    assert w.tresc.loadResource(2, QUrl("https://example.invalid/test")) is None
    assert len(t.calls) == 2 and all(c[0] == "GET" for c in t.calls)


def test_encje_html_sa_czytelne_w_tresci_temacie_podgladzie_i_wyszukiwaniu(qtbot):
    dialog, t, jobs, _ = okno(qtbot)
    w = dialog.panel
    zakoncz(jobs)
    w.lista.setCurrentRow(0)
    source = "kt&oacute;rego nie ma, kolor &oacute;w, &#322;&oacute;d&#378; &amp; sklep"
    row = dict(wiadomosc(), text=source, subject="Zam&oacute;wienie")
    t.payload = {"messages": [row], "offset": 0, "limit": 20}
    zakoncz(jobs)
    assert "którego nie ma, kolor ów, łódź & sklep" in w.tresc.toPlainText()
    assert w.tytul.text() == "Zamówienie"
    assert w._wiadomosci.pozycje[0].tekst == source
    assert w._podglady["thread-1"][0] == "Zamówienie"
    w.filtr.setText("którego")
    assert w.lista.count() == 1 and len(t.calls) == 2 and not jobs


def test_odkodowane_znaczniki_nie_staja_sie_html_i_dekodujemy_tylko_raz(qtbot):
    dialog, t, jobs, _ = okno(qtbot)
    w = dialog.panel
    zakoncz(jobs)
    w.lista.setCurrentRow(0)
    text = '&lt;img src="https://example.invalid/test"&gt; &amp;oacute;'
    t.payload = {"messages": [dict(wiadomosc(), text=text)], "offset": 0, "limit": 20}
    zakoncz(jobs)
    assert '<img src="https://example.invalid/test"> &oacute;' in w.tresc.toPlainText()
    assert not w.tresc.openLinks() and not w.tresc.openExternalLinks()
    assert len(t.calls) == 2


def test_automatyczne_odswiezanie_10_minut_z_zapisem_szkicu_i_konfiguracja(qtbot):
    dialog, t, jobs, account = okno(qtbot)
    w = dialog.panel
    zakoncz(jobs)
    assert w.auto_czat.isActive() and w.auto_czat.interval() == 600000
    w.lista.setCurrentRow(0)
    t.payload = {"messages": [wiadomosc()], "offset": 0, "limit": 20}
    zakoncz(jobs)
    w.edytor.odpowiedz.setPlainText("Robocza odpowiedź")
    w._automatycznie()
    w._automatycznie()
    assert len(jobs) == 1
    zakoncz(jobs)
    assert w.edytor.odpowiedz.toPlainText() == "Robocza odpowiedź"
    w.czestotliwosc.setCurrentIndex(w.czestotliwosc.findData(1))
    assert w.auto_czat.interval() == 60000
    w.czestotliwosc.setCurrentIndex(w.czestotliwosc.findData(60))
    assert w.auto_czat.interval() == 3600000
    dialog.hide()
    w._automatycznie()
    assert not jobs
    dialog.show()
    w.czestotliwosc.setCurrentIndex(w.czestotliwosc.findData(0))
    w._automatycznie()
    assert not jobs and not w.auto_czat.isActive()
    dialog.reject()
    assert not w.auto_czat.isActive()
