import os
import sqlite3
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import pytest

from vexlab.adaptery.katalog_sqlite import KatalogSQLite
from vexlab.adaptery.retencja_kopii import ogranicz_kopie
from vexlab.domena.produkt import Produkt
from vexlab.rdzen.kontrakty import BladTechniczny


def repozytorium(tmp_path):
    repo = KatalogSQLite(tmp_path / "katalog.sqlite3")
    repo.dodaj(Produkt(uuid4(), "Test", "TEST"))
    return repo


def test_limit_jest_wspolny_dla_roznych_operacji_i_odtwarzalny(tmp_path):
    repo = repozytorium(tmp_path)
    kopie = []
    for nr, folder in enumerate(
        [
            "kopie_szkicow",
            "kopie_cennikow",
            "kopie_katalogu_uzytkownika",
            "kopie_zdjec",
            "kopie_usuwania",
            "kopie_szkicow",
        ]
    ):
        kopie.append(repo._kopia_spojna(folder))
        # Odstęp sekundowy jest rozróżnialny także na systemie plików Windows.
        czas = 1_600_000_000 + nr
        os.utime(kopie[-1], (czas, czas))
    assert [p.exists() for p in kopie] == [False, False, False, True, True, True]
    for plik in kopie[-3:]:
        with closing(sqlite3.connect(plik.as_uri() + "?mode=ro", uri=True)) as conn:
            assert conn.execute("PRAGMA integrity_check").fetchone() == ("ok",)
            assert conn.execute("SELECT sku FROM produkty").fetchall() == [("TEST",)]
    assert repo.wyszukaj("")[0].sku == "TEST"


def test_reczne_obce_pliki_dzienniki_i_inna_baza_pozostaja(tmp_path):
    repo = repozytorium(tmp_path)
    folder = tmp_path / "kopie_szkicow"
    folder.mkdir()
    reczna = folder / "moja-kopia.sqlite3"
    repo.wykonaj_kopie(reczna)
    inna = folder / f"inna-baza-schemat-12-{uuid4().hex}.sqlite3"
    repo.wykonaj_kopie(inna)
    niedokonczona = folder / f"katalog-schemat-12-{uuid4().hex}.sqlite3"
    niedokonczona.write_bytes(b"")
    dziennik = Path(str(niedokonczona) + "-journal")
    dziennik.write_bytes(b"test")
    stare = repo._kopia_spojna("kopie_szkicow")
    dziennik_starej = Path(str(stare) + "-journal")
    dziennik_starej.write_bytes(b"test")
    pliki = [reczna, inna, niedokonczona, dziennik, stare, dziennik_starej]
    przed = {p: p.read_bytes() for p in pliki}
    baza = repo.plik.read_bytes()
    for _ in range(5):
        repo._kopia_spojna("kopie_cennikow")
    assert {p: p.read_bytes() for p in pliki} == przed
    assert repo.plik.read_bytes() == baza


def test_blad_nowej_kopii_nie_usuwa_starych(tmp_path, monkeypatch):
    repo = repozytorium(tmp_path)
    kopie = [repo._kopia_spojna("kopie_szkicow") for _ in range(3)]
    przed = {p: p.read_bytes() for p in kopie}

    def brak_miejsca(*args, **kwargs):
        raise OSError("Brak miejsca")

    monkeypatch.setattr(Path, "open", brak_miejsca)
    with pytest.raises(OSError):
        repo._kopia_spojna("kopie_szkicow")
    monkeypatch.undo()
    assert {p: p.read_bytes() for p in kopie} == przed


def test_blad_integralnosci_nowej_kopii_nie_uruchamia_retencji(tmp_path):
    repo = repozytorium(tmp_path)
    kopie = [repo._kopia_spojna("kopie_szkicow") for _ in range(3)]
    original = sqlite3.connect

    class Uszkodzona(sqlite3.Connection):
        def execute(self, sql, *args):
            if sql == "PRAGMA integrity_check":
                return super().execute("SELECT 'uszkodzona'")
            return super().execute(sql, *args)

    def polacz(plik, *args, **kwargs):
        if Path(plik).parent.name == "kopie_cennikow":
            kwargs["factory"] = Uszkodzona
        return original(plik, *args, **kwargs)

    with (
        patch("vexlab.adaptery.katalog_sqlite.sqlite3.connect", side_effect=polacz),
        pytest.raises(BladTechniczny, match="integralności"),
    ):
        repo._kopia_spojna("kopie_cennikow")
    assert all(p.exists() for p in kopie)
    assert not list((tmp_path / "kopie_cennikow").glob("*.sqlite3"))


def test_brak_trzech_poprawnych_nie_usuwa_zadnej_kopii(tmp_path):
    repo = repozytorium(tmp_path)
    pierwsza = repo._kopia_spojna("kopie_szkicow")
    druga = repo._kopia_spojna("kopie_szkicow")
    druga.write_bytes(b"SQLite format 3\x00" + b"uszkodzona")
    trzecia = repo._kopia_spojna("kopie_szkicow")
    assert all(p.exists() for p in (pierwsza, druga, trzecia))


def test_blad_usuniecia_nie_blokuje_nowej_poprawnej_kopii(tmp_path, monkeypatch, caplog):
    repo = repozytorium(tmp_path)
    for _ in range(3):
        repo._kopia_spojna("kopie_szkicow")

    def odmowa(*args, **kwargs):
        raise PermissionError("prywatna ścieżka")

    monkeypatch.setattr(Path, "unlink", odmowa)
    nowa = repo._kopia_spojna("kopie_szkicow")
    assert nowa.exists()
    assert "Nie usunięto" in caplog.text and "prywatna" not in caplog.text


def test_symlink_folderu_nie_jest_sprzatany(tmp_path):
    repo = repozytorium(tmp_path)
    inne = tmp_path / "poza"
    inne.mkdir()
    kopia = inne / f"katalog-schemat-12-{uuid4().hex}.sqlite3"
    repo.wykonaj_kopie(kopia)
    (tmp_path / "kopie_cennikow").symlink_to(inne, target_is_directory=True)
    for _ in range(4):
        repo._kopia_spojna("kopie_szkicow")
    assert kopia.exists()


def test_cofniecie_zegara_nie_usuwa_wlasnie_utworzonej_kopii(tmp_path):
    repo = repozytorium(tmp_path)
    for _ in range(3):
        plik = repo._kopia_spojna("kopie_szkicow")
        os.utime(plik, ns=(4_000_000_000_000_000_000,) * 2)
    nowa = repo._kopia_spojna("kopie_szkicow")
    ogranicz_kopie(repo.plik, nowa)
    assert nowa.exists()
    assert len(list((tmp_path / "kopie_szkicow").glob("*.sqlite3"))) == 3


def test_kopie_bazy_w_trybie_wal_nie_wymagaja_dziennikow(tmp_path):
    repo = repozytorium(tmp_path)
    with closing(sqlite3.connect(repo.plik)) as conn:
        assert conn.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",)
    kopie = [repo._kopia_spojna("kopie_szkicow") for _ in range(5)]
    assert sum(p.exists() for p in kopie) == 3
    assert not list((tmp_path / "kopie_szkicow").glob("*-wal"))
    assert not list((tmp_path / "kopie_szkicow").glob("*-shm"))


def test_zmieniona_stara_kopia_nie_jest_usuwana(tmp_path, monkeypatch):
    from vexlab.adaptery import retencja_kopii

    repo = repozytorium(tmp_path)
    kopie = [repo._kopia_spojna("kopie_szkicow") for _ in range(3)]
    original = retencja_kopii._sprawna

    def sprawdz(plik):
        # Inny proces zmienił plik po utworzeniu listy kandydatów.
        os.utime(kopie[0], ns=(1, 1))
        return original(plik)

    monkeypatch.setattr(retencja_kopii, "_sprawna", sprawdz)
    repo._kopia_spojna("kopie_cennikow")
    assert kopie[0].exists()
