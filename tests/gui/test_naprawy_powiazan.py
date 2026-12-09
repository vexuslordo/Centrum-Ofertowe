from tests.gui.test_karty_klientow_wiadomosci import dokonc, otworz_karte, skrzynka


def test_odlaczenie_obowiazuje_w_skrzynce_i_po_ponownym_otwarciu_karty(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    thread = card.rozmowa
    uc.odlacz(account[0], thread, api.row.id)
    card.panel._powiazania_klienta(thread)
    dokonc(jobs)
    assert api.row.id in card.pomin
    for _ in range(2):
        p.karty.setCurrentWidget(p.skrzynka)
        p.podglad_zamowien.wyczysc()
        p.podglad_zamowien.wybierz(thread)
        dokonc(jobs)
        assert uc.lista(account[0], thread) == ()
    p.zamknij_karte(p.karty.indexOf(card.panel))
    p.otworz_karte(thread)
    dokonc(jobs)
    assert thread.id in p.otwarte_karty
    assert uc.lista(account[0], thread) == ()


def test_jawne_powiazanie_usuwa_pominiecie_a_zmiana_konta_zamyka_karty(qtbot, tmp_path):
    dialog, p, uc, api, jobs, account = skrzynka(qtbot, tmp_path)
    otworz_karte(p, jobs, 0)
    dokonc(jobs)
    card = next(iter(p.otwarte_karty.values()))
    uc.odlacz(account[0], card.rozmowa, api.row.id)
    card.panel._powiazania_klienta(card.rozmowa)
    dokonc(jobs)
    assert card.pomin
    uc.powiaz(account[0], card.rozmowa, api.row.id)
    card.panel._powiazania_klienta(card.rozmowa)
    dokonc(jobs)
    assert not card.pomin
    card.pomin.add(api.row.id)
    account[0] = None
    p.polaczenie()
    assert not p.otwarte_karty
