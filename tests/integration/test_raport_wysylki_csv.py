import csv

import pytest

from vexlab.adaptery.raport_wysylki_csv import RaportWysylkiCSV
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia
from vexlab.przypadki_uzycia.raport_wysylki import EksportujWynikiSzkicow, KontekstRaportu
from vexlab.rdzen.kontrakty import BladTechniczny


def test_pelne_pola_csv_i_ochrona_formul(tmp_path):
    path = tmp_path / "wyniki.csv"
    reason = 'Pełny powód; "różnica"\n' * 100
    row = WynikTworzenia("\ufeff =SKU", "Sprawdź wynik", reason, "123")
    result = EksportujWynikiSzkicow(RaportWysylkiCSV()).wykonaj(
        path, (row,), KontekstRaportu("konto", "testowy")
    )
    assert path.read_bytes().startswith(b"\xef\xbb\xbf")
    with path.open(encoding="utf-8-sig", newline="") as source:
        data = list(csv.reader(source, delimiter=";"))
    assert data[1] == ["konto", "testowy", "'\ufeff =SKU", "Sprawdź wynik", "123", reason]
    assert result.wiersze == 1 and result.zabezpieczone_pola == 1
    assert row.sku == "\ufeff =SKU"


def test_istniejacy_plik_nie_jest_nadpisywany(tmp_path):
    path = tmp_path / "wyniki.csv"
    path.write_bytes(b"oryginal")
    with pytest.raises(BladTechniczny, match="już istnieje"):
        EksportujWynikiSzkicow(RaportWysylkiCSV()).wykonaj(
            path, (WynikTworzenia("SKU", "Stan", "Powód"),), KontekstRaportu("", "")
        )
    assert path.read_bytes() == b"oryginal"


def test_pusty_zakres_nie_tworzy_pliku(tmp_path):
    path = tmp_path / "wyniki.csv"
    with pytest.raises(BladTechniczny, match="Brak zaznaczonych"):
        EksportujWynikiSzkicow(RaportWysylkiCSV()).wykonaj(path, (), KontekstRaportu("", ""))
    assert not path.exists()


def test_blad_zapisu_usuwa_wlasny_niekompletny_plik(tmp_path, monkeypatch):
    path = tmp_path / "wyniki.csv"

    class UszkodzonyZapis:
        def writerow(self, values):
            raise OSError("brak miejsca")

    monkeypatch.setattr(csv, "writer", lambda *a, **kw: UszkodzonyZapis())
    with pytest.raises(BladTechniczny, match="Nie zapisano"):
        EksportujWynikiSzkicow(RaportWysylkiCSV()).wykonaj(
            path, (WynikTworzenia("SKU", "Stan", "Powód"),), KontekstRaportu("", "")
        )
    assert not path.exists()
