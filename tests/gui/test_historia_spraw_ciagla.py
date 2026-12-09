from dataclasses import replace

from tests.gui.test_sprawy_allegro import okno, zakoncz
from tests.integration.test_sprawy_allegro import issue
from vexlab.przypadki_uzycia.sprawy_allegro import StronaHistoriiSprawy, WpisSprawy


def wpis(n):
    return WpisSprawy(
        str(n),
        "2026-12-03T10:00:00Z",
        "BUYER",
        "test",
        f'Wiadomość {n} <img src="https://example.invalid/x">',
        (),
    )


def panel(qtbot):
    dialog, t, jobs, account = okno(qtbot)
    w = dialog.panel
    w.filtry["reklamacje"].click()
    t.payload = {"issues": [issue()]}
    zakoncz(jobs)
    p = w.panel_spraw
    p.lista.setCurrentRow(0)
    t.payload = issue()
    zakoncz(jobs)
    return dialog, p, jobs, account


def test_ciagla_historia_bez_utraconych_wpisow_i_zachowany_scroll(qtbot):
    dialog, p, jobs, account = panel(qtbot)
    fn, ok, error = jobs.pop(0)
    ok(StronaHistoriiSprawy(tuple(wpis(n) for n in range(20)), 0, True))
    assert "Wiadomość 0" in p.chat.toPlainText()
    assert not p.wczesniej.isVisible()
    bar = p.chat.verticalScrollBar()
    bar.setValue(bar.maximum())
    assert len(jobs) == 1
    value = bar.value()
    fn, ok, error = jobs.pop(0)
    ok(StronaHistoriiSprawy(tuple(wpis(n) for n in range(19, 39)), 20, False))
    assert len(p._wpisy) == 39
    assert "Wiadomość 0" in p.chat.toPlainText() and "Wiadomość 38" in p.chat.toPlainText()
    assert "<img" in p.chat.toPlainText()
    assert bar.value() == value
    assert not p.dalej.isVisible()


def test_blad_dalszej_strony_zachowuje_historie_i_powtorzenie(qtbot):
    dialog, p, jobs, account = panel(qtbot)
    fn, ok, error = jobs.pop(0)
    ok(StronaHistoriiSprawy((wpis(0),), 0, True))
    p.dalej.click()
    fn, ok, error = jobs.pop(0)
    error("TIMEOUT", "Spróbuj ponownie")
    assert "Wiadomość 0" in p.chat.toPlainText()
    p.dalej.click()
    assert len(jobs) == 1
    account[0] = replace(account[0], token="inna-sesja")
    fn, ok, error = jobs.pop(0)
    ok(StronaHistoriiSprawy((wpis(1),), 20, False))
    assert "Wiadomość 1" not in p.chat.toPlainText()
    p.wyczysc()
    assert p.chat.toPlainText() == "" and p._wpisy == ()
