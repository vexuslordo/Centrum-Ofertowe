from tests.gui.test_allegro import panel_z_pamiecia
from tests.gui.test_paczki_ofert import okno as okno
from tests.integration.test_domyslne_ofert import wartosc
from vexlab.adaptery.domyslne_ofert_json import DomyslneOfertJSON
from vexlab.przypadki_uzycia.domyslne_ofert import DomyslneNowychOfert, DomyslneOfert


def test_nowosc_paczki_pobiera_zapisane_a_otwarta_nie_zmienia_ustawien(
    okno, qtbot, tmp_path, nowe_szkice_fixture
):
    service, api, _, session, offer, _ = nowe_szkice_fixture
    connection, _ = panel_z_pamiecia(qtbot)
    connection.sesja = session
    memory = DomyslneNowychOfert(DomyslneOfertJSON(tmp_path / "domyslne"))
    memory.zapisz(session, wartosc(session))
    okno.domyslne_ofert = memory
    okno.strona_allegro = connection
    okno.allegro = connection.serwis
    okno.nowe_szkice = service
    okno.strona_paczek._pokaz((offer,))
    okno._nowe_szkice_z_paczki((offer,))
    qtbot.waitUntil(lambda: okno.dialog_nowych_szkicow is not None)
    dialog = okno.dialog_nowych_szkicow
    assert dialog._ustawienia(0).ilosc == 50
    assert dialog._ustawienia(0).vat == wartosc(session).vat
    assert dialog._ustawienia(0).przelicznik == wartosc(session).przelicznik
    dialog.ilosc.setValue(7)
    memory.zapisz(session, DomyslneOfert(99))
    okno._nowe_szkice_z_paczki((offer,))
    assert okno.dialog_nowych_szkicow is dialog and dialog.ilosc.value() == 7
    dialog.reject()
    okno._nowe_szkice_z_paczki((offer,))
    qtbot.waitUntil(lambda: okno.dialog_nowych_szkicow is not None)
    second = okno.dialog_nowych_szkicow
    assert second.ilosc.value() == 99 and second._ustawienia(0).vat is None
    second.reject()
    assert "POST" not in api.calls
    assert okno.ustawienia_zakladki.tabText(4) == "Domyślne ofert"


def test_zmiana_konta_podczas_ladowania_nie_otwiera_paczki_z_cudzymi_domyslnymi(
    okno, qtbot, tmp_path, nowe_szkice_fixture
):
    from dataclasses import replace

    service, api, _, session, offer, _ = nowe_szkice_fixture
    connection, _ = panel_z_pamiecia(qtbot)
    connection.sesja = session
    memory = DomyslneNowychOfert(DomyslneOfertJSON(tmp_path / "domyslne"))
    memory.zapisz(session, wartosc(session))
    okno.domyslne_ofert = memory
    okno.strona_allegro = connection
    okno.allegro = connection.serwis
    okno.nowe_szkice = service
    okno._nowe_szkice_z_paczki((offer,))
    connection.sesja = replace(session, konto=replace(session.konto, id="inne"))
    qtbot.waitUntil(lambda: not okno._ladowanie_domyslnych)
    assert okno.dialog_nowych_szkicow is None
    assert "Zmieniono konto" in okno.status.text()
    assert "POST" not in api.calls
