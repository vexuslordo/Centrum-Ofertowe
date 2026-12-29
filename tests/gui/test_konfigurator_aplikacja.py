"""Dopasowanie konfiguratora wewnątrz rzeczywistej powłoki z menu i belkami."""

from PySide6.QtCore import QPoint, QRect

from tests.gui.test_paczki_ofert import okno as okno
from vexlab.gui.nowe_szkice_allegro import DialogNowychSzkicow


def test_konfigurator_w_oknie_aplikacji(okno, qtbot, qapp, nowe_szkice_fixture):
    service, api, _, session, offer, _ = nowe_szkice_fixture
    page = okno.strona_paczek
    page._pokaz((offer,))
    jobs = []
    dialog = DialogNowychSzkicow(okno, service, session, (offer,), lambda *a: jobs.append(a))
    page.centrum.czytaj_kontekst = lambda: (dialog, session)
    page.centrum.osadzenie.osadz(dialog)
    okno.przejdz("Nowe oferty")
    page.centrum.uklad.tryby.setCurrentIndex(0)
    w = page.centrum.konfigurator
    for width, height in ((1366, 768), (1536, 864), (1920, 1080)):
        okno.resize(width, height)
        for step in (0, 3, 5, 6):
            w.przejdz(step)
            qapp.processEvents()
            for button in (w.zapisz, w.zaawansowane):
                qtbot.waitUntil(
                    lambda b=button: w.rect().contains(QRect(b.mapTo(w, QPoint()), b.size()))
                )
            scroll = w.pages.currentWidget()
            qtbot.waitUntil(lambda scroll=scroll: scroll.horizontalScrollBar().maximum() == 0)
    assert "POST" not in api.calls and not jobs
    page.centrum.osadzenie.zakoncz(dialog)
    dialog.reject()
