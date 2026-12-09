import pytest
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QFileDialog, QMessageBox

from vexlab.adaptery.cenniki_sqlite import CennikiSQLite
from vexlab.adaptery.czytnik_importu import CzytnikTabel
from vexlab.adaptery.eksport_csv import EksportCSV
from vexlab.adaptery.preferencje import PreferencjeQt
from vexlab.gui.okno import OknoVexLab
from vexlab.przypadki_uzycia.cenniki import BibliotekaCennikow
from vexlab.przypadki_uzycia.eksport import EksportujKatalog
from vexlab.przypadki_uzycia.importowanie import ImportujProdukty
from vexlab.przypadki_uzycia.katalog import KatalogProduktow
from vexlab.przypadki_uzycia.powloka import Motyw, PowlokaAplikacji
from vexlab.przypadki_uzycia.producenci import RejestrProducentow


@pytest.fixture
def okno(qtbot, tmp_path):
    repo = CennikiSQLite(tmp_path / "k.sqlite3")
    importer = ImportujProdukty(CzytnikTabel(), repo, repo)
    w = OknoVexLab(
        PowlokaAplikacji(
            PreferencjeQt(QSettings(str(tmp_path / "prefs.ini"), QSettings.Format.IniFormat)),
            "test",
            "test",
        ),
        KatalogProduktow(repo, repo),
        RejestrProducentow(repo),
        EksportujKatalog(EksportCSV()),
        importer,
        cenniki=BibliotekaCennikow(repo, importer),
    )
    qtbot.addWidget(w, before_close_func=lambda w: qtbot.waitUntil(lambda: not w._zadania))
    w.show()
    qtbot.waitUntil(lambda: w._katalog_wczytany and not w._zadania)
    yield w
    qtbot.waitUntil(lambda: not w._zadania)
    w.close()


def czekaj(qtbot, w):
    qtbot.waitUntil(lambda: not w._zadania and not w.strona_importu._trwa)


def wczytaj(qtbot, w, tmp_path, monkeypatch):
    w.przejdz("Cenniki")
    czekaj(qtbot, w)
    s = w.strona_cennikow
    s.nowy()
    czekaj(qtbot, w)
    plik = tmp_path / "cennik.csv"
    plik.write_text("SKU;Nazwa\nA;Pierwszy\nB;Drugi\n", encoding="utf-8")
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **kw: (str(plik), ""))
    i = w.strona_importu
    i.wybierz_plik()
    czekaj(qtbot, w)
    i.kol_nazwa.setCurrentIndex(i.kol_nazwa.findData(1))
    i.kol_sku.setCurrentIndex(i.kol_sku.findData(0))
    i.podglad.click()
    czekaj(qtbot, w)
    assert s.zapisz.isEnabled() and not i.zapisz.isVisible()
    s.nazwa.setText("Cennik testowy")
    s.rok.setValue(2025)
    s.zapisz.click()
    czekaj(qtbot, w)
    return s


def test_cennik_z_rokiem_wybor_dodanie_usuwanie_bez_produktow(qtbot, okno, tmp_path, monkeypatch):
    s = wczytaj(qtbot, okno, tmp_path, monkeypatch)
    assert s.stos.currentWidget() is s.biblioteka
    assert s.tabela.item(0, 2).text() == "2025"
    assert okno.katalog.wyszukaj() == []
    assert len(okno._przyciski_produktow) == 4
    assert not any("Importuj" in a.text() for a in okno.menu_kontekstowe_produktow.actions())
    s.tabela.selectRow(0)
    s.otworz()
    czekaj(qtbot, okno)
    qtbot.waitUntil(lambda: s.wiersze.isEnabled())
    s.wiersze.selectRow(1)
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **kw: QMessageBox.StandardButton.Yes)
    s.dodaj()
    czekaj(qtbot, okno)
    assert [p.sku for p in okno.katalog.wyszukaj()] == ["B"]
    assert "Dodano: 1" in s.raport.text()
    s.wroc()
    czekaj(qtbot, okno)
    s.tabela.selectAll()
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **kw: QMessageBox.StandardButton.No)
    s.usun()
    assert s.tabela.rowCount() == 1
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **kw: QMessageBox.StandardButton.Yes)
    s.usun()
    czekaj(qtbot, okno)
    assert s.tabela.rowCount() == 0 and len(okno.katalog.wyszukaj()) == 1


@pytest.mark.parametrize("motyw", [Motyw.CIEMNY, Motyw.JASNY])
def test_filtr_wybor_i_korekty_w_obu_motywach(qtbot, okno, tmp_path, monkeypatch, motyw):
    s = wczytaj(qtbot, okno, tmp_path, monkeypatch)
    okno.wybor_motywu.setCurrentIndex(okno.wybor_motywu.findData(motyw))
    s.szukaj.setText("nieznany")
    assert s.tabela.rowCount() == 0
    s.szukaj.clear()
    s.tabela.selectRow(0)
    s.otworz()
    czekaj(qtbot, okno)
    s.filtr.setText("Pierwszy")
    qtbot.waitUntil(lambda: s.wiersze.isEnabled())
    assert s.wiersze.rowCount() == 1
    s.wroc()
    czekaj(qtbot, okno)
    okno.pokaz_korekty()
    czekaj(qtbot, okno)
    assert s.stos.currentWidget() is s.kreator and okno.strona_importu.tabs.currentIndex() == 1


def test_duza_lista_filtr_uniewaznia_stare_partie_i_menu_z_klawiatury(qtbot, okno, monkeypatch):
    from uuid import uuid4

    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QMenu

    from vexlab.przypadki_uzycia.importowanie import PozycjaImportu
    from vexlab.przypadki_uzycia.katalog import DaneProduktu

    s = okno.strona_cennikow
    okno.przejdz("Cenniki")
    czekaj(qtbot, okno)

    rows = tuple(
        PozycjaImportu(
            uuid4(), uuid4(), "test.csv", "A", i + 2, DaneProduktu(f"Produkt {i}", f"SKU-{i}")
        )
        for i in range(3000)
    )
    id = s.serwis.zapisz("Test", 2026, "", okno.importer.ocen(rows, uwzglednij_katalog=False))
    s.cennik = next(c for c in s.serwis.lista() if c.id == id)
    s._odczytaj_pozycje()
    assert not s.wiersze.isEnabled()
    s.filtr.setText("SKU-2999")
    qtbot.waitUntil(lambda: s.wiersze.isEnabled())
    qtbot.wait(20)
    assert s.wiersze.rowCount() == 1 and s.wiersze.item(0, 2).text() == "SKU-2999"
    s.wiersze.selectAll()
    s.wiersze.setFocus()
    menus = []
    monkeypatch.setattr(QMenu, "popup", lambda menu, *a: menus.append(menu))
    qtbot.keyClick(s.wiersze, Qt.Key.Key_F10, Qt.KeyboardModifier.ShiftModifier)
    # Mock popup nie uruchamia pętli zdarzeń menu; zwolnij modyfikator QtTest.
    qtbot.keyRelease(s.wiersze, Qt.Key.Key_Shift)
    assert menus and menus[0].actions()[0].text() == "Dodaj do katalogu"
    assert menus[0].actions()[0].isEnabled()
    assert len(s.wiersze.selectionModel().selectedRows()) == 1
    s.filtr.clear()
    s.wroc()
    czekaj(qtbot, okno)
    qtbot.wait(20)
    assert s.stos.currentWidget() is s.biblioteka


def test_podglad_po_jednym_kliknieciu_statusy_ceny_i_menu(qtbot, okno, monkeypatch):
    from uuid import uuid4

    from vexlab.przypadki_uzycia.importowanie import CenaImportu, PozycjaImportu
    from vexlab.przypadki_uzycia.katalog import DaneProduktu
    from vexlab.przypadki_uzycia.producenci import DaneProducenta

    pid = okno.producenci.dodaj(DaneProducenta("Producent testowy")).id
    s = okno.strona_cennikow
    row = PozycjaImportu(
        uuid4(),
        uuid4(),
        "test.csv",
        "A",
        2,
        DaneProduktu("Produkt", "SKU", producent_id=pid),
        cena=CenaImportu("100", "EUR", "brutto"),
    )
    imp = okno.importer
    imp.zatwierdz(imp.ocen((row,)), frozenset({row.id}))
    from dataclasses import replace

    bazowy_id = s.serwis.zapisz("Bazowy", 2025, "", imp.ocen((row,)))
    s.serwis.oznacz(next(c for c in s.serwis.lista() if c.id == bazowy_id), True, s.serwis.lista())
    s.serwis.zapisz(
        "Nowy cennik",
        2026,
        "listopad",
        imp.ocen((replace(row, cena=CenaImportu("125", "EUR", "brutto")),)),
    )
    okno.przejdz("Cenniki")
    czekaj(qtbot, okno)
    s.tabela.selectRow(0)
    czekaj(qtbot, okno)
    qtbot.waitUntil(lambda: s.wiersze.isEnabled())
    assert s.stos.currentWidget() is s.biblioteka and s.szczegoly.isVisible()
    assert (
        s.wiersze.item(0, 4).text().replace("\n", " ") == "100 EUR brutto"
        or s.wiersze.item(0, 4).text().replace("\n", " ") == "100,00 EUR brutto"
    )
    assert s.wiersze.item(0, 5).text().replace("\n", " ") == "+25,00 EUR (+25,00%)"
    assert s.wiersze.item(0, 6).text() == "Inna cena"
    s.wiersze.selectAll()
    assert s.dodaj_przycisk.isEnabled()
    s._stan_akcji()
    assert s.aktualny_akcja.isEnabled()
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **kw: QMessageBox.StandardButton.No)
    s.oznacz(True)
    assert not s.serwis.lista()[0].aktualny
    monkeypatch.setattr(QMessageBox, "question", lambda *a, **kw: QMessageBox.StandardButton.Yes)
    s.oznacz(True)
    czekaj(qtbot, okno)
    assert s.tabela.item(0, 3).text() == "Aktualny / bazowy"
    assert not s.aktualny_akcja.isEnabled() and s.archiwalny_akcja.isEnabled()
    assert okno.katalog.wyszukaj()[0].cena_sugerowana.kwota == "100"
    s.status_pozycji.setCurrentText("Nowy")
    assert s.wiersze.rowCount() == 0 and not s.dodaj_przycisk.isEnabled()
    s.status_pozycji.setCurrentIndex(0)
    qtbot.waitUntil(lambda: s.wiersze.isEnabled())
    okno.resize(900, 800)
    from PySide6.QtCore import Qt

    qtbot.waitUntil(lambda: s.podzial.orientation() == Qt.Orientation.Vertical)


def test_spozniony_podglad_nie_przywraca_poprzedniego_cennika(qtbot, okno):
    from uuid import uuid4

    from vexlab.przypadki_uzycia.cenniki import CennikDTO

    s = okno.strona_cennikow
    okno.przejdz("Cenniki")
    czekaj(qtbot, okno)
    s.cenniki = tuple(
        CennikDTO(uuid4(), n, 2026, "", "", "test.csv", "A", 1, "", 1)
        for n in ("Pierwszy", "Drugi")
    )
    s._lista()
    zadania = []
    s.uruchom = lambda fn, ok, blad=None: zadania.append((fn, ok, blad))
    s.tabela.selectRow(0)
    assert len(zadania) == 1
    s.tabela.selectRow(1)
    assert len(zadania) == 1
    from vexlab.przypadki_uzycia.strony_cennika import IndeksCennika, StronaCennika

    def pusty(c):
        return IndeksCennika(c.id, c.wersja, ()), StronaCennika((), 0, 0, 100, False)

    zadania[0][1](pusty(s.cenniki[0]))
    assert len(zadania) == 2 and not s.pozycje
    zadania[1][1](pusty(s.cenniki[1]))
    assert "Drugi" in s.naglowek.text() and not s._podglad_trwa
    s.szukaj.setText("Brak")
    assert s.cennik is None and not s.dodaj_przycisk.isEnabled()


def test_zapis_cennika_czysci_formularz_ale_nie_plik(qtbot, okno, tmp_path, monkeypatch):
    s = wczytaj(qtbot, okno, tmp_path, monkeypatch)
    assert okno.strona_importu.plik is None
    assert okno.strona_importu.nazwa_pliku.text() == "Brak pliku"
    assert not okno.strona_importu.oceny and okno.strona_importu.arkusz.count() == 0
    assert (tmp_path / "cennik.csv").exists() and len(s.serwis.lista()) == 1
    s.nowy()
    czekaj(qtbot, okno)
    assert okno.strona_importu.plik is None and okno.strona_importu.kol_sku.currentData() is None


def test_klikniecie_statusu_wyjasnia_blad(qtbot, okno):
    from uuid import uuid4

    from vexlab.przypadki_uzycia.importowanie import PozycjaImportu
    from vexlab.przypadki_uzycia.katalog import DaneProduktu

    s = okno.strona_cennikow
    okno.przejdz("Cenniki")
    czekaj(qtbot, okno)
    p = PozycjaImportu(uuid4(), uuid4(), "test.csv", "A", 2, DaneProduktu("Produkt", "SKU"))
    from dataclasses import replace

    id = s.serwis.zapisz(
        "Błędy", 2026, "", okno.importer.ocen((p, replace(p, id=uuid4(), wiersz=3)))
    )
    s.cennik = next(c for c in s.serwis.lista() if c.id == id)
    s._odczytaj_pozycje()
    czekaj(qtbot, okno)
    qtbot.waitUntil(lambda: s.wiersze.isEnabled())
    s.wiersze.cellClicked.emit(0, 6)
    assert s.problem_dialog is not None and "Powtórzone SKU" in s.problem_dialog.text()
    s.problem_dialog.accept()
    qtbot.waitUntil(lambda: s.problem_dialog is None)


def test_szybkie_akcje_wybor_kolejnosc_anulowanie_i_zapis(qtbot, okno):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QDialogButtonBox

    okno.edytuj_szybkie_akcje()
    d = okno.edytor_szybkich
    for i in range(d.lista.count()):
        item = d.lista.item(i)
        item.setCheckState(
            Qt.CheckState.Checked
            if item.data(Qt.ItemDataRole.UserRole) in ("szkice", "produkty")
            else Qt.CheckState.Unchecked
        )
    i = next(
        i
        for i in range(d.lista.count())
        if d.lista.item(i).data(Qt.ItemDataRole.UserRole) == "szkice"
    )
    d.lista.insertItem(0, d.lista.takeItem(i))
    d.przyciski.button(QDialogButtonBox.StandardButton.Save).click()
    qtbot.waitUntil(lambda: okno.edytor_szybkich is None)
    assert okno.powloka.preferencje.szybkie_akcje == ("szkice", "produkty")
    assert [b.property("akcja_id") for b in okno.szybkie_przyciski] == ["szkice", "produkty"]
    okno.szybkie_przyciski[1].click()
    assert okno.stos.currentWidget() is okno.strony["Produkty"]
    okno.edytuj_szybkie_akcje()
    okno.edytor_szybkich.domyslne.click()
    okno.edytor_szybkich.reject()
    qtbot.waitUntil(lambda: okno.edytor_szybkich is None)
    assert okno.powloka.preferencje.szybkie_akcje == ("szkice", "produkty")


def test_aktualizacja_z_pliku_zachowuje_stare_wydanie_i_resetuje_kreator(
    qtbot, okno, tmp_path, monkeypatch
):
    s = wczytaj(qtbot, okno, tmp_path, monkeypatch)
    s.tabela.selectRow(0)
    stary = s._wybrane()[0]
    s.aktualizuj_cennik()
    czekaj(qtbot, okno)
    plik = tmp_path / "nowy.csv"
    plik.write_text("SKU;Nazwa\nA;Nowa nazwa\n", encoding="utf-8")
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **kw: (str(plik), ""))
    i = okno.strona_importu
    i.wybierz_plik()
    czekaj(qtbot, okno)
    assert not i.producent.isEnabled()
    i.kol_nazwa.setCurrentIndex(i.kol_nazwa.findData(1))
    i.kol_sku.setCurrentIndex(i.kol_sku.findData(0))
    i.podglad.click()
    czekaj(qtbot, okno)
    s.rok.setValue(2026)
    s.zapisz.click()
    czekaj(qtbot, okno)
    lista = s.serwis.lista()
    assert len(lista) == 2
    assert next(c for c in lista if c.id == stary.id).archiwalny
    assert next(c for c in lista if c.id != stary.id).poprzedni_id == stary.id
    assert i.plik is None and i.oceny == () and not s.nazwa.text()
    assert plik.exists() and okno.katalog.wyszukaj() == []


def test_stan_po_lewej_roznica_po_prawej_ean_po_sku(okno):
    t = okno.strona_cennikow.wiersze
    h = t.horizontalHeader()
    assert [h.logicalIndex(i) for i in range(h.count())] == [0, 6, 1, 2, 7, 3, 4, 5]


@pytest.mark.parametrize("motyw", [Motyw.CIEMNY, Motyw.JASNY])
def test_kopiowanie_ppm_pelne_dane_kliknietego_wiersza_i_puste_pole(
    qtbot, okno, tmp_path, monkeypatch, motyw
):
    from PySide6.QtCore import QPoint
    from PySide6.QtWidgets import QApplication, QMenu, QTableWidgetItem

    okno.wybor_motywu.setCurrentIndex(okno.wybor_motywu.findData(motyw))
    s = wczytaj(qtbot, okno, tmp_path, monkeypatch)
    s.tabela.selectRow(0)
    s.otworz()
    czekaj(qtbot, okno)
    qtbot.waitUntil(lambda: s.wiersze.isEnabled())
    s.widok.kolumny_akcja.setChecked(True)
    pelny_sku = "000123-DLUGI-KOD-PRODUKTU-456789"
    ean = "0001234567895"
    s.wiersze.item(1, 2).setText(pelny_sku)
    s.wiersze.setItem(1, 7, QTableWidgetItem(ean))
    s.wiersze.setCurrentCell(0, 2)
    s.wiersze.selectAll()
    menus = []
    monkeypatch.setattr(QMenu, "popup", lambda menu, *a: menus.append(menu))
    punkt = s.wiersze.visualItemRect(s.wiersze.item(1, 2)).center()
    s._menu_pozycji(punkt)
    akcje = {a.text(): a for a in menus[-1].actions()}
    for nazwa, wartosc in (
        ("Kopiuj SKU", pelny_sku),
        ("Kopiuj EAN", ean),
        ("Kopiuj wartość komórki", pelny_sku),
    ):
        akcje[nazwa].trigger()
        assert QApplication.clipboard().text() == wartosc
    assert len(s.wiersze.selectionModel().selectedRows()) == 2
    # Klawiatura kopiuje bieżącą komórkę, nie ostatnio kliknięty wiersz.
    s._menu_pozycji(QPoint(-1, -1))
    next(a for a in menus[-1].actions() if a.text() == "Kopiuj SKU").trigger()
    assert QApplication.clipboard().text() == "A"
    # Brak EAN nie kopiuje myślnika, a puste miejsce nie kopiuje starego wiersza.
    s.wiersze.item(1, 7).setText("—")
    s._menu_pozycji(punkt)
    assert not next(a for a in menus[-1].actions() if a.text() == "Kopiuj EAN").isEnabled()
    s._menu_pozycji(QPoint(2, s.wiersze.viewport().height() - 2))
    assert all(not a.isEnabled() for a in menus[-1].actions() if a.text().startswith("Kopiuj"))
    QApplication.clipboard().clear()
