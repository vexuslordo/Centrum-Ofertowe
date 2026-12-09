import csv
from dataclasses import replace

import pytest

from vexlab.adaptery.raport_rabatow_csv import RaportRabatowCSV
from vexlab.przypadki_uzycia.raport_rabatow import (
    EksportujRaportRabatow,
    RaportRabatow,
    WierszRaportuRabatu,
)
from vexlab.rdzen.kontrakty import BladTechniczny


def raport():
    return RaportRabatow(
        "Konto",
        "Sandbox",
        "allegro",
        "brutto",
        "Wybrane",
        (
            WierszRaportuRabatu(
                2,
                "=SKU",
                'Produkt; "żółty"\n' * 50,
                "100.00",
                "10.00",
                "90.00",
                "PLN",
                "Podgląd",
                "",
            ),
            WierszRaportuRabatu(
                7,
                "=SKU",
                "Pominięty",
                "15.123456",
                "",
                "",
                "EUR",
                "Pominięto",
                "Znany szkic; nie wysyłaj ponownie",
            ),
        ),
    )


def test_raport_ma_pelne_pola_powtorzone_sku_i_pominiecia(tmp_path):
    source = raport()
    path = tmp_path / "rabaty.csv"
    result = EksportujRaportRabatow(RaportRabatowCSV()).wykonaj(path, source)
    assert result.wiersze == 2 and result.zabezpieczone_pola == 2
    assert path.read_bytes().startswith(b"\xef\xbb\xbf")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle, delimiter=";"))
    assert len(rows[0]) == 14
    assert rows[1] == [
        "Konto",
        "Sandbox",
        "allegro",
        "brutto",
        "Wybrane",
        "2",
        "'=SKU",
        source.wiersze[0].produkt,
        "100.00",
        "10.00",
        "90.00",
        "PLN",
        "Podgląd",
        "",
    ]
    assert rows[2][5:] == [
        "7",
        "'=SKU",
        "Pominięty",
        "15.123456",
        "",
        "",
        "EUR",
        "Pominięto",
        "Znany szkic; nie wysyłaj ponownie",
    ]
    assert source.wiersze[0].sku == "=SKU"


def test_istniejacy_plik_nie_jest_nadpisywany(tmp_path):
    path = tmp_path / "rabaty.csv"
    path.write_bytes(b"oryginal")
    with pytest.raises(BladTechniczny, match="już istnieje"):
        EksportujRaportRabatow(RaportRabatowCSV()).wykonaj(path, raport())
    assert path.read_bytes() == b"oryginal"


def test_blad_zapisu_sprzata_wlasny_niekompletny_plik(tmp_path, monkeypatch):
    class Awaria:
        def writerow(self, values):
            raise OSError("brak miejsca")

    monkeypatch.setattr(csv, "writer", lambda *a, **kw: Awaria())
    path = tmp_path / "rabaty.csv"
    with pytest.raises(BladTechniczny, match="Nie zapisano"):
        EksportujRaportRabatow(RaportRabatowCSV()).wykonaj(path, raport())
    assert not path.exists()


@pytest.mark.parametrize("wiersze", [(), (raport().wiersze[0], raport().wiersze[0])])
def test_nieprawidlowy_zakres_nie_tworzy_pliku(tmp_path, wiersze):
    path = tmp_path / "rabaty.csv"
    with pytest.raises(BladTechniczny):
        EksportujRaportRabatow(RaportRabatowCSV()).wykonaj(path, replace(raport(), wiersze=wiersze))
    assert not path.exists()
