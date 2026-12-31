"""Zewnętrzny punkt składania GUI, katalogu i jawnej diagnostyki CLI."""

import argparse
import json
import sys
from importlib.metadata import version
from pathlib import Path
from uuid import uuid4

from vexlab.adaptery.powiazania_rozmow_sqlite import PowiazaniaRozmowSQLite
from vexlab.adaptery.srodowisko import CzytnikWersjiSystemowych, ZegarSystemowy
from vexlab.przypadki_uzycia.diagnostyka import DiagnozujSrodowisko
from vexlab.przypadki_uzycia.powiazania_rozmow import PowiazZamowienieRozmowy
from vexlab.rdzen.kontrakty import BladTechniczny, IdKorelacji


def zloz_diagnostyke() -> DiagnozujSrodowisko:
    return DiagnozujSrodowisko(ZegarSystemowy(), CzytnikWersjiSystemowych())


def uruchom_gui(katalog_danych: Path | None = None) -> int:
    # Jawne importy dopiero dla startu GUI; diagnostyka nie uruchamia Qt.
    from PySide6.QtCore import QSettings, QStandardPaths
    from PySide6.QtWidgets import QApplication, QMessageBox

    from vexlab.adaptery.allegro_http import CzasSystemowy, HTTPSAllegro
    from vexlab.adaptery.archiwum_produktow import ArchiwumProduktowZIP
    from vexlab.adaptery.cenniki_sqlite import CennikiSQLite
    from vexlab.adaptery.czytnik_importu import CzytnikTabel
    from vexlab.adaptery.dokumenty_gpsr_sqlite import DokumentyGPSRSQLite
    from vexlab.adaptery.domyslne_ofert_json import DomyslneOfertJSON
    from vexlab.adaptery.dziennik_cen_allegro import DziennikCenSQLite
    from vexlab.adaptery.dziennik_presta import DziennikPrestaSQLite
    from vexlab.adaptery.eksport_csv import EksportCSV
    from vexlab.adaptery.eksport_zamowien_csv import EksportZamowienCSV
    from vexlab.adaptery.import_sqlite import ImportSQLite
    from vexlab.adaptery.katalog_sqlite import KatalogSQLite
    from vexlab.adaptery.katalog_uzytkownika_sqlite import KatalogUzytkownikaSQLite
    from vexlab.adaptery.logo_producenta import LokalneLogoProducenta
    from vexlab.adaptery.paczki_zip import CzytnikZIP, ProfileJSON
    from vexlab.adaptery.pamiec_profili import PamiecProfiliJSON
    from vexlab.adaptery.pamiec_przygotowania import PamiecPrzygotowaniaJSON
    from vexlab.adaptery.pasek_tytulu import zainstaluj_pasek_tytulu
    from vexlab.adaptery.pliki_gpsr import LokalnePlikiGPSR
    from vexlab.adaptery.podglad_zdjec import ObrazHTTPS
    from vexlab.adaptery.porownanie_cen_csv import EksportPorownaniaCenCSV
    from vexlab.adaptery.preferencje import PreferencjeQt, nazwa_uzytkownika_systemu
    from vexlab.adaptery.prestashop_http import HTTPSPresta
    from vexlab.adaptery.profile_cennikow_json import ProfileCennikowJSON
    from vexlab.adaptery.propozycje_szkicow_json import PropozycjeJSON
    from vexlab.adaptery.raport_rabatow_csv import RaportRabatowCSV
    from vexlab.adaptery.raport_wysylki_csv import RaportWysylkiCSV
    from vexlab.adaptery.rejestr_tworzenia_allegro import RejestrTworzeniaJSON
    from vexlab.adaptery.rejestr_zapisow_allegro import RejestrZapisowJSON
    from vexlab.adaptery.sekrety_allegro import DPAPIWindows, SekretyAllegro
    from vexlab.adaptery.sekrety_prestashop import SekretyPresta
    from vexlab.adaptery.srodowisko_gt import SrodowiskoGTWindows
    from vexlab.adaptery.szkice_sqlite import SzkiceSQLite
    from vexlab.adaptery.zapis_presta_http import HTTPSZapisPresta
    from vexlab.adaptery.zdjecia_lokalne import LokalneZdjecia
    from vexlab.adaptery.zdjecia_seryjne_sqlite import MagazynZdjecSeryjnychSQLite
    from vexlab.adaptery.zdjecia_shopify import TransportHTTPS, ZdjeciaShopify
    from vexlab.gui.okno import OknoVexLab
    from vexlab.kanaly.aktualizacja_cen_allegro import CenyAllegroAPI
    from vexlab.kanaly.aktualizacja_paczki_allegro import AktualizacjaPaczkiAPI
    from vexlab.kanaly.edycja_ofert_allegro import EdycjaOfertAPI
    from vexlab.kanaly.nowe_szkice_allegro import NoweSzkiceAPI
    from vexlab.kanaly.prestashop import PrestaAPI
    from vexlab.kanaly.szkice_presta import SzkicePrestaAPI
    from vexlab.kanaly.zamowienia_allegro import ZamowieniaAllegroAPI
    from vexlab.kanaly.zamowienia_presta import ZamowieniaPrestaAPI
    from vexlab.kanaly.zapis_szkicu_allegro import ZapisSzkicuAPI
    from vexlab.przypadki_uzycia.aktualizacja_cen_allegro import AktualizujCenyAllegro
    from vexlab.przypadki_uzycia.aktualizacja_paczki_allegro import AktualizujPaczkeAllegro
    from vexlab.przypadki_uzycia.allegro import PolaczAllegro
    from vexlab.przypadki_uzycia.cenniki import BibliotekaCennikow
    from vexlab.przypadki_uzycia.dashboard import Dashboard
    from vexlab.przypadki_uzycia.dokumenty_gpsr import DokumentyProducenta
    from vexlab.przypadki_uzycia.domyslne_ofert import DomyslneNowychOfert
    from vexlab.przypadki_uzycia.duplikaty_allegro import SprawdzDuplikatyAllegro
    from vexlab.przypadki_uzycia.edycja_ofert_allegro import EdytujOfertyAllegro
    from vexlab.przypadki_uzycia.eksport import EksportujKatalog
    from vexlab.przypadki_uzycia.galeria import GaleriaProduktow
    from vexlab.przypadki_uzycia.importowanie import ImportujProdukty
    from vexlab.przypadki_uzycia.katalog import KatalogProduktow
    from vexlab.przypadki_uzycia.katalog_uzytkownika import KatalogUzytkownika
    from vexlab.przypadki_uzycia.media import PobierzZdjecia
    from vexlab.przypadki_uzycia.nowe_szkice_allegro import NoweSzkiceAllegro
    from vexlab.przypadki_uzycia.oferta_z_produktu import PrzygotujOferteZProduktu
    from vexlab.przypadki_uzycia.paczki_ofert import PodgladPaczek
    from vexlab.przypadki_uzycia.podglad_zdjec import PodgladZdjec
    from vexlab.przypadki_uzycia.porownanie_cen_allegro import PorownajCennikAllegro
    from vexlab.przypadki_uzycia.powloka import PowlokaAplikacji
    from vexlab.przypadki_uzycia.prestashop import PolaczPresta
    from vexlab.przypadki_uzycia.producenci import RejestrProducentow, WczytajLogoProducenta
    from vexlab.przypadki_uzycia.profile_cennikow import ProfileCennikow
    from vexlab.przypadki_uzycia.propozycje_szkicow import PropozycjeSzkicow
    from vexlab.przypadki_uzycia.raport_rabatow import EksportujRaportRabatow
    from vexlab.przypadki_uzycia.raport_wysylki import EksportujWynikiSzkicow
    from vexlab.przypadki_uzycia.srodowisko_gt import SprawdzSrodowiskoGT
    from vexlab.przypadki_uzycia.szkice import SzkiceOfert
    from vexlab.przypadki_uzycia.szkice_presta import WyslijProduktyPresta
    from vexlab.przypadki_uzycia.wznowienie_paczki import WznowieniePaczki
    from vexlab.przypadki_uzycia.zamowienia_allegro import OdczytajZamowieniaAllegro
    from vexlab.przypadki_uzycia.zamowienia_presta import OdczytajZamowieniaPresta
    from vexlab.przypadki_uzycia.zapis_szkicu_allegro import ZapiszSzkicAllegro
    from vexlab.przypadki_uzycia.zdjecia_seryjne import PobierzZdjeciaSeryjnie

    app = QApplication(sys.argv)
    app.setApplicationName("VexLab")
    app.setOrganizationName("VexLab")
    app.setApplicationVersion(version("vexlab"))
    zainstaluj_pasek_tytulu(app)
    if katalog_danych is None:
        katalog_danych = Path(
            QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation)
        )
    try:
        powloka = PowlokaAplikacji(
            PreferencjeQt(
                QSettings(str(katalog_danych / "preferencje.ini"), QSettings.Format.IniFormat)
            ),
            nazwa_uzytkownika_systemu(),
            app.applicationVersion(),
        )
    except BladTechniczny as blad:
        QMessageBox.critical(None, "VexLab — błąd uruchomienia", str(blad))
        return 1
    repozytorium = KatalogSQLite(katalog_danych / "katalog.sqlite3")
    importer = ImportujProdukty(CzytnikTabel(), ImportSQLite(repozytorium.plik), repozytorium)
    media = PobierzZdjecia(ZdjeciaShopify(TransportHTTPS()))
    api_allegro = ZapisSzkicuAPI(HTTPSAllegro())
    from vexlab.adaptery.katalog_allegro_sqlite import KatalogAllegroSQLite
    from vexlab.adaptery.publikacja_allegro_sqlite import RejestrPublikacjiSQLite
    from vexlab.adaptery.szablony_ofert_json import SzablonyOfertJSON
    from vexlab.adaptery.zdjecia_ofert import ZdjeciaOfert
    from vexlab.kanaly.katalog_allegro import KatalogAllegroAPI
    from vexlab.kanaly.publikacja_allegro import PublikacjaAllegroAPI
    from vexlab.przypadki_uzycia.katalog_allegro import KatalogZAllegro
    from vexlab.przypadki_uzycia.publikacja_allegro import PublikujSzkiceAllegro

    pliki_zdjec = ZdjeciaOfert(katalog_danych / "zdjecia_ofert", ObrazHTTPS(TransportHTTPS()))
    biblioteka_cennikow = BibliotekaCennikow(CennikiSQLite(repozytorium.plik), importer)
    from vexlab.kanaly.sprawy_allegro import SprawyAllegroAPI
    from vexlab.kanaly.wiadomosci_allegro import WiadomosciAllegroAPI
    from vexlab.przypadki_uzycia.sprawy_allegro import OdczytajSprawyAllegro
    from vexlab.przypadki_uzycia.wiadomosci_allegro import OdczytajWiadomosciAllegro

    odczyt_zamowien = OdczytajZamowieniaAllegro(
        ZamowieniaAllegroAPI(HTTPSAllegro()),
        CzasSystemowy(),
        PodgladZdjec(ObrazHTTPS(TransportHTTPS())),
        EksportZamowienCSV(),
    )
    okno = OknoVexLab(
        powloka,
        KatalogProduktow(repozytorium, repozytorium),
        RejestrProducentow(repozytorium),
        EksportujKatalog(EksportCSV()),
        importer,
        media,
        GaleriaProduktow(repozytorium, LokalneZdjecia()),
        PodgladPaczek(
            CzytnikZIP(), ProfileJSON(), PamiecProfiliJSON(katalog_danych / "profile_paczek")
        ),
        SzkiceOfert(SzkiceSQLite(repozytorium.plik)),
        biblioteka_cennikow,
        PodgladZdjec(pliki_zdjec),
        PobierzZdjeciaSeryjnie(media, MagazynZdjecSeryjnychSQLite(repozytorium.plik)),
        ProfileCennikow(ProfileCennikowJSON(katalog_danych / "profile_cennikow")),
        aktualizacja_cen=AktualizujCenyAllegro(
            PorownajCennikAllegro(
                biblioteka_cennikow, KatalogAllegroAPI(HTTPSAllegro()), EksportPorownaniaCenCSV()
            ),
            CenyAllegroAPI(HTTPSAllegro()),
            DziennikCenSQLite(katalog_danych / "ceny_allegro" / "dziennik.sqlite3"),
            CzasSystemowy(),
        ),
        zamowienia=odczyt_zamowien,
        porownanie_cen=PorownajCennikAllegro(
            biblioteka_cennikow, KatalogAllegroAPI(HTTPSAllegro()), EksportPorownaniaCenCSV()
        ),
        powiazania=PowiazZamowienieRozmowy(
            ZamowieniaAllegroAPI(HTTPSAllegro()),
            PowiazaniaRozmowSQLite(katalog_danych / "wiadomosci" / "powiazania.sqlite3"),
            CzasSystemowy(),
            miniatury=odczyt_zamowien,
        ),
        sprawy_allegro=OdczytajSprawyAllegro(SprawyAllegroAPI(HTTPSAllegro()), CzasSystemowy()),
        wiadomosci=OdczytajWiadomosciAllegro(WiadomosciAllegroAPI(HTTPSAllegro()), CzasSystemowy()),
        zamowienia_presta=OdczytajZamowieniaPresta(ZamowieniaPrestaAPI(HTTPSPresta())),
        raport_wysylki=EksportujWynikiSzkicow(RaportWysylkiCSV()),
        raport_rabatow=EksportujRaportRabatow(RaportRabatowCSV()),
        dokumenty_gpsr=DokumentyProducenta(
            repozytorium,
            DokumentyGPSRSQLite(katalog_danych / "gpsr" / "dokumenty.sqlite3"),
            LokalnePlikiGPSR(),
        ),
        logo_producenta=WczytajLogoProducenta(LokalneLogoProducenta()),
        wysylka_presta=WyslijProduktyPresta(
            SzkicePrestaAPI(HTTPSZapisPresta()),
            DziennikPrestaSQLite(katalog_danych / "prestashop" / "wysylka.sqlite3"),
            pliki_zdjec,
        ),
        presta=PolaczPresta(
            PrestaAPI(HTTPSPresta()),
            SekretyPresta(katalog_danych / "polaczenia" / "prestashop.dpapi", DPAPIWindows())
            if sys.platform == "win32"
            else None,
        ),
        diagnostyka_gt=SprawdzSrodowiskoGT(SrodowiskoGTWindows(), ZegarSystemowy()),
        diagnostyka=zloz_diagnostyke(),
        katalog_danych=katalog_danych.resolve(),
        domyslne_ofert=DomyslneNowychOfert(DomyslneOfertJSON(katalog_danych / "domyslne_ofert")),
        wznowienie_paczki=WznowieniePaczki(
            PamiecPrzygotowaniaJSON(katalog_danych / "przygotowanie_paczek")
        ),
        oferta_z_produktu=PrzygotujOferteZProduktu(
            KatalogUzytkownikaSQLite(repozytorium.plik),
            KatalogUzytkownikaSQLite(repozytorium.plik),
            pliki_zdjec,
        ),
        katalog_uzytkownika=KatalogUzytkownika(
            KatalogUzytkownikaSQLite(repozytorium.plik),
            ArchiwumProduktowZIP(),
            PodgladZdjec(pliki_zdjec),
        ),
        szablony_ofert=SzablonyOfertJSON(katalog_danych / "szablony_ofert"),
        pliki_zdjec=pliki_zdjec,
        publikacja_allegro=PublikujSzkiceAllegro(
            PublikacjaAllegroAPI(HTTPSAllegro()),
            RejestrPublikacjiSQLite(katalog_danych / "publikacje_allegro" / "rejestr.sqlite3"),
            CzasSystemowy(),
        ),
        dashboard=Dashboard(repozytorium),
        katalog_allegro=KatalogZAllegro(
            KatalogAllegroAPI(HTTPSAllegro()),
            KatalogAllegroSQLite(repozytorium.plik),
            PodgladZdjec(pliki_zdjec),
        ),
        propozycje_szkicow=PropozycjeSzkicow(PropozycjeJSON()),
        aktualizacja_paczki_allegro=AktualizujPaczkeAllegro(
            AktualizacjaPaczkiAPI(HTTPSAllegro(), pliki_zdjec),
            SprawdzDuplikatyAllegro(NoweSzkiceAPI(HTTPSAllegro())),
            RejestrZapisowJSON(katalog_danych / "zapisy_allegro"),
            CzasSystemowy(),
        ),
        edycja_ofert_allegro=EdytujOfertyAllegro(
            EdycjaOfertAPI(HTTPSAllegro()),
            RejestrZapisowJSON(katalog_danych / "zapisy_allegro"),
            CzasSystemowy(),
        ),
        zapis_szkicu=ZapiszSzkicAllegro(
            api_allegro, RejestrZapisowJSON(katalog_danych / "zapisy_allegro"), CzasSystemowy()
        ),
        nowe_szkice=NoweSzkiceAllegro(
            NoweSzkiceAPI(HTTPSAllegro(), pliki_zdjec),
            RejestrTworzeniaJSON(katalog_danych / "tworzenie_allegro"),
            CzasSystemowy(),
        ),
        allegro=PolaczAllegro(
            api_allegro,
            CzasSystemowy(),
            SekretyAllegro(katalog_danych / "polaczenia" / "allegro.dpapi", DPAPIWindows())
            if sys.platform == "win32"
            else None,
        ),
    )
    okno.show()
    return app.exec()


def main() -> int:
    parser = argparse.ArgumentParser(description="VexLab — lokalny katalog i powłoka aplikacji")
    parser.add_argument(
        "--diagnostyka", action="store_true", help="Odczytaj wersje środowiska bez uruchamiania GUI"
    )
    parser.add_argument(
        "--katalog-danych",
        type=Path,
        help="Katalog lokalnej bazy i preferencji; domyślnie katalog danych użytkownika",
    )
    argumenty = parser.parse_args()
    if not argumenty.diagnostyka:
        return uruchom_gui(argumenty.katalog_danych)
    id_korelacji = IdKorelacji(uuid4())
    try:
        raport = zloz_diagnostyke().wykonaj(id_korelacji)
    except BladTechniczny as blad:
        print(
            json.dumps({"blad": str(blad), "id_korelacji": str(id_korelacji)}, ensure_ascii=False)
        )
        return 1
    print(
        json.dumps(
            {
                "zakres": "diagnostyka_techniczna",
                "id_korelacji": str(raport.id_korelacji),
                "czas": raport.czas.isoformat(),
                "python": raport.wersje.python,
                "pyside6": raport.wersje.pyside6,
                "sqlite": raport.wersje.sqlite,
            },
            ensure_ascii=False,
        )
    )
    return 0
