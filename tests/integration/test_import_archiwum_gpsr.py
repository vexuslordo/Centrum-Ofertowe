import json
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from zipfile import ZipFile

import pytest
from PySide6.QtGui import QColor, QImage

from vexlab.adaptery.dokumenty_gpsr_sqlite import DokumentyGPSRSQLite
from vexlab.adaptery.katalog_sqlite import KatalogSQLite
from vexlab.adaptery.pliki_gpsr import LokalnePlikiGPSR
from vexlab.przypadki_uzycia.dokumenty_gpsr import DokumentyProducenta
from vexlab.przypadki_uzycia.producenci import DaneProducenta, RejestrProducentow
from vexlab.rdzen.kontrakty import BladTechniczny


@pytest.fixture
def archive(tmp_path, qapp):
    repo = KatalogSQLite(tmp_path / "k.sqlite3")
    reg = RejestrProducentow(repo)
    a, b = [reg.dodaj(DaneProducenta(n)) for n in ("Źródło", "Odbiorca")]
    lib = DokumentyGPSRSQLite(tmp_path / "gpsr.sqlite3")
    s = DokumentyProducenta(repo, lib, LokalnePlikiGPSR())
    p = tmp_path / "plik.png"
    image = QImage(20, 20, QImage.Format.Format_RGB32)
    for i, color in enumerate(("red", "blue")):
        image.fill(QColor(color))
        assert image.save(str(p))
        d = s.dodaj(a.id, p, f"Instrukcja {i}", "Instrukcja")
        if i:
            s.aktywnosc(a.id, d.id, False)
    z = tmp_path / "kopia.zip"
    s.eksportuj(a.id, z)
    return s, a, b, z, reg


def test_eksport_import_zachowuje_oryginaly_stany_daty_i_nie_nadpisuje(archive):
    s, a, b, z, reg = archive
    before = reg.lista()
    plan = s.przygotuj_import(b.id, z)
    assert plan.zrodlo == a.id and not s.lista(b.id, True)
    z.unlink()  # potwierdzenie używa zweryfikowanej kopii w RAM
    assert s.importuj(plan) == 2
    docs = s.lista(b.id, True)
    source = s.lista(a.id, True)
    assert {d.id for d in docs}.isdisjoint(d.id for d in source)

    def fields(d):
        return (d.nazwa, d.typ, d.plik, d.sha256, d.dodano_utc, d.aktywny)

    assert sorted(map(fields, docs)) == sorted(map(fields, source))
    for d in docs:
        src = next(x for x in source if x.sha256 == d.sha256)
        assert s.pobierz(b.id, d.id)[1] == s.pobierz(a.id, src.id)[1]
    s.aktywnosc(b.id, docs[0].id, not docs[0].aktywny)
    changed = s.lista(b.id, True)
    assert s.importuj(plan) == 0 and s.lista(b.id, True) == changed
    assert reg.lista() == before


def test_limit_po_pierwszym_dokumencie_wycofuje_calosc(archive, monkeypatch):
    from vexlab.adaptery import dokumenty_gpsr_sqlite as module

    s, _, b, z, _ = archive
    plan = s.przygotuj_import(b.id, z)
    monkeypatch.setattr(module, "MAX_PRODUCENT", max(len(data) for _, data in plan.dokumenty))
    with pytest.raises(BladTechniczny):
        s.importuj(plan)
    assert not s.lista(b.id, True)


def test_rownolegle_importy_nie_powielaja_dokumentow(archive):
    s, _, b, z, _ = archive
    plan = s.przygotuj_import(b.id, z)
    barrier = Barrier(2)

    def run(_):
        barrier.wait(timeout=5)
        return s.importuj(plan)

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(run, range(2))) == [0, 2]
    assert len(s.lista(b.id, True)) == 2


@pytest.mark.parametrize(
    "change",
    ["version", "sha", "size", "path", "date", "state", "extra", "owner", "duplicate", "format"],
)
def test_uszkodzone_archiwum_nie_zmienia_biblioteki(archive, tmp_path, change):
    s, _, b, z, _ = archive
    with ZipFile(z) as src:
        entries = {n: src.read(n) for n in src.namelist()}
    meta = json.loads(entries["manifest.json"])
    row = meta["dokumenty"][0]
    if change == "version":
        meta["wersja"] = 999
    elif change == "sha":
        row["sha256"] = "0" * 64
    elif change == "size":
        row["rozmiar"] += 1
    elif change == "path":
        row["plik_w_archiwum"] = "../plik.png"
    elif change == "date":
        row["dodano_utc"] = "2026-01-01"
    elif change == "state":
        row["aktywny"] = "false"
    elif change == "extra":
        entries["extra.txt"] = b"extra"
    elif change == "owner":
        row["producent"] = str(b.id)
    elif change == "duplicate":
        meta["dokumenty"].append(row.copy())
    elif change == "format":
        row["format"] = "svg"
    entries["manifest.json"] = json.dumps(meta).encode()
    bad = tmp_path / "bad.zip"
    with ZipFile(bad, "w") as dst:
        for name, data in entries.items():
            dst.writestr(name, data)
    with pytest.raises(BladTechniczny):
        s.przygotuj_import(b.id, bad)
    assert not s.lista(b.id, True)


def test_awaria_sqlite_po_pierwszym_zapisie_wycofuje_import(archive):
    import sqlite3
    from contextlib import closing

    s, _, b, z, _ = archive
    plan = s.przygotuj_import(b.id, z)
    with closing(sqlite3.connect(s.biblioteka.plik)) as c, c:
        c.execute(
            "CREATE TRIGGER przerwanie BEFORE INSERT ON dokumenty "
            "WHEN NEW.producent='" + str(b.id) + "' AND "
            "(SELECT COUNT(*) FROM dokumenty WHERE producent=NEW.producent)=1 "
            "BEGIN SELECT RAISE(ABORT,'test'); END"
        )
    with pytest.raises(BladTechniczny):
        s.importuj(plan)
    assert not s.lista(b.id, True)


@pytest.mark.parametrize(
    "kind", ["duplicate_entry", "symlink", "manifestlimit", "traversal", "too_many"]
)
def test_niedozwolone_wpisy_zip_nie_sa_rozpakowywane(archive, tmp_path, kind):
    from zipfile import ZipInfo

    s, _, b, z, _ = archive
    with ZipFile(z) as src:
        entries = {n: src.read(n) for n in src.namelist()}
    target = tmp_path / "unsafe.zip"
    with ZipFile(target, "w") as dst:
        for name, data in entries.items():
            info = ZipInfo(name)
            if kind == "symlink" and name != "manifest.json":
                info.create_system = 3
                info.external_attr = 0o120777 << 16
            if kind == "manifestlimit" and name == "manifest.json":
                manifest = json.loads(data)
                manifest["uwaga"] = "x" * (256 * 1024)
                data = json.dumps(manifest).encode()
            dst.writestr(info, data)
        if kind == "duplicate_entry":
            with pytest.warns(UserWarning):
                dst.writestr("manifest.json", entries["manifest.json"])
        if kind == "traversal":
            dst.writestr("../outside.txt", b"bad")
        if kind == "too_many":
            for i in range(102):
                dst.writestr(f"extra-{i}", b"")
    with pytest.raises(BladTechniczny):
        s.przygotuj_import(b.id, target)
    assert not s.lista(b.id, True)
    assert not (tmp_path.parent / "outside.txt").exists()
