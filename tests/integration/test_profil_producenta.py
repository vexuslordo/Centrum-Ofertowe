"""Izolowane migracje i atomowy profil — bez bazy użytkownika."""

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier
from uuid import UUID

import pytest

from vexlab.adaptery.katalog_sqlite import KatalogSQLite
from vexlab.przypadki_uzycia.producenci import DaneProducenta, RejestrProducentow
from vexlab.rdzen.kontrakty import BladTechniczny

PID = UUID(int=1)
PROD = UUID(int=2)


def baza12(tmp_path):
    p = tmp_path / "katalog.sqlite3"
    with closing(sqlite3.connect(p)) as c, c:
        c.executescript((Path(__file__).parents[1] / "fixtures/schemat_12.sql").read_text())
        c.execute("INSERT INTO producenci VALUES (?,?,?,?,?)", (str(PID), "Dawny", 1, 4, ""))
        c.execute(
            "INSERT INTO produkty (id,nazwa,sku,sku_klucz,opis,wersja,producent_id,ean) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (str(PROD), "Produkt", "TEST-1", "test-1", "Opis", 7, str(PID), ""),
        )
    return p


def stan(p):
    with closing(sqlite3.connect(p)) as c, c:
        return (
            c.execute("PRAGMA user_version").fetchone()[0],
            c.execute("SELECT * FROM produkty").fetchall(),
            c.execute("SELECT * FROM producenci").fetchall(),
            c.execute("SELECT wersja,suma_sha256 FROM migracje ORDER BY wersja").fetchall(),
        )


def test_12_do_13_zachowuje_dane_sumy_kopie_i_restart(tmp_path):
    p = baza12(tmp_path)
    before = stan(p)
    repo = KatalogSQLite(p)
    (dto,) = RejestrProducentow(repo).lista()
    assert dto.id == PID and dto.wersja == 4
    assert not any((dto.kraj, dto.email, dto.telefon, dto.logo, dto.aktualizacja_utc))
    after = stan(p)
    assert after[0] == 13 and after[1:3] == before[1:3]
    assert after[3][:-1] == before[3]
    (backup,) = (tmp_path / "kopie_migracji").glob("*.sqlite3")
    assert stan(backup) == before
    assert RejestrProducentow(KatalogSQLite(p)).lista() == [dto]
    assert len(list((tmp_path / "kopie_migracji").glob("*.sqlite3"))) == 1
    assert repo.liczby_produktow_producentow() == {PID: 1}


@pytest.mark.parametrize("awaria", ["kopia", "ddl"])
def test_awaria_kopii_lub_ddl_wycofuje_migracje(tmp_path, monkeypatch, awaria):
    from vexlab.adaptery import profil_producenta_sqlite as migration

    p = baza12(tmp_path)
    before = stan(p)
    if awaria == "kopia":

        def fail(self):
            raise BladTechniczny("Brak miejsca na kopię")

        monkeypatch.setattr(KatalogSQLite, "_kopia_przed_migracja", fail)
    else:
        monkeypatch.setattr(migration, "MIGRACJA_13", (*migration.MIGRACJA_13, "INVALID SQL"))
    with pytest.raises(BladTechniczny):
        RejestrProducentow(KatalogSQLite(p)).lista()
    assert stan(p) == before
    with closing(sqlite3.connect(p)) as c, c:
        assert not c.execute(
            "SELECT 1 FROM sqlite_master WHERE name='profile_producentow'"
        ).fetchall()


def test_rownolegle_otwarcie_wykonuje_jedna_migracje_i_kopie(tmp_path):
    p = baza12(tmp_path)
    barrier = Barrier(2)

    def read(_):
        barrier.wait(timeout=5)
        return RejestrProducentow(KatalogSQLite(p)).lista()

    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(read, range(2)))
    assert rows[0] == rows[1]
    assert len(list((tmp_path / "kopie_migracji").glob("*.sqlite3"))) == 1
    assert [v for v, _ in stan(p)[3]] == list(range(1, 14))


def test_trwalosc_czesciowa_stara_edycja_i_jawne_wyczyszczenie(tmp_path):
    p = tmp_path / "nowa.sqlite3"
    service = RejestrProducentow(KatalogSQLite(p))
    a = service.dodaj(
        DaneProducenta("Test", kraj="pl", email="a@example.test", telefon="+48 123 456 789")
    )
    assert a.kraj == "PL" and a.aktualizacja_utc
    b = service.edytuj(a.id, a.wersja, DaneProducenta("Nowa nazwa"))
    assert (b.kraj, b.email, b.telefon) == (a.kraj, a.email, a.telefon)
    assert RejestrProducentow(KatalogSQLite(p)).lista() == [b]
    c = service.edytuj(
        b.id, b.wersja, DaneProducenta("Nowa nazwa", kraj="", email="", telefon="", logo=b"")
    )
    assert not any((c.kraj, c.email, c.telefon, c.logo))
    assert c.id == a.id and c.wersja == a.wersja + 2
    assert not (tmp_path / "kopie_migracji").exists()


def test_blad_profilu_wycofuje_takze_nazwe_i_wersje(tmp_path):
    p = tmp_path / "k.sqlite3"
    service = RejestrProducentow(KatalogSQLite(p))
    a = service.dodaj(DaneProducenta("Przed", kraj="PL"))
    with closing(sqlite3.connect(p)) as c, c:
        c.execute(
            "CREATE TRIGGER awaria BEFORE UPDATE ON profile_producentow "
            "BEGIN SELECT RAISE(ABORT,'test'); END"
        )
    with pytest.raises(BladTechniczny):
        service.edytuj(a.id, a.wersja, DaneProducenta("Po", kraj="GB"))
    assert service.lista() == [a]


@pytest.mark.parametrize("awaria", ["suma", "tabela"])
def test_nieprawidlowy_schemat13_nie_jest_automatycznie_naprawiany(tmp_path, awaria):
    p = baza12(tmp_path)
    service = RejestrProducentow(KatalogSQLite(p))
    service.lista()
    with closing(sqlite3.connect(p)) as c, c:
        if awaria == "suma":
            c.execute("UPDATE migracje SET suma_sha256='inna' WHERE wersja=13")
        else:
            c.execute("DROP TABLE profile_producentow")
    before = stan(p)
    with pytest.raises(BladTechniczny):
        service.lista()
    assert stan(p) == before


def test_konflikt_tabeli_przed_migracja_nie_usuwa_istniejacych_danych(tmp_path):
    p = baza12(tmp_path)
    with closing(sqlite3.connect(p)) as c, c:
        c.execute("CREATE TABLE profile_producentow (dane TEXT)")
        c.execute("INSERT INTO profile_producentow VALUES ('zachowaj')")
    before = stan(p)
    with pytest.raises(BladTechniczny):
        RejestrProducentow(KatalogSQLite(p)).lista()
    assert stan(p) == before
    with closing(sqlite3.connect(p)) as c:
        assert c.execute("SELECT dane FROM profile_producentow").fetchall() == [("zachowaj",)]
