from copy import deepcopy
from pathlib import Path

import pytest

from tests.integration.test_powiazania_rozmow import serwis
from tests.integration.test_zamowienia_allegro import raw
from vexlab.adaptery.szablony_ofert_json import SzablonyOfertJSON
from vexlab.gui.produkty_karty_zamowienia import suma_pozycji
from vexlab.kanaly.zamowienia_allegro import mapuj_zamowienie


def test_awaria_sprzatania_maskuje_klasyfikowany_blad_zapisu(tmp_path, monkeypatch):
    store = SzablonyOfertJSON(tmp_path / "templates")
    store.zapisz("bezpieczenstwo", "Test", "Wartość poprzednia")
    original = Path.unlink

    def fail_replace(*args):
        raise OSError("syntetyczna awaria zamiany pliku")

    def fail_cleanup(path, *args, **kwargs):
        if path.name.startswith("tmp"):
            raise PermissionError("syntetyczna odmowa sprzątania")
        return original(path, *args, **kwargs)

    with monkeypatch.context() as m:
        m.setattr("vexlab.adaptery.szablony_ofert_json.os.replace", fail_replace)
        m.setattr(Path, "unlink", fail_cleanup)
        with pytest.raises(PermissionError):
            store.zapisz("bezpieczenstwo", "Test", "Wartość nowa")
    assert store.lista("bezpieczenstwo") == (("Test", "Wartość poprzednia"),)
    print(
        "Potwierdzone: PermissionError w finally zastępuje BladTechniczny; stary szablon zachowany."
    )


def test_odlaczenie_jest_odwracane_przez_nastepne_auto_dopasowanie(tmp_path):
    uc, api, repo, session, thread = serwis(tmp_path)
    uc.dopasuj_automatycznie(session, thread)
    uc.odlacz(session, thread, api.row.id)
    assert uc.lista(session, thread) == ()
    uc.dopasuj_automatycznie(session, thread)
    assert len(uc.lista(session, thread)) == 1
    print(
        "Potwierdzone: kolejna automatyczna synchronizacja odtwarza "
        "ręcznie usunięte powiązanie bez pomin."
    )


@pytest.mark.parametrize("amount", ["1e2", "0.1234567"])
def test_zaakceptowana_cena_api_nie_daje_wartosci_pozycji(amount):
    data = deepcopy(raw())
    data["lineItems"][0]["price"]["amount"] = amount
    row = mapuj_zamowienie(data)
    assert suma_pozycji(row.pozycje[0].cena, row.pozycje[0].ilosc) == "—"
    print("Rozbieżność kontraktu ceny:", amount, "przyjęte przez mapper, brak wartości pozycji.")


def test_blad_sprzatania_po_sukcesie_zapisu(tmp_path, monkeypatch):
    store = SzablonyOfertJSON(tmp_path / "templates")
    store.zapisz("bezpieczenstwo", "Test", "Wartość poprzednia")
    original = Path.unlink

    def fail_cleanup(path, *args, **kwargs):
        if path.name.startswith("tmp"):
            raise PermissionError("syntetyczna odmowa sprzątania")
        return original(path, *args, **kwargs)

    with monkeypatch.context() as m:
        m.setattr(Path, "unlink", fail_cleanup)
        with pytest.raises(PermissionError):
            store.zapisz("bezpieczenstwo", "Test", "Wartość nowa")
    assert store.lista("bezpieczenstwo") == (("Test", "Wartość nowa"),)
    print("Potwierdzone: zapis się udał, lecz finally zwróciło błąd do wywołującego.")
