import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from threading import Barrier
from uuid import UUID
from zipfile import ZipFile

import pytest
from PySide6.QtGui import QColor, QImage, QPainter, QPdfWriter

from vexlab.adaptery.dokumenty_gpsr_sqlite import DokumentyGPSRSQLite
from vexlab.adaptery.katalog_sqlite import KatalogSQLite
from vexlab.adaptery.pliki_gpsr import LokalnePlikiGPSR
from vexlab.przypadki_uzycia.dokumenty_gpsr import DokumentyProducenta
from vexlab.przypadki_uzycia.producenci import DaneProducenta, RejestrProducentow
from vexlab.rdzen.kontrakty import BladTechniczny


@pytest.fixture
def gpsr(tmp_path, qapp):
    repo = KatalogSQLite(tmp_path / "katalog.sqlite3")
    reg = RejestrProducentow(repo)
    a = reg.dodaj(DaneProducenta("Producent testowy"))
    b = reg.dodaj(DaneProducenta("Inny producent"))
    library = DokumentyGPSRSQLite(tmp_path / "gpsr" / "dokumenty.sqlite3")
    service = DokumentyProducenta(repo, library, LokalnePlikiGPSR())
    img = QImage(100, 50, QImage.Format.Format_RGB32)
    img.fill(QColor("#3B82F6"))
    path = tmp_path / "instrukcja.png"
    assert img.save(str(path))
    return service, library, a, b, path, reg


def test_trwala_kopia_duplikat_archiwum_i_producent_bez_zmian(gpsr):
    s, lib, a, _, path, reg = gpsr
    before = reg.lista()
    raw = path.read_bytes()
    d = s.dodaj(a.id, path, "Instrukcja testowa", "Instrukcja")
    assert s.dodaj(a.id, path, "Druga nazwa", "Inny dokument").id == d.id
    path.unlink()
    assert s.pobierz(a.id, d.id)[1] == raw
    assert DokumentyGPSRSQLite(lib.plik).lista(a.id, False) == (d,)
    assert s.liczby() == {a.id: 1}
    s.aktywnosc(a.id, d.id, False)
    assert not s.lista(a.id) and not s.liczby()
    assert s.lista(a.id, True)[0].id == d.id
    s.aktywnosc(a.id, d.id, True)
    assert s.lista(a.id)[0].aktywny and reg.lista() == before
    with closing(sqlite3.connect(lib.plik.parent.parent / "katalog.sqlite3")) as c:
        assert c.execute("PRAGMA user_version").fetchone()[0] == 13


def test_pdf_i_eksport_zawieraja_oryginal_sumy_i_archiwalne(gpsr, tmp_path):
    s, _, a, b, _, _ = gpsr
    p = tmp_path / "instrukcja.pdf"
    writer = QPdfWriter(str(p))
    painter = QPainter(writer)
    painter.drawText(100, 100, "Dokument testowy GPSR")
    painter.end()
    del writer
    raw = p.read_bytes()
    d = s.dodaj(a.id, p, "Dokument", "Informacje bezpieczeństwa")
    s.aktywnosc(a.id, d.id, False)
    target = tmp_path / "kopia.zip"
    s.eksportuj(a.id, target)
    with ZipFile(target) as z:
        assert z.testzip() is None
        meta = json.loads(z.read("manifest.json"))["dokumenty"][0]
        assert meta["id"] == str(d.id) and not meta["aktywny"]
        assert z.read(meta["plik_w_archiwum"]) == raw
        assert meta["sha256"] == d.sha256
    plan = s.przygotuj_import(b.id, target)
    assert s.importuj(plan) == 1
    restored = s.lista(b.id, True)[0]
    assert not restored.aktywny and s.pobierz(b.id, restored.id)[1] == raw
    before = target.read_bytes()
    with pytest.raises(BladTechniczny):
        s.eksportuj(a.id, target)
    assert target.read_bytes() == before


def test_izolacja_id_producenta_i_brak_nieistniejacego(gpsr):
    s, _, a, b, path, _ = gpsr
    d = s.dodaj(a.id, path, "Test", "Instrukcja")
    assert not s.lista(b.id)
    with pytest.raises(BladTechniczny):
        s.pobierz(b.id, d.id)
    with pytest.raises(BladTechniczny):
        s.aktywnosc(b.id, d.id, False)
    with pytest.raises(BladTechniczny):
        s.dodaj(UUID(int=999), path, "Test", "Instrukcja")


def test_rownolegle_dodanie_nie_powiela_pliku(gpsr):
    s, _, a, _, path, _ = gpsr
    barrier = Barrier(2)

    def add(_):
        barrier.wait(timeout=5)
        return s.dodaj(a.id, path, "Test", "Instrukcja")

    with ThreadPoolExecutor(max_workers=2) as pool:
        docs = list(pool.map(add, range(2)))
    assert docs[0].id == docs[1].id and len(s.lista(a.id)) == 1


def test_limit_z_archiwum_i_brak_czesciowego_zapisu(gpsr, monkeypatch):
    from vexlab.adaptery import dokumenty_gpsr_sqlite as module

    s, _, a, _, path, _ = gpsr
    monkeypatch.setattr(module, "MAX_PRODUCENT", 1)
    with pytest.raises(BladTechniczny):
        s.dodaj(a.id, path, "Test", "Instrukcja")
    assert not s.lista(a.id, True)


def test_uszkodzenie_blokuje_podglad_i_eksport_bez_automatycznej_naprawy(gpsr, tmp_path):
    s, lib, a, _, path, _ = gpsr
    d = s.dodaj(a.id, path, "Test", "Instrukcja")
    with closing(sqlite3.connect(lib.plik)) as c, c:
        c.execute("UPDATE dokumenty SET dane=? WHERE id=?", (b"x" * d.rozmiar, str(d.id)))
    with pytest.raises(BladTechniczny):
        s.pobierz(a.id, d.id)
    with pytest.raises(BladTechniczny):
        s.eksportuj(a.id, tmp_path / "bad.zip")
    assert not (tmp_path / "bad.zip").exists()


@pytest.mark.parametrize(
    "content", [b"bad", b"%PDF-1.7\nnot a PDF\n%%EOF", b"<svg/>", b"x" * (10 * 1024 * 1024 + 1)]
)
def test_nieprawidlowy_plik_nie_trafia_do_biblioteki(gpsr, content):
    s, _, a, _, path, _ = gpsr
    path.write_bytes(content)
    with pytest.raises(BladTechniczny):
        s.dodaj(a.id, path, "Test", "Instrukcja")
    assert not s.lista(a.id, True)


def test_rownolegle_rozne_pliki_nie_przekraczaja_limitu(gpsr, monkeypatch):
    from vexlab.adaptery import dokumenty_gpsr_sqlite as module
    from vexlab.przypadki_uzycia.dokumenty_gpsr import PlikGPSR

    _, lib, a, _, _, _ = gpsr
    monkeypatch.setattr(module, "MAX_PRODUCENT", 3)
    barrier = Barrier(2)

    def add(i):
        barrier.wait(timeout=5)
        try:
            return lib.dodaj(a.id, "Test", "Instrukcja", PlikGPSR("x.png", "png", bytes([i]) * 2))
        except BladTechniczny:
            return None

    with ThreadPoolExecutor(max_workers=2) as pool:
        result = list(pool.map(add, (1, 2)))
    assert sum(d is not None for d in result) == 1
    assert len(lib.lista(a.id, True)) == 1


def test_limit_calej_biblioteki_obejmuje_archiwum(gpsr, monkeypatch):
    from vexlab.adaptery import dokumenty_gpsr_sqlite as module

    s, _, a, b, path, _ = gpsr
    d = s.dodaj(a.id, path, "Test", "Instrukcja")
    s.aktywnosc(a.id, d.id, False)
    monkeypatch.setattr(module, "MAX_BIBLIOTEKA", d.rozmiar)
    with pytest.raises(BladTechniczny):
        s.dodaj(b.id, path, "Test", "Instrukcja")
    assert not s.lista(b.id, True)
    assert len(s.lista(a.id, True)) == 1


def test_nieznany_schemat_biblioteki_nie_jest_nadpisywany(gpsr):
    _, lib, a, _, _, _ = gpsr
    lib.lista(a.id, True)
    with closing(sqlite3.connect(lib.plik)) as c, c:
        c.execute("PRAGMA user_version=999")
    before = lib.plik.read_bytes()
    with pytest.raises(BladTechniczny, match="wersja"):
        lib.lista(a.id, True)
    assert lib.plik.read_bytes() == before


def test_zapis_oryginalu_archiwalnego_bez_nadpisania_i_zmiany_bazy(gpsr, tmp_path):
    s, _, a, b, path, reg = gpsr
    raw = path.read_bytes()
    d = s.dodaj(a.id, path, "Dokument", "Instrukcja")
    s.aktywnosc(a.id, d.id, False)
    path.unlink()
    before = s.lista(a.id, True), reg.lista()
    target = tmp_path / "kopia.png"
    s.zapisz_plik(a.id, d.id, target)
    assert target.read_bytes() == raw
    with pytest.raises(BladTechniczny):
        s.zapisz_plik(a.id, d.id, target)
    assert target.read_bytes() == raw
    with pytest.raises(BladTechniczny):
        s.zapisz_plik(b.id, d.id, tmp_path / "obcy.png")
    assert not (tmp_path / "obcy.png").exists()
    assert (s.lista(a.id, True), reg.lista()) == before


def test_zapis_wlasnego_niepelnego_pliku_sprzata_po_bledzie(tmp_path, monkeypatch):
    from pathlib import Path

    target = tmp_path / "partial.png"
    original = Path.open

    class BrokenOutput:
        def __enter__(self):
            self.output = original(target, "xb")
            return self

        def write(self, data):
            self.output.write(data[:2])
            raise OSError("test zapisu")

        def __exit__(self, *args):
            self.output.close()

    monkeypatch.setattr(Path, "open", lambda *args, **kwargs: BrokenOutput())
    with pytest.raises(BladTechniczny):
        LokalnePlikiGPSR().zapisz(target, b"oryginal")
    assert not target.exists()
