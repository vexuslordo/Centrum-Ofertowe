from dataclasses import replace

from PySide6.QtCore import QPoint
from PySide6.QtWidgets import QDialog, QWidget

from tests.gui.test_nowe_szkice_allegro import panel, wykonaj
from vexlab.gui.design_system import zastosuj_motyw
from vexlab.gui.ustawienia_sprzedazy_allegro import DaneSprzedazyAllegro
from vexlab.przypadki_uzycia.powloka import Motyw


def okno(qtbot, fixture, value=None, **kw):
    root = QWidget()
    qtbot.addWidget(root)
    d = DaneSprzedazyAllegro(root, fixture[-1], value, 196, **kw)
    d._root_test = root
    d.show()
    return d


def wybierz(d, u, names):
    for name in names:
        box = getattr(d, name)
        box.setCurrentIndex(box.findData(getattr(u, name)))


def test_stepper_i_postep_pochodza_z_rzeczywistych_pol(qtbot, sprzedaz_fixture):
    d = okno(qtbot, sprzedaz_fixture)
    u = sprzedaz_fixture[5].sprzedaz
    assert not d.tabs.tabBar().isVisible()
    assert d.widok.pasek.value() == 0
    wybierz(d, u, ("producent", "osoba"))
    assert d.widok.pola["producent"].property("ukonczona")
    assert d.widok.pola["osoba"].property("ukonczona")
    assert not d.widok.pola["bezpieczenstwo"].property("ukonczona")
    assert not d.widok.pola["bezpieczenstwo"].icon().isNull()
    d.bezpieczenstwo.setPlainText(u.bezpieczenstwo)
    assert d.widok.pasek.value() == 33
    assert "Formularz GPSR jest kompletny" in d.stan_gpsr.text()
    assert d.widok.kroki[0].property("stanKroku") == "gotowy"
    d.widok.kroki[1].click()
    wybierz(d, u, ("dostawa", "czas"))
    assert d.widok.pasek.value() == 67
    d.widok.kroki[2].click()
    wybierz(d, u, ("zwroty", "reklamacje", "gwarancja", "faktura"))
    assert d.widok.pasek.value() == 100
    assert d.widok.pola["gotowe"].property("ukonczona")
    assert d.zastosuj.isVisible() and not d.dalej.isVisible()


def test_dalej_prowadzi_do_braku_a_zapis_pozostaje_odrebny(qtbot, sprzedaz_fixture):
    u = sprzedaz_fixture[5].sprzedaz
    d = okno(qtbot, sprzedaz_fixture, replace(u, producent=""))
    d.dalej.click()
    assert d.tabs.currentIndex() == 0 and d.wynik is None
    assert "producenta GPSR" in d.info.text()
    d.producent.setCurrentIndex(d.producent.findData(u.producent))
    d.dalej.click()
    assert d.tabs.currentIndex() == 1 and d.wynik is None
    d.dalej.click()
    assert d.tabs.currentIndex() == 2 and d.wynik is None
    d.zastosuj.click()
    assert d.wynik == u and d.result() == QDialog.DialogCode.Accepted


def test_panel_pola_ustawia_fokus_i_zachowuje_tekst(qtbot, sprzedaz_fixture):
    d = okno(qtbot, sprzedaz_fixture)
    d.bezpieczenstwo.setPlainText("Własna treść")
    button = d.widok.pola["bezpieczenstwo"]
    button.click()
    assert d.widok.pola["bezpieczenstwo"] is button
    assert button.property("aktywnePole")
    assert d.bezpieczenstwo.toPlainText() == "Własna treść"
    d.widok.pola["gotowe"].click()
    assert d.tabs.currentIndex() == 0 and d.wynik is None


def test_szybkie_wstawki_sa_jawne_odwracalne_i_zachowuja_tekst(qtbot, sprzedaz_fixture):
    d = okno(qtbot, sprzedaz_fixture)
    d.bezpieczenstwo.setPlainText("Tekst użytkownika")
    cursor = d.bezpieczenstwo.textCursor()
    cursor.movePosition(cursor.MoveOperation.End)
    d.bezpieczenstwo.setTextCursor(cursor)
    d.skroty.przyciski["Bateria"].click()
    value = d.bezpieczenstwo.toPlainText()
    assert value.startswith("Tekst użytkownika\n\nJeżeli produkt zawiera baterię")
    assert d.licznik_znakow.text() == f"{len(value)} / 5000 znaków"
    d.bezpieczenstwo.undo()
    assert d.bezpieczenstwo.toPlainText() == "Tekst użytkownika"
    for name in d.skroty.przyciski:
        d.bezpieczenstwo.clear()
        d.skroty.przyciski[name].click()
        assert d.bezpieczenstwo.toPlainText()
    assert d.wynik is None


def test_limit_nie_ucina_danych_i_blokuje_zastosowanie(qtbot, sprzedaz_fixture):
    u = sprzedaz_fixture[5].sprzedaz
    d = okno(qtbot, sprzedaz_fixture, u)
    d.bezpieczenstwo.setPlainText("x" * 4999)
    d.skroty.przyciski["Ostrzeżenie"].click()
    assert d.bezpieczenstwo.toPlainText() == "x" * 4999
    assert "5000" in d.info.text()
    d.bezpieczenstwo.setPlainText("x" * 5001)
    assert d.licznik_znakow.property("bladLimitu")
    d.zapisz()
    assert d.wynik is None and d.tabs.currentIndex() == 0
    d.bezpieczenstwo.setPlainText("x" * 5000)
    assert not d.licznik_znakow.property("bladLimitu")
    d.zapisz()
    assert d.wynik.bezpieczenstwo == "x" * 5000


def test_roboczy_zapis_i_anulowanie_nie_zatwierdzaja_danych(qtbot, sprzedaz_fixture):
    drafts = []
    d = okno(qtbot, sprzedaz_fixture, zapisz_roboczo=drafts.append)
    d.bezpieczenstwo.setPlainText("Niepełny formularz do późniejszego uzupełnienia")
    d.roboczo.click()
    assert len(drafts) == 1 and drafts[0].bezpieczenstwo.startswith("Niepełny formularz")
    assert d.wynik is None and d.isVisible()
    assert "Zapisano roboczo w tej sesji" in d.info.text()
    d.anuluj.click()
    assert d.wynik is None and d.result() == QDialog.DialogCode.Rejected


def test_pobranie_list_zachowuje_wlasny_tekst_i_aktualizuje_formularz(qtbot, sprzedaz_fixture):
    jobs = []
    u = sprzedaz_fixture[5].sprzedaz
    d = okno(
        qtbot,
        sprzedaz_fixture,
        u,
        pobierz=lambda: sprzedaz_fixture[-1],
        uruchom=lambda *args: jobs.append(args),
    )
    qtbot.waitUntil(lambda: bool(jobs))
    d.bezpieczenstwo.setPlainText("Własne instrukcje bezpieczeństwa")
    assert not d.zastosuj.isEnabled() and not d.roboczo.isEnabled()
    fn, ok, error = jobs.pop(0)
    ok(fn())
    assert d.producent.currentData() == u.producent
    assert d.bezpieczenstwo.toPlainText() == "Własne instrukcje bezpieczeństwa"
    assert d.roboczo.isEnabled() and d.zastosuj.isEnabled()
    assert d.widok.odswiez_panel.isEnabled()
    d.widok.odswiez_panel.click()
    assert not d.widok.odswiez_panel.isEnabled()
    d.widok.odswiez_panel.click()
    assert len(jobs) == 1
    fn, ok, error = jobs.pop(0)
    error("SIEC", "Brak połączenia")
    assert "Brak połączenia" in d.status.text()
    assert d.bezpieczenstwo.toPlainText() == "Własne instrukcje bezpieczeństwa"
    assert not d.zastosuj.isEnabled()


def test_zmieniona_sesja_blokuje_zapis_roboczy_i_zastosowanie(qtbot, sprzedaz_fixture):
    active = [True]
    drafts = []
    d = okno(
        qtbot,
        sprzedaz_fixture,
        sprzedaz_fixture[5].sprzedaz,
        aktualne=lambda: active[0],
        zapisz_roboczo=drafts.append,
    )
    active[0] = False
    d.roboczo.click()
    d.zapisz()
    assert not drafts and d.wynik is None
    assert "sesj" in d.info.text()


def test_roboczy_formularz_wraca_dla_tego_samego_zestawu(qtbot, sprzedaz_fixture, monkeypatch):
    service, api, repo, s, offer, u = sprzedaz_fixture[:6]
    offers = (offer, replace(offer, sku="INNY"))
    w, jobs = panel(qtbot, (service, api, repo, s, offer, u), offers)
    w.zaznacz_widoczne()
    original = dict(w.ustawienia)
    seen = []

    def edit(d):
        d.pobierz_listy()
        wykonaj(jobs)
        seen.append(d.bezpieczenstwo.toPlainText())
        if len(seen) == 1:
            d.bezpieczenstwo.setPlainText("Zapis roboczy dla dwóch ofert")
            d.roboczo.click()
        d.reject()
        return QDialog.DialogCode.Rejected

    monkeypatch.setattr(DaneSprzedazyAllegro, "exec", edit)
    w.ustaw_sprzedaz()
    w.ustaw_sprzedaz()
    assert seen[1] == "Zapis roboczy dla dwóch ofert"
    w.tabela.clearSelection()
    w.tabela.selectRow(1)
    w.ustaw_sprzedaz()
    assert seen[2] != "Zapis roboczy dla dwóch ofert"
    assert w.ustawienia == original
    assert "POST" not in api.calls
    w.zmiana_sesji()
    assert not w._robocze_sprzedazy


def test_uklad_jest_przewijalny_i_czytelny_w_obu_motywach(qtbot, qapp, sprzedaz_fixture):
    for theme in (Motyw.CIEMNY, Motyw.JASNY):
        zastosuj_motyw(qapp, theme)
        d = okno(qtbot, sprzedaz_fixture, sprzedaz_fixture[5].sprzedaz)
        for width, height in ((1536, 1024), (1366, 768), (760, 640)):
            d.resize(width, height)
            qapp.processEvents()
            for i in range(3):
                d.widok.kroki[i].click()
                qapp.processEvents()
                scroll = d.tabs.widget(i)
                qtbot.waitUntil(lambda scroll=scroll: scroll.horizontalScrollBar().maximum() == 0)
                buttons = [b for b in d.widok.pola.values() if b.isVisible()]
                assert all(
                    a.geometry().bottom() < b.geometry().top()
                    for a, b in zip(buttons, buttons[1:], strict=False)
                )
                assert d.anuluj.isVisible()
                assert d.zastosuj.isVisible() if i == 2 else d.dalej.isVisible()
                primary = d.zastosuj if i == 2 else d.dalej
                right = primary.mapTo(d, QPoint(primary.width(), 0)).x()
                assert d.width() - 40 <= right <= d.width()
        d.reject()
    zastosuj_motyw(qapp, Motyw.CIEMNY)


def test_szablony_w_premium_zachowuja_wczytywanie_zapis_i_usuniecie(
    qtbot, tmp_path, monkeypatch, sprzedaz_fixture
):
    from PySide6.QtWidgets import QInputDialog, QMessageBox

    from vexlab.adaptery.szablony_ofert_json import SzablonyOfertJSON

    repo = SzablonyOfertJSON(tmp_path)
    repo.zapisz("bezpieczenstwo", "Mój szablon", "Własne instrukcje bezpieczeństwa")
    d = okno(qtbot, sprzedaz_fixture, sprzedaz_fixture[5].sprzedaz, szablony_ofert=repo)
    d.szablony.wybor.setCurrentIndex(1)
    d.szablony.wybor.activated.emit(1)
    assert d.bezpieczenstwo.toPlainText() == "Własne instrukcje bezpieczeństwa"
    monkeypatch.setattr(QInputDialog, "getText", lambda *a, **kw: ("Drugi", True))
    d.szablony.zapis.click()
    assert len(repo.lista("bezpieczenstwo")) == 2
    monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.Yes)
    d.szablony.usuniecie.click()
    assert len(repo.lista("bezpieczenstwo")) == 1
    assert d.bezpieczenstwo.toPlainText() == "Własne instrukcje bezpieczeństwa"
    assert d.wynik is None


def test_spozniony_odczyt_po_zamknieciu_nie_zmienia_formularza(qtbot, sprzedaz_fixture):
    jobs = []
    d = okno(
        qtbot,
        sprzedaz_fixture,
        pobierz=lambda: sprzedaz_fixture[-1],
        uruchom=lambda *args: jobs.append(args),
    )
    qtbot.waitUntil(lambda: bool(jobs))
    fn, ok, error = jobs.pop(0)
    d.reject()
    ok(fn())
    error("SIEC", "Spóźniona odpowiedź")
    assert d.wynik is None and d.producent.currentData() == ""
    assert "Spóźniona" not in d.status.text()


def test_ukonczone_sekcje_sa_niebieskie_zamiast_zielonych(qtbot, qapp, sprzedaz_fixture):
    from PySide6.QtGui import QPalette

    zastosuj_motyw(qapp, Motyw.CIEMNY)
    d = okno(qtbot, sprzedaz_fixture, sprzedaz_fixture[5].sprzedaz)
    qapp.processEvents()
    assert d.widok.kroki[0].property("biezacyKrok")
    for button in d.widok.kroki:
        assert 190 <= button.palette().color(QPalette.ColorRole.ButtonText).hue() <= 240
    assert 190 <= d.stan_gpsr.palette().color(QPalette.ColorRole.WindowText).hue() <= 240


def test_powiekszenie_i_przywrocenie_zachowuje_dane_i_krok(qtbot, sprzedaz_fixture):
    d = okno(qtbot, sprzedaz_fixture, sprzedaz_fixture[5].sprzedaz)
    d.bezpieczenstwo.setPlainText("Własne instrukcje przed zmianą rozmiaru")
    d.widok.kroki[1].click()
    wartosc = d._wartosc()
    d.resize(900, 680)
    qtbot.waitUntil(lambda: d.width() == 900)
    rozmiar = d.size()
    d.showMaximized()
    qtbot.waitUntil(d.isMaximized)
    assert d._wartosc() == wartosc and d.tabs.currentIndex() == 1
    assert d.dalej.isVisible() and d.anuluj.isVisible()
    d.showNormal()
    qtbot.waitUntil(lambda: not d.isMaximized())
    assert d.size() == rozmiar
    assert d._wartosc() == wartosc and d.tabs.currentIndex() == 1
    assert d.wynik is None
    d.reject()


def test_gpsr_otwiera_sie_zmaksymalizowane_i_dopasowuje_wszystkie_kroki(
    qtbot, qapp, sprzedaz_fixture, tmp_path
):
    from vexlab.adaptery.szablony_ofert_json import SzablonyOfertJSON

    d = okno(qtbot, sprzedaz_fixture, szablony_ofert=SzablonyOfertJSON(tmp_path))
    assert d.isMaximized()
    d.showNormal()
    value = "Własne instrukcje bezpieczeństwa"
    d.bezpieczenstwo.setPlainText(value)
    for width, height in ((1366, 740), (1536, 820), (1920, 1000)):
        d.resize(width, height)
        for step in range(3):
            if step == 1:
                d.inna_lokalizacja.setChecked(True)
            d.tabs.setCurrentIndex(step)
            qapp.processEvents()
            scroll = d.tabs.widget(step)
            qtbot.waitUntil(lambda scroll=scroll: scroll.horizontalScrollBar().maximum() == 0)
            qtbot.waitUntil(lambda scroll=scroll: scroll.verticalScrollBar().maximum() == 0)
            assert d.bezpieczenstwo.toPlainText() == value
            button = d.zastosuj if step == 2 else d.dalej
            assert button.isVisibleTo(d)
            qtbot.waitUntil(
                lambda button=button: (
                    button.width() > 0
                    and d.rect().contains(button.mapTo(d, button.rect().bottomRight()))
                )
            )
    d.reject()
