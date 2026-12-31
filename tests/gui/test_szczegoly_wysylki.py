import pytest
from PySide6.QtWidgets import QApplication, QDialog, QWidget

from tests.gui import test_osadzone_przygotowanie as przygotowanie
from tests.gui.test_nowe_szkice_allegro import panel
from vexlab.gui.szczegoly_wysylki import SzczegolyWysylki
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia

osadzone = przygotowanie.osadzone


@pytest.fixture
def details(qtbot):
    root = QWidget()
    qtbot.addWidget(root)
    results = (
        WynikTworzenia("SKU-A", "Utworzono szkic", "Zapisano", "100"),
        WynikTworzenia(
            "SKU-B",
            "Wymaga sprawdzenia",
            "Nazwa produktu: wysłano TEST; odczytano INNY",
            "101",
            True,
        ),
        WynikTworzenia("SKU-C", "Wynik nieznany", "Brak odpowiedzi"),
        WynikTworzenia("SKU-D", "Odrzucono", "Niepoprawny EAN", "nieprawidłowy"),
    )
    jumps, retries = [], []
    d = SzczegolyWysylki(
        root, results, "Test · Allegro Sandbox", jumps.append, retries.append, True
    )
    d._root_test = root
    d.show()
    return d, jumps, retries


def test_wyszukiwanie_i_kopiowanie_korzysta_wylacznie_z_widocznego_zaznaczenia(details):
    d, jumps, retries = details
    d.filtr.setCurrentIndex(2)  # Szerszy widok uwag obejmuje także odrzucenia.
    assert d.widoczne == [1, 2, 3] and d.wybrane() == (1,)
    d.szukaj.setText("101")
    assert d.widoczne == [1] and d.tabela.item(0, 1).text() == "101"
    d.kopiuj_id.click()
    assert QApplication.clipboard().text() == "101"
    d.kopiuj.click()
    text = QApplication.clipboard().text()
    assert "SKU-B" in text and "Konto: Test · Allegro Sandbox" in text
    assert "wysłano TEST; odczytano INNY" in text and "SKU-A" not in text
    d.szukaj.setText("eAn")
    assert d.widoczne == [3] and not d.kopiuj_id.isEnabled()
    d.szukaj.setText("nie istnieje")
    assert not d.wybrane() and not d.szczegoly.toPlainText()
    assert not any(b.isEnabled() for b in (d.kopiuj, d.kopiuj_id, d.przejdz, d.ponow, d.zaznacz))
    QApplication.clipboard().setText("bez zmian")
    d._kopiuj()
    d._kopiuj_id()
    assert QApplication.clipboard().text() == "bez zmian"
    assert not jumps and not retries


def test_wiele_id_i_szczegoly_nie_zawieraja_ukrytych_ofert(details):
    d, jumps, retries = details
    d.filtr.setCurrentIndex(2)
    d.zaznacz.click()
    assert d.wybrane() == (1, 2, 3) and not d.przejdz.isEnabled()
    d.kopiuj_id.click()
    assert QApplication.clipboard().text() == "101" and "2" in d.informacja.text()
    d.kopiuj.click()
    text = QApplication.clipboard().text()
    assert all(sku in text for sku in ("SKU-B", "SKU-C", "SKU-D"))
    assert "SKU-A" not in text
    d.filtr.setCurrentIndex(1)
    assert d.wybrane() == (1, 2, 3)
    d.zaznacz.click()
    d.kopiuj_id.click()
    assert QApplication.clipboard().text() == "100\n101"
    assert not jumps and not retries


def test_nawigacja_uzywa_indeksu_a_nie_pierwszego_rownego_wyniku(qtbot):
    root = QWidget()
    qtbot.addWidget(root)
    same = WynikTworzenia("SKU", "Wymaga sprawdzenia", "Opis", "123", True)
    jumps = []
    d = SzczegolyWysylki(root, (same, same), "Test", jumps.append, lambda _: None, False)
    d._root_test = root
    d.show()
    d.tabela.selectRow(1)
    d.przejdz.click()
    assert jumps == [1] and not d.ponow.isEnabled()


def test_przejscie_z_raportu_po_filtrowaniu_wskazuje_wlasciwy_wiersz(
    qtbot, nowe_szkice_fixture, monkeypatch
):
    from dataclasses import replace

    offer = nowe_szkice_fixture[4]
    w, jobs = panel(qtbot, nowe_szkice_fixture, (offer, replace(offer, sku="DRUGI")))
    w.wyniki = (
        WynikTworzenia(offer.sku, "Utworzono szkic", "Zapisano", "100"),
        WynikTworzenia("DRUGI", "Wymaga sprawdzenia", "Porównaj opis", "101", True),
    )
    w._pokaz_wyniki()
    w.tabela.selectRow(0)

    def click(d):
        assert isinstance(d, SzczegolyWysylki)
        d.szukaj.setText("101")
        d.przejdz.click()
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", click)
    before = len(jobs)
    w.pokaz_szczegoly()
    assert w.tabela.currentRow() == 1 and w.wybrane() == (1,)
    assert len(jobs) == before


def test_przejscie_odslania_wiersz_w_osadzonym_centrum(osadzone, monkeypatch):
    page, d, _, jobs, offers = osadzone
    d.wyniki = (
        WynikTworzenia(offers[0].sku, "Utworzono szkic", "Zapisano", "100"),
        WynikTworzenia(offers[1].sku, "Wymaga sprawdzenia", "Opis", "101", True),
    )
    d._pokaz_wyniki()
    page.centrum.odswiez(wymus=True)
    page.centrum.szukaj.setText("brak dopasowania")
    page.centrum._filtr("gotowe")
    d.filtr.setCurrentIndex(1)
    assert d.tabela.isRowHidden(1)

    def click(report):
        report.szukaj.setText("101")
        report.przejdz.click()
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", click)
    before = len(jobs)
    d.pokaz_szczegoly()
    assert d.tabela.currentRow() == 1 and not d.tabela.isRowHidden(1)
    assert d.wybrane() == (1,) and d.filtr.currentIndex() == 0
    assert page.centrum.szukaj.text() == "" and page.centrum.filtr == "wszystkie"
    assert len(jobs) == before


def test_enter_w_wyszukiwarce_nie_kopiuje_i_nie_uruchamia_akcji(details, qtbot):
    from PySide6.QtCore import Qt

    d, jumps, retries = details
    QApplication.clipboard().setText("bez zmian")
    d.szukaj.setText("101")
    checks = []
    d._sprawdz = checks.append
    d.do_sprawdzenia = frozenset({1})
    d._wybor()
    assert d.sprawdz.isEnabled()
    d.szukaj.setFocus()
    qtbot.keyClick(d.szukaj, Qt.Key.Key_Return)
    assert d.isVisible() and d.widoczne == [1]
    assert QApplication.clipboard().text() == "bez zmian"
    assert not jumps and not retries and not checks


def test_sprawdz_zaznaczone_ma_odrebny_zakres_i_nie_jest_kontrola_blokad(details):
    d, jumps, retries = details
    checks = []
    d._sprawdz = checks.append
    d.do_sprawdzenia = frozenset({1})
    d._wybor()
    assert d.sprawdz.isEnabled() and "(1)" in d.sprawdz.text()
    d.zaznacz.click()
    assert not d.sprawdz.isEnabled()
    d.szukaj.setText("101")
    assert d.sprawdz.isEnabled()
    d.sprawdz.click()
    assert checks == [(1,)] and not jumps and not retries


def test_odczyt_raportu_dotyczy_tylko_zaznaczonych_i_nie_zmienia_glownego_wyboru(
    qtbot, seria_szkicow_fixture, monkeypatch
):
    from dataclasses import replace

    from tests.gui.test_nowe_szkice_allegro import wykonaj

    service, api, repo, request, _ = seria_szkicow_fixture
    offers = tuple(p.oferta for p in request.plany)
    w, jobs = panel(
        qtbot, (service, api, repo, request.sesja, offers[0], request.plany[0].ustawienia), offers
    )
    w.przygotuj()
    wykonaj(jobs)
    results = tuple(service.utworz(w.sesja, p, lambda: False) for p in w.plany)
    w.wyniki = (
        *results[:2],
        replace(
            results[2], stan="Wymaga sprawdzenia", komunikat="Sprawdź dane", odczytany_szkic=True
        ),
    )
    w._pokaz_wyniki()
    w.tabela.selectRow(0)
    before = w.wyniki
    api.calls.clear()
    monkeypatch.setattr(w, "wyslij", lambda *a: pytest.fail("Nie wywołuj wspólnej wysyłki"))

    def click(report):
        report.szukaj.setText(offers[2].sku)
        assert report.wybrane() == (2,) and report.sprawdz.isEnabled()
        report.sprawdz.click()
        return QDialog.DialogCode.Accepted

    monkeypatch.setattr(QDialog, "exec", click)
    w.pokaz_szczegoly()
    assert w.trwa and w.pasek.maximum() == 1 and w.pasek.value() == 0
    wykonaj(jobs)
    assert api.calls == ["GET"] and w.wybrane() == (0,)
    assert w.wyniki[0] is before[0] and w.wyniki[1] is before[1]
    assert w.wyniki[2].stan == "Utworzono szkic"
    assert "Sprawdzono 1 z 1" in w.podsumowanie.text()


def test_odczyt_raportu_nie_uruchamia_presta_i_nie_zmienia_wyboru_kanalow(
    qtbot, nowe_szkice_fixture, monkeypatch
):
    from tests.gui import test_kanaly_przygotowania as kanaly

    w, c, presta, _, jobs = kanaly.panel(qtbot, nowe_szkice_fixture)
    service, api = nowe_szkice_fixture[:2]
    w.wyniki = (service.utworz(w.sesja, w.plany[0], lambda: False),)
    w._pokaz_wyniki()
    c.allegro.setChecked(False)
    c.presta.setChecked(True)
    api.calls.clear()
    monkeypatch.setattr(c, "wyslij", lambda *a: pytest.fail("Nie odczytuj PrestaShop"))
    monkeypatch.setattr(w, "wyslij", lambda *a: pytest.fail("Nie zmieniaj trasy wysyłki"))
    w.sprawdz_z_raportu((0,))
    kanaly.wykonaj(jobs)
    assert api.calls == ["GET"] and not presta.calls
    assert c.presta.isChecked() and not c.allegro.isChecked()


def test_anulowanie_lub_zmiana_sesji_zachowuje_stare_wyniki(qtbot, nowe_szkice_fixture):
    from tests.gui.test_nowe_szkice_allegro import wykonaj

    w, jobs = panel(qtbot, nowe_szkice_fixture)
    service, api = nowe_szkice_fixture[:2]
    w.przygotuj()
    wykonaj(jobs)
    w.wyniki = (service.utworz(w.sesja, w.plany[0], lambda: False),)
    before = w.wyniki
    api.calls.clear()
    w.sprawdz_z_raportu((0,))
    w._zatrzymaj()
    wykonaj(jobs)
    assert w.wyniki == before and not api.calls and "Sprawdzono 0 z 1" in w.podsumowanie.text()
    w.sprawdz_z_raportu((0,))
    f, ok, _ = jobs[-1]
    report = f()
    before = w.wyniki
    w.zmiana_sesji()
    ok(report)
    assert w.wyniki is before and "Nie zastosowano" in w.info.text()


def test_brak_planu_nie_wlacza_odczytu_calej_paczki(qtbot, nowe_szkice_fixture, monkeypatch):
    w, jobs = panel(qtbot, nowe_szkice_fixture)
    w.wyniki = (WynikTworzenia(w.oferty[0].sku, "Wymaga sprawdzenia", "Nie sprawdzono", "123"),)

    def check(report):
        assert not report.sprawdz.isEnabled()
        report._sprawdz_wybrane()
        return QDialog.DialogCode.Rejected

    monkeypatch.setattr(QDialog, "exec", check)
    w.pokaz_szczegoly()
    w.sprawdz_z_raportu(())
    w.sprawdz_z_raportu((0,))
    assert not jobs and not w.trwa


def test_odczyt_w_osadzonym_widoku_uzywa_jednego_paska_i_liczy_tylko_wybor(osadzone):
    from dataclasses import replace

    from PySide6.QtWidgets import QProgressBar

    from tests.gui.test_nowe_szkice_allegro import wykonaj

    page, d, api, jobs, offers = osadzone
    d.przygotuj()
    wykonaj(jobs)
    created = d.serwis.utworz(d.sesja, d.plany[0], lambda: False)
    d.wyniki = (
        replace(created, stan="Wymaga sprawdzenia", odczytany_szkic=True),
        WynikTworzenia(offers[1].sku, "Do poprawy", "Błędny EAN"),
    )
    d._pokaz_wyniki()
    page.centrum.odswiez(wymus=True)
    previous = d.wyniki
    api.calls.clear()
    d.sprawdz_z_raportu((0,))
    assert d.trwa and "0 / 1" in page.centrum.uklad.licznik.text()
    assert sum(bar.isVisible() for bar in page.findChildren(QProgressBar)) == 1
    wykonaj(jobs)
    assert d.wyniki[1] is previous[1] and d.wyniki[0].stan == "Utworzono szkic"
    assert api.calls == ["GET"]


def test_raport_otwiera_poprawke_vat_bez_ponawiania_zapisu(qtbot):
    root = QWidget()
    qtbot.addWidget(root)
    calls = []
    d = SzczegolyWysylki(
        root,
        (WynikTworzenia("SKU", "Do poprawy", "Wybierz rodzaj sprzedaży z listy Allegro."),),
        "Test",
        lambda row: None,
        lambda rows: None,
        False,
        popraw=lambda row, action: calls.append((row, action)),
    )
    qtbot.addWidget(d)
    assert d.popraw.isEnabled()
    assert d.popraw.text() == "Uzupełnij rodzaj sprzedaży…"
    assert "VAT według krajów" in d.szczegoly.toPlainText()
    d.popraw.click()
    assert calls == [(0, "vat")]
    assert d.result() == QDialog.DialogCode.Accepted


def test_raport_nie_proponuje_edycji_niepewnego_wyniku(qtbot):
    root = QWidget()
    qtbot.addWidget(root)
    d = SzczegolyWysylki(
        root,
        (WynikTworzenia("SKU", "Wynik nieznany", "Wybierz rodzaj sprzedaży", "123"),),
        "Test",
        lambda row: None,
        lambda rows: None,
        False,
        popraw=lambda row, action: pytest.fail("Nie wolno edytować niepewnego wyniku"),
    )
    qtbot.addWidget(d)
    assert not d.popraw.isEnabled()
    d._popraw_wiersz()
