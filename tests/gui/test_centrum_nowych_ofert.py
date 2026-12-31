"""Regresje zakresu akcji i uczciwości statusów w istniejącym widoku ZIP."""

from dataclasses import replace

from PySide6.QtWidgets import QWidget

from vexlab.gui.nowe_szkice_allegro import DialogNowychSzkicow
from vexlab.gui.paczki_ofert import StronaPaczek
from vexlab.gui.walidacja_paczki_ui import oznacz_oferte
from vexlab.przypadki_uzycia.nowe_szkice_allegro import PlanNowegoSzkicu


def test_niesprawdzony_zip_nie_jest_gotowy_i_nie_wymysla_walidacji_ean(nowe_szkice_fixture):
    offer = replace(nowe_szkice_fixture[4], ean="niepoprawny")
    state = oznacz_oferte(offer)
    assert not state.gotowa and not state.grupy
    assert all(text == "Nie sprawdzono" for _, text, _ in state.kontrole)
    plan = PlanNowegoSzkicu(offer, nowe_szkice_fixture[5], "test", "test", 1, None, ("Błędny EAN",))
    checked = oznacz_oferte(offer, plan, mozna_utworzyc=True)
    assert not checked.gotowa and "ean" in checked.grupy


def test_filtry_nie_zmieniaja_paczki_ani_zakresu_oryginalnej_akcji(qtbot, nowe_szkice_fixture):
    parent = QWidget()
    qtbot.addWidget(parent)
    page = StronaPaczek(None, lambda *args: None, parent, allegro_dostepne=True)
    offers = (nowe_szkice_fixture[4], replace(nowe_szkice_fixture[4], sku="DRUGI"))
    page._pokaz(offers)
    page.centrum._filtr("gotowe")
    assert all(page.tabela.isRowHidden(i) for i in range(2))
    received = []
    page.wysylka_zadana.connect(received.append)
    page.przygotuj_allegro.click()
    assert received == [offers] and page.oferty is offers
    page.centrum._filtr("wszystkie")
    page.centrum.szukaj.setText("DRUGI")
    assert page.tabela.isRowHidden(0) and not page.tabela.isRowHidden(1)
    assert page.tabela.item(1, 1).text() == "DRUGI"
    assert page.tabela.item(1, 2).text() == offers[1].tytul


def test_statusy_czytaja_plan_i_traca_waznosc_po_zmianie_sesji_lub_danych(
    qtbot, nowe_szkice_fixture
):
    service, api, _, session, offer, settings = nowe_szkice_fixture
    parent = QWidget()
    qtbot.addWidget(parent)
    jobs = []
    dialog = DialogNowychSzkicow(parent, service, session, (offer,), lambda *a: jobs.append(a))
    dialog.kompletny.setChecked(False)
    dialog.waluta.setCurrentIndex(dialog.waluta.findData("PLN"))
    dialog.ustawienia[0] = settings
    dialog.przygotuj()
    function, success, _ = jobs[-1]
    success(function())
    page = StronaPaczek(None, lambda *args: None, parent, allegro_dostepne=True)
    page._pokaz((offer,))
    page.centrum.czytaj_kontekst = lambda: (dialog, session)
    before = list(api.calls)
    page.centrum.odswiez(wymus=True)
    assert page.centrum.stany[0].gotowa
    assert api.calls == before  # Odczyt UI nie uruchamia walidacji ani API.
    page.tabela.setCurrentCell(0, 2)
    assert page.centrum.panel.pola["Ilość"].text() == str(settings.ilosc)
    page.centrum.czytaj_kontekst = lambda: (dialog, replace(session))
    page.centrum.odswiez(wymus=True)
    assert not page.centrum.stany[0].gotowa
    page.centrum.czytaj_kontekst = lambda: (dialog, session)
    page._pokaz((replace(offer, cena="999"),))
    assert not page.centrum.stany[0].gotowa
    page.centrum.czytaj_kontekst = lambda: (None, session)
    page.centrum.odswiez(wymus=True)
    assert not page.centrum.stany[0].gotowa
    dialog.reject()


def test_zapisane_i_niepewne_wyniki_nie_sa_gotowe_do_nowego_szkicu(nowe_szkice_fixture):
    from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia

    offer, settings = nowe_szkice_fixture[4:]
    plan = PlanNowegoSzkicu(offer, settings, "test", "test", 1, None, ())
    for state, ident in (("Utworzono szkic", "123"), ("Wynik nieznany", "")):
        shown = oznacz_oferte(
            offer,
            plan,
            WynikTworzenia(offer.sku, state, "Sprawdź wynik wysyłki.", ident),
            mozna_utworzyc=True,
        )
        assert not shown.gotowa and "gotowe" not in shown.grupy
    missing = oznacz_oferte(offer, plan, mozna_utworzyc=True, producent_wymagany=True)
    assert not missing.gotowa and "producent" in missing.grupy


def test_zapis_lokalny_wylaczony_nie_zglasza_braku_producenta_i_odswieza_cache(
    qtbot, tmp_path, nowe_szkice_fixture
):
    from PySide6.QtWidgets import QVBoxLayout

    from tests.gui.test_nowe_szkice_allegro import wykonaj
    from tests.integration.test_katalog_uzytkownika import serwis

    service, api, _, session, offer, settings = nowe_szkice_fixture
    local, repo = serwis(tmp_path)
    root = QWidget()
    qtbot.addWidget(root)
    layout = QVBoxLayout(root)
    page = StronaPaczek(None, lambda *a: None, root, allegro_dostepne=True)
    layout.addWidget(page)
    root.show()
    offers = (offer, replace(offer, sku="DRUGI", ean="bad"))
    page._pokaz(offers)
    jobs = []
    dialog = DialogNowychSzkicow(
        root, service, session, offers, lambda *a: jobs.append(a), katalog_uzytkownika=local
    )
    dialog.automatyczny_dobor.setChecked(False)
    dialog.kompletny.setChecked(False)
    dialog.waluta.setCurrentIndex(dialog.waluta.findData("PLN"))
    for i in range(2):
        dialog.ustawienia[i] = settings
    page.centrum.czytaj_kontekst = lambda: (dialog, session)
    page.centrum.osadzenie.osadz(dialog)
    dialog.przygotuj()
    wykonaj(jobs)
    page.centrum.odswiez(wymus=True)
    assert page.centrum.stany[0].status == "Do poprawy"
    before = list(api.calls)
    plans = dialog.plany
    dialog.zapis_lokalny.setChecked(False)
    page.centrum.odswiez()  # Bez wymuszenia: zmiana musi unieważnić cache prezentacji.
    assert page.centrum.stany[0].gotowa
    assert page.centrum.odznaka_wiersza(0)[0] == "Gotowe"
    assert all("producent" not in s.grupy for s in page.centrum.stany)
    assert any(
        name == "Producent lokalny" and text == "Zapis lokalny wyłączony"
        for name, text, _ in page.centrum.stany[0].kontrole
    )
    assert not page.centrum.stany[1].gotowa and "ean" in page.centrum.stany[1].grupy
    dialog.producent_lokalny.setEditText("Zapamiętany")
    page.centrum.odswiez()
    assert any(text == "Zapis lokalny wyłączony" for _, text, _ in page.centrum.stany[0].kontrole)
    dialog.producent_lokalny.setEditText("")
    dialog.zapis_lokalny.setChecked(True)
    page.centrum.odswiez()
    assert not page.centrum.stany[0].gotowa
    assert page.centrum.stany[0].status == "Do poprawy"
    assert dialog.plany is plans and api.calls == before
    assert not local.producenci()
    dialog.reject()


def test_wylaczenie_zapisu_lokalnego_nie_ukrywa_bledu_producenta_allegro(nowe_szkice_fixture):
    offer, settings = nowe_szkice_fixture[4:]
    plan = PlanNowegoSzkicu(
        offer, settings, "test", "test", 1, None, ("Brak producenta produktu Allegro",)
    )
    state = oznacz_oferte(offer, plan, mozna_utworzyc=True, producent_wymagany=False)
    assert not state.gotowa
    assert "Brak producenta produktu Allegro" in state.problemy
    assert "produkt" in state.grupy


def test_proste_statusy_zachowuja_rozroznienie_wyniku(nowe_szkice_fixture):
    from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia

    offer = nowe_szkice_fixture[4]
    for result, label, ident in (
        ("Utworzono szkic", "Szkic zapisany", "123"),
        ("Szkic kompletny", "Szkic zapisany", "123"),
        ("Opublikowane", "Opublikowane", "123"),
        ("Odrzucono", "Błąd wysyłki", ""),
        ("Do poprawy", "Do poprawy", ""),
        ("Szkic do poprawy", "Szkic zapisany", "123"),
        ("Wynik nieznany", "Sprawdź wynik", "123"),
    ):
        state = oznacz_oferte(
            offer, wynik=WynikTworzenia(offer.sku, result, "Szczegóły wyniku", ident)
        )
        assert state.status == label
        assert not state.gotowa
    assert oznacz_oferte(offer).status == "Nie wysłano"
    assert oznacz_oferte(offer, blad_operacji="Błąd sieci").status == "Błąd wysyłki"
