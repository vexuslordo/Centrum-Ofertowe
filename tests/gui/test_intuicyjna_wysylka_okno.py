from tests.gui.test_allegro import panel_z_pamiecia
from tests.gui.test_paczki_ofert import okno as okno
from vexlab.gui.szkic_allegro import PodgladSzkicuAllegro
from vexlab.przypadki_uzycia.allegro import SzczegolySzkicuAllegro
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia


def test_podglad_zapisanego_szkicu_odczytuje_id_bez_post(okno, qtbot, nowe_szkice_fixture):
    service, api, _, session, offer, _ = nowe_szkice_fixture
    connection, _ = panel_z_pamiecia(qtbot)
    connection.sesja = session
    reads = []

    def read(s, ident):
        reads.append((s.konto.id, ident))
        return SzczegolySzkicuAllegro(
            ident, offer.tytul, offer.sku, "12.00", "PLN", 1, "123", (), ()
        )

    connection.serwis.oferta = read
    okno.strona_allegro = connection
    okno.allegro = connection.serwis
    okno.nowe_szkice = service
    okno.strona_paczek._pokaz((offer,))
    okno._nowe_szkice_z_paczki((offer,))
    dialog = okno.dialog_nowych_szkicow
    dialog.wyniki = (WynikTworzenia(offer.sku, "Utworzono szkic", "Zapisano", "123"),)
    dialog._pokaz_wyniki()
    dialog.pomoc_wysylki.przycisk.click()
    qtbot.waitUntil(lambda: bool(dialog.findChildren(PodgladSzkicuAllegro)))
    assert reads == [(session.konto.id, "123")]
    assert "POST" not in api.calls
    preview = dialog.findChild(PodgladSzkicuAllegro)
    assert preview.szczegoly.id == "123"
    preview.close()
    dialog.reject()
