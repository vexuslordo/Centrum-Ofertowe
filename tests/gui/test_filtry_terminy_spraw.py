from datetime import UTC, datetime, timedelta

from tests.gui.test_sprawy_allegro import okno, zakoncz
from tests.integration.test_sprawy_allegro import issue

NOW = datetime(2026, 12, 3, 12, tzinfo=UTC)


def wczytaj(qtbot):
    dialog, transport, jobs, account = okno(qtbot)
    w = dialog.panel
    p = w.panel_spraw
    p.teraz = lambda: NOW
    w.filtry["reklamacje"].click()
    rows = [issue(i) for i in range(1, 5)]
    rows[0]["decisionDueDate"] = "2026-12-02T10:00:00Z"
    rows[1]["decisionDueDate"] = "2026-12-04T10:00:00Z"
    rows[2].pop("decisionDueDate")
    rows[3]["currentState"]["status"] = "CLAIM_ACCEPTED"
    rows = [rows[0], rows[2], rows[1], rows[3]]
    transport.payload = {"issues": rows}
    zakoncz(jobs)
    return dialog, w, p, transport, jobs, account, rows


def test_filtry_sortowanie_i_kpi_wczytanych_reklamacji_bez_dodatkowego_get(qtbot):
    dialog, w, p, t, jobs, _, _ = wczytaj(qtbot)
    before = list(t.calls)
    assert p.lista.count() == 4
    assert [
        w.kpi[k].liczba.text()
        for k in ("rozmowy", "nieprzeczytane", "oczekujace", "rozwiazane", "czas")
    ] == ["4", "3", "1", "1", "1"]
    assert w.kpi["oczekujace"].tytul.text() == "Po terminie Allegro"
    p.terminy.setCurrentIndex(p.terminy.findData("24h"))
    assert p.lista.count() == 1 and "24 godzinach" in p.lista.item(0).text()
    p.terminy.setCurrentIndex(0)
    p.sortowanie.setCurrentIndex(p.sortowanie.findData("termin"))
    assert [p.lista.item(i).data(256).id for i in range(4)] == [
        r.id for r in (p._rows[0], p._rows[2], p._rows[1], p._rows[3])
    ]
    p.status.setCurrentIndex(p.status.findData("CLAIM_ACCEPTED"))
    assert p.lista.count() == 1
    p.status.setCurrentIndex(0)
    w.filtr.setText("przyjęta")
    assert p.lista.count() == 1
    assert t.calls == before and not jobs
    w.filtry["wszystkie"].click()
    assert w.kpi["nieprzeczytane"].tytul.text() == "Nieodczytane rozmowy"
    assert w.kpi["rozwiazane"].tytul.text() == "Rozwiązane (24h)"
    assert w.kpi["oczekujace"].liczba.text() == "—"


def test_ukrycie_wybranej_sprawy_czysci_szczegoly_i_ignoruje_spozniony_odczyt(qtbot):
    dialog, w, p, t, jobs, account, rows = wczytaj(qtbot)
    p.lista.setCurrentRow(0)
    function, success, failure = jobs.pop(0)
    t.payload = rows[0]
    result = function()
    w.filtr.setText("nie istnieje")
    assert p._wybrana is None and not p.detale.toPlainText() and not p.chat.toPlainText()
    assert not p.odswiez.isEnabled() and not p.dalej.isEnabled()
    success(result)
    failure("HTTP", "Stary błąd")
    assert not p.detale.toPlainText() and "Stary błąd" not in p.info.text()
    assert not jobs


def test_odswiezenie_zachowuje_filtry_a_zmiana_konta_je_czysci(qtbot):
    dialog, w, p, t, jobs, account, rows = wczytaj(qtbot)
    p.status.setCurrentIndex(p.status.findData("CLAIM_SUBMITTED"))
    p.terminy.setCurrentIndex(p.terminy.findData("po_terminie"))
    p.sortowanie.setCurrentIndex(p.sortowanie.findData("termin"))
    w.filtr.setText("klient_testowy")
    p.odswiez_liste()
    assert len(jobs) == 1
    t.payload = {"issues": rows}
    zakoncz(jobs)
    assert p.status.currentData() == "CLAIM_SUBMITTED"
    assert p.terminy.currentData() == "po_terminie" and p.sortowanie.currentData() == "termin"
    assert p._fraza == "klient_testowy" and p.lista.count() == 1
    account[0] = None
    w.polaczenie()
    assert p.status.currentData() == "" and p.terminy.currentData() == ""
    assert not p._rows and not p.detale.toPlainText()
    assert all(w.kpi[k].liczba.text() == "—" for k in w.kpi)


def test_lokalny_zegar_zmienia_urgencje_bez_http(qtbot):
    dialog, w, p, t, jobs, account, rows = wczytaj(qtbot)
    p.terminy.setCurrentIndex(p.terminy.findData("24h"))
    before = list(t.calls)
    p.teraz = lambda: NOW + timedelta(days=2)
    p._odswiez_terminy()
    assert p.lista.count() == 0
    assert w.kpi["oczekujace"].liczba.text() == "2"
    assert w.kpi["rozwiazane"].liczba.text() == "0"
    assert t.calls == before and not jobs


def test_filtrowana_pusta_lista_pozwala_doladowac_dalsze_sprawy(qtbot):
    dialog, t, jobs, account = okno(qtbot)
    w = dialog.panel
    p = w.panel_spraw
    p.teraz = lambda: NOW
    w.filtry["reklamacje"].click()
    initial = [issue(i) for i in range(1, 21)]
    t.payload = {"issues": initial}
    zakoncz(jobs)
    w.filtr.setText("szukany klient")
    assert p.lista.count() == 0 and p.wiecej.isVisible()
    before = len(t.calls)
    p.wiecej.click()
    assert len(jobs) == 1 and not p.wiecej.isEnabled()
    next_row = issue(21)
    next_row["buyer"]["login"] = "szukany klient"
    t.payload = {"issues": [next_row]}
    zakoncz(jobs)
    assert len(p._rows) == 21 and p.lista.count() == 1
    assert p.lista.item(0).data(256).login == "szukany klient"
    assert len(t.calls) == before + 1 and not p.wiecej.isVisible()
    assert all(c[0] == "GET" for c in t.calls)


def test_nowoczesne_filtry_sa_takze_dla_zwrotow_i_dyskusji(qtbot):
    from tests.integration.test_sprawy_allegro import zwrot

    dialog, t, jobs, account = okno(qtbot)
    w = dialog.panel
    w.filtry["zwroty"].click()
    p = w.panel_spraw
    a, b = zwrot(1), zwrot(2)
    b["status"] = "DISPATCHED"
    t.payload = {"customerReturns": [a, b], "count": 2}
    zakoncz(jobs)
    before = len(t.calls)
    assert not p.terminy.isVisible() and p.sortowanie.findData("termin") == -1
    p.status.setCurrentIndex(p.status.findData("DISPATCHED"))
    assert p.lista.count() == 1 and len(t.calls) == before
    w.filtry["spory"].click()
    t.payload = {"issues": [issue(1, "DISPUTE"), issue(2, "DISPUTE", "DISPUTE_UNRESOLVED")]}
    zakoncz(jobs)
    p.status.setCurrentIndex(p.status.findData("DISPUTE_UNRESOLVED"))
    assert p.lista.count() == 1 and not p.terminy.isVisible()
    assert w.kpi["oczekujace"].tytul.text() == "Oczekujące odpowiedzi"


def test_zmieniony_status_po_odczycie_szczegolow_odswieza_liste_i_kpi(qtbot):
    dialog, w, p, t, jobs, account, rows = wczytaj(qtbot)
    p.status.setCurrentIndex(p.status.findData("CLAIM_SUBMITTED"))
    p.lista.setCurrentRow(0)
    changed = issue(1, status="CLAIM_ACCEPTED")
    t.payload = changed
    zakoncz(jobs)
    assert p.lista.count() == 2 and p._wybrana is None
    assert p._rows[0].status == "CLAIM_ACCEPTED"
    assert w.kpi["nieprzeczytane"].liczba.text() == "2"
    assert w.kpi["oczekujace"].liczba.text() == "0"
    assert not p.detale.toPlainText() and not p.chat.toPlainText() and not jobs


def test_widoczna_wybrana_sprawa_zachowuje_szczegoly_po_filtrowaniu(qtbot):
    dialog, w, p, t, jobs, account, rows = wczytaj(qtbot)
    p.lista.setCurrentRow(2)
    t.payload = rows[2]
    zakoncz(jobs)
    t.payload = {"chat": []}
    zakoncz(jobs)
    chosen, details, history = p._wybrana.id, p.detale.toPlainText(), p.chat.toPlainText()
    before = list(t.calls)
    p.terminy.setCurrentIndex(p.terminy.findData("24h"))
    assert p.lista.count() == 1 and p.lista.currentRow() == 0
    assert p._wybrana.id == chosen
    assert p.detale.toPlainText() == details and p.chat.toPlainText() == history
    assert t.calls == before and not jobs


def test_brak_odczytu_lub_blad_uprawnien_nie_udaje_zerowych_kpi(qtbot):
    dialog, transport, jobs, account = okno(qtbot)
    w = dialog.panel
    w.filtry["reklamacje"].click()
    assert all(w.kpi[key].liczba.text() == "—" for key in w.kpi)
    function, success, failure = jobs.pop(0)
    failure("UPRAWNIENIA", "Odnów zgodę na odczyt spraw")
    assert all(w.kpi[key].liczba.text() == "—" for key in w.kpi)
    assert w.panel_spraw.ponow.isVisible() and "Odnów zgodę" in w.panel_spraw.info.text()
