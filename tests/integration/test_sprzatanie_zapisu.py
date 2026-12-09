from pathlib import Path

import pytest

from vexlab.adaptery.szablony_ofert_json import SzablonyOfertJSON
from vexlab.rdzen.kontrakty import BladTechniczny


def test_blad_sprzatania_nie_maskuje_bledu_zamiany_i_zachowuje_stara_tresc(
    tmp_path, monkeypatch, caplog
):
    store = SzablonyOfertJSON(tmp_path / "templates")
    store.zapisz("bezpieczenstwo", "Test", "Poprzednia treść")
    original = Path.unlink

    def fail_replace(*args):
        raise OSError("Syntetyczna awaria zapisu")

    def fail_cleanup(path, *args, **kwargs):
        if path.name.startswith("tmp"):
            raise PermissionError("Syntetyczna awaria sprzątania")
        return original(path, *args, **kwargs)

    with monkeypatch.context() as m:
        m.setattr("vexlab.adaptery.szablony_ofert_json.os.replace", fail_replace)
        m.setattr(Path, "unlink", fail_cleanup)
        with pytest.raises(BladTechniczny) as exc:
            store.zapisz("bezpieczenstwo", "Test", "Nowa treść")
    assert type(exc.value.__cause__) is OSError
    assert store.lista("bezpieczenstwo") == (("Test", "Poprzednia treść"),)
    assert "Nie usunięto pliku tymczasowego" in caplog.text
    assert "Syntetyczna awaria" not in caplog.text


def test_po_udanej_zamianie_nie_sprzata_nieistniejacego_pliku(tmp_path, monkeypatch):
    store = SzablonyOfertJSON(tmp_path / "templates")
    store.zapisz("bezpieczenstwo", "Test", "Poprzednia treść")
    original = Path.unlink
    calls = []

    def fail_cleanup(path, *args, **kwargs):
        if path.name.startswith("tmp"):
            calls.append(path)
            raise PermissionError("Syntetyczna awaria sprzątania")
        return original(path, *args, **kwargs)

    with monkeypatch.context() as m:
        m.setattr(Path, "unlink", fail_cleanup)
        store.zapisz("bezpieczenstwo", "Test", "Nowa treść")
    assert not calls
    assert store.lista("bezpieczenstwo") == (("Test", "Nowa treść"),)
