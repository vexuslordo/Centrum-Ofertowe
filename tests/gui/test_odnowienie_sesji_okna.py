"""Rzeczywiste połączenie sygnału odnowienia z osadzonym konfiguracją paczki."""

from dataclasses import replace

from tests.gui.test_allegro import panel_z_pamiecia
from tests.gui.test_paczki_ofert import okno as okno


def test_okno_przekazuje_nowy_token_i_odlacza_przy_rozlaczeniu(okno, qtbot, nowe_szkice_fixture):
    service, api, _, session, offer, _ = nowe_szkice_fixture
    page, _ = panel_z_pamiecia(qtbot)
    page.sesja = session
    okno.strona_allegro = page
    okno.allegro = page.serwis
    okno.nowe_szkice = service
    okno.strona_paczek._pokaz((offer,))
    okno._nowe_szkice_z_paczki((offer,))
    dialog = okno.dialog_nowych_szkicow
    assert dialog is not None
    renewed = replace(session, token="nowy-testowy", wygasa=session.wygasa + 3600)
    page.sesja = renewed
    page.sesja_odnowiona.emit(session, renewed)
    assert dialog.sesja is renewed and not dialog.nieaktualny
    page.anuluj()
    assert dialog.nieaktualny
    dialog.reject()
    assert okno.dialog_nowych_szkicow is None
    assert "POST" not in api.calls
