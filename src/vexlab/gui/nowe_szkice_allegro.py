"""Przegląd planu ZIP → INACTIVE, jawne dane konta, raport i anulowanie serii."""

import csv
import re
from collections.abc import Callable
from dataclasses import fields, replace
from pathlib import Path
from threading import Event
from typing import cast

from PySide6.QtCore import QEvent, QItemSelectionModel, QObject, QPoint, Qt, QTimer, Signal
from PySide6.QtGui import QContextMenuEvent, QMouseEvent
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.aktualizacja_paczki_allegro import AktualizacjaPaczkiAllegro
from vexlab.gui.dane_edycji_szkicow import (
    DaneEdycjiSzkicu,
    KluczMetadanych,
    MetadaneEdycjiSzkicow,
)
from vexlab.gui.design_system import ikona
from vexlab.gui.grupy_parametrow_paczki import GrupaParametrowPaczki, wybierz_grupe
from vexlab.gui.kafelek_kpi import PanelDashboardu
from vexlab.gui.kanaly_przygotowania import KanalyPrzygotowania
from vexlab.gui.masowa_paczka_allegro import MasowaPaczkaAllegro
from vexlab.gui.panel_pomocy_wysylki import PanelPomocyWysylki
from vexlab.gui.parametry_szkicu_premium import WidokParametrowSzkicu
from vexlab.gui.podglad_oferty import ObrazyOferty
from vexlab.gui.podglad_wysylki import PodgladWysylki, podglad_planow
from vexlab.gui.podsumowanie_wysylki import PodsumowanieWysylki
from vexlab.gui.pomoc_wysylki_allegro import AKCJE_BEZPOSREDNIE, PomocWysylki, pomoc_wysylki
from vexlab.gui.pomoc_wysylki_allegro import wskazowka_wyniku as wskazowka_wyniku
from vexlab.gui.ponowienie_szkicow_allegro import PodgladNowychProb
from vexlab.gui.potwierdzenie_szkicow import potwierdz_szkice
from vexlab.gui.prezentacja_wysylki import STANY_DO_SPRAWDZENIA, licz_wyniki, opis_etapu
from vexlab.gui.proba_wysylki import wybierz_probe
from vexlab.gui.producenci import Uruchom
from vexlab.gui.propozycje_kategorii_paczki import sprawdz_propozycje
from vexlab.gui.przelicznik_cen_allegro import WyborPrzelicznika
from vexlab.gui.stan_konfiguratora_paczki import PunktRoboczy
from vexlab.gui.sterowanie_rabatami import RabatyPrzygotowania
from vexlab.gui.szablony_ofert import WyborSzablonu
from vexlab.gui.szczegoly_wysylki import SzczegolyWysylki
from vexlab.gui.tekst_podgladu import etykieta
from vexlab.gui.ustawienia_ofert_premium import WidokUstawienOfert
from vexlab.gui.ustawienia_sprzedazy_allegro import DaneSprzedazyAllegro
from vexlab.gui.vat_allegro import VATAllegro
from vexlab.gui.wybor_kategorii_allegro import WyborKategoriiAllegro
from vexlab.gui.wynik_wysylki_ui import StanWysylkiUI, stan_wysylki
from vexlab.przypadki_uzycia.aktualizacja_paczki_allegro import AktualizujPaczkeAllegro
from vexlab.przypadki_uzycia.allegro import BladAllegro, SesjaAllegro, kontynuacja_sesji
from vexlab.przypadki_uzycia.domyslne_ofert import DomyslneOfert, sprawdz_domyslne
from vexlab.przypadki_uzycia.duplikaty_allegro import (
    IstniejacaOferta,
    SprawdzDuplikatyAllegro,
    opis_duplikatow,
)
from vexlab.przypadki_uzycia.edycja_ofert_allegro import EdytujOfertyAllegro
from vexlab.przypadki_uzycia.edycja_paczki_allegro import uzupelnij_puste_parametry, zmien_parametry
from vexlab.przypadki_uzycia.katalog_uzytkownika import KatalogUzytkownika
from vexlab.przypadki_uzycia.kategorie_paczki_allegro import DoborKategorii, dobierz_kategorie
from vexlab.przypadki_uzycia.kontrola_zdjec_paczki import KontrolaZdjecPaczki
from vexlab.przypadki_uzycia.nowe_szkice_allegro import (
    USTAWIENIA_DO_SPRAWDZENIA,
    KategoriaSzkicu,
    NoweSzkiceAllegro,
    PlanNowegoSzkicu,
    ProduktSzkicu,
    UstawieniaSzkicu,
    WynikTworzenia,
    domyslne_zrodlo,
    mozna_poprawic_przed_utworzeniem,
)
from vexlab.przypadki_uzycia.paczki_ofert import OfertaPodglad
from vexlab.przypadki_uzycia.podglad_zdjec import PodgladZdjec
from vexlab.przypadki_uzycia.ponowienie_szkicu_allegro import (
    KontrolaPonowienia,
    PartiaKontroliPonowien,
    PrzygotujNowaProbe,
    PrzygotujNoweProby,
    WynikPonowienia,
)
from vexlab.przypadki_uzycia.prestashop import KonfiguracjaPresta, PolaczPresta
from vexlab.przypadki_uzycia.przygotowanie_paczki_allegro import przygotuj_paczke
from vexlab.przypadki_uzycia.raport_rabatow import EksportujRaportRabatow
from vexlab.przypadki_uzycia.raport_wysylki import EksportujWynikiSzkicow, KontekstRaportu
from vexlab.przypadki_uzycia.seria_szkicow_allegro import (
    ObserwatorSeriiSzkicow,
    WyslijSerieSzkicow,
    ZlecenieSeriiSzkicow,
)
from vexlab.przypadki_uzycia.sprawdzanie_wynikow_szkicow import (
    RaportOdczytuSzkicow,
    SprawdzWynikiSzkicow,
    ZlecenieOdczytuSzkicow,
)
from vexlab.przypadki_uzycia.sygnatury_allegro import APISygnatur, napraw_sygnature
from vexlab.przypadki_uzycia.szablony_ofert import SzablonyOfert
from vexlab.przypadki_uzycia.szkice_presta import WyslijProduktyPresta
from vexlab.przypadki_uzycia.ustawienia_sprzedazy_allegro import (
    SlownikiSprzedazy,
    UstawieniaSprzedazy,
)
from vexlab.przypadki_uzycia.wznowienie_paczki import StanPrzygotowania, WznowieniePaczki


def zapisz_raport(
    plik: Path, wyniki: tuple[WynikTworzenia, ...], konto: str = "", srodowisko: str = ""
) -> None:
    def pole(v: str) -> str:
        return (
            "'" + v
            if v.lstrip().startswith(("=", "+", "-", "@")) or v.startswith(("\t", "\r", "\n"))
            else v
        )

    with plik.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(("Konto", "Środowisko", "SKU", "Wynik", "ID Allegro", "Informacja"))
        for w in wyniki:
            writer.writerow(
                tuple(pole(v) for v in (konto, srodowisko, w.sku, w.stan, w.ident, w.komunikat))
            )


def podsumuj_wysylke(wyniki: tuple[WynikTworzenia, ...]) -> str:
    return licz_wyniki(wyniki).tekst


class DialogNowychSzkicow(QDialog):
    polaczenie_zadane = Signal()
    otworz_szkic_zadane = Signal(str)
    wynik_pozycji = Signal(int, object)
    rozpoczeto_pozycje = Signal(int)
    postep = Signal(int, str)
    postep_odczytu = Signal(int, int, str)
    postep_etapu = Signal(str, int, int)
    plan_zmieniony = Signal(int, object)
    katalog_zmieniony = Signal()
    lokalny_status = Signal(str)
    praca_zmieniona = Signal(bool, str)
    w_tle_zadane = Signal()
    wybor_zmieniony = Signal()
    wiersz_wyniku_wybrany = Signal(int)

    def __init__(
        self,
        parent: QWidget,
        serwis: NoweSzkiceAllegro,
        sesja: SesjaAllegro,
        oferty: tuple[OfertaPodglad, ...],
        uruchom: Uruchom,
        zdjecia: PodgladZdjec | None = None,
        duplikaty: SprawdzDuplikatyAllegro | None = None,
        szablony_ofert: SzablonyOfert | None = None,
        katalog_uzytkownika: KatalogUzytkownika | None = None,
        wysylka_presta: WyslijProduktyPresta | None = None,
        konfiguracja_presta: Callable[[], KonfiguracjaPresta] | None = None,
        polacz_presta: PolaczPresta | None = None,
        raport_wysylki: EksportujWynikiSzkicow | None = None,
        raport_rabatow: EksportujRaportRabatow | None = None,
        aktualizacja_paczki: AktualizujPaczkeAllegro | None = None,
        edycja_paczki: EdytujOfertyAllegro | None = None,
        wznowienie: WznowieniePaczki | None = None,
        odnow_polaczenie: Callable[[Callable[[], None], Callable[[str, str], None]], None]
        | None = None,
    ) -> None:
        super().__init__(parent)
        self.wznowienie = wznowienie
        self._odnow_polaczenie = odnow_polaczenie
        self._zrodlo_wznowienia = oferty
        self._krok_wznowienia = 0
        self.aktualizacja_paczki = aktualizacja_paczki
        self.edycja_paczki = edycja_paczki
        self.raport_wysylki = raport_wysylki
        self.raport_rabatow = raport_rabatow
        self.serwis, self.sesja, self.oferty, self.uruchom = serwis, sesja, oferty, uruchom
        self.kanaly: KanalyPrzygotowania | None = None
        self.plany: tuple[PlanNowegoSzkicu, ...] = ()
        self.filtr_prezentacji: Callable[[int], bool] | None = None
        self.status_delegowany = False
        self._wysylany_indeks: int | None = None
        self._zakres_po_probie: tuple[int, ...] = ()
        self._proba_indeksy: tuple[int, ...] = ()
        self.wyniki: tuple[WynikTworzenia, ...] = ()
        self._ostatnie_plany: tuple[PlanNowegoSzkicu, ...] = ()
        self.metadane_edycji = MetadaneEdycjiSzkicow()
        self._zmienione: set[int] = set()
        self._odrzucenia: dict[int, WynikTworzenia] = {}
        self._poprawiane: tuple[int, ...] = ()
        self.ilosci: dict[int, int] = {}
        self.ustawienia: dict[int, UstawieniaSzkicu] = {}
        self._reczne_dopasowania: set[int] = set()
        self._odrzucone_kategorie: set[int] = set()
        self.nazwy_kategorii: dict[str, str] = {}
        self.trwa = self.nieaktualny = False
        self._odnowiona_sesja: SesjaAllegro | None = None
        self._potwierdzenie_ustawien = False
        self.rabaty = RabatyPrzygotowania(self)
        self._blad_operacji = ""
        self._lokalny_zamkniety = False
        self.finished.connect(lambda _: setattr(self, "_lokalny_zamkniety", True))
        self.katalog_uzytkownika = katalog_uzytkownika
        self.szablony_ofert = szablony_ofert
        self.kontrola_duplikatow = duplikaty
        self.duplikaty: dict[int, tuple[IstniejacaOferta, ...]] = {}
        self._wznowienie_kategorii: dict[int, tuple[OfertaPodglad, UstawieniaSzkicu]] = {}
        self._zapytane_duplikaty: set[tuple[int, tuple[str, ...]]] = set()
        self.stop = Event()
        self.obrazy = ObrazyOferty(self, zdjecia, uruchom, miniatury=True)
        self._miniatury: dict[int, str] = {}
        self.timer_miniatur = QTimer(self)
        self.timer_miniatur.setSingleShot(True)
        self.timer_miniatur.timeout.connect(self._miniatury_widoczne)
        self.finished.connect(lambda _: self.obrazy.zamknij())
        self.finished.connect(lambda _: self.timer_miniatur.stop())
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
        self.setWindowTitle("Przygotuj szkice Allegro")
        self.resize(1280, 760)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
        tytul = etykieta("Przygotuj oferty Allegro")
        self.tytul_przygotowania = tytul
        tytul.setObjectName("tytulStronyAllegro")
        layout.addWidget(tytul)
        konto = etykieta(
            f"Konto: {sesja.konto.login} • {sesja.srodowisko.value} • {len(oferty)} pozycji"
        )
        self.opis_konta = konto
        konto.setObjectName("opis")
        layout.addWidget(konto)
        self.automatyczny_dobor = QCheckBox(
            "Kategorie Allegro automatycznie dla każdego produktu paczki"
        )
        self.automatyczny_dobor.setChecked(True)
        self.automatyczny_dobor.setToolTip(
            "Przy końcowym przygotowaniu: jeden produkt po EAN albo nowy produkt w jednej "
            "sugerowanej kategorii. Przy włączonym automacie wcześniejsza wspólna kategoria "
            "nie jest narzucana pozostałym produktom. Wyłącz automat, aby użyć ręcznych kategorii. "
            "Ręcznie wybrany produkt katalogowy ma pierwszeństwo. Niejednoznaczne pozycje "
            "trafią do poprawy; pozostałe mogą być wysłane. Bez automatycznej publikacji."
        )
        self.kompletny = QCheckBox("Przygotuj komplet danych do publikacji")
        self.kompletny.setChecked(True)
        self.kompletny.setToolTip(
            "Wymaga GPSR, dostawy i warunków. Publikacja sprzedaży nadal osobno."
        )
        self.formularz = QWidget()
        form = QHBoxLayout(self.formularz)
        form.setContentsMargins(0, 0, 0, 0)
        form.setSpacing(12)
        self.waluta = QComboBox()
        self.waluta.setAccessibleName("Waluta cen brutto z paczki")
        self.waluta.addItem("Wybierz walutę cen brutto", "")
        for waluta in ("PLN", "EUR", "CZK", "HUF"):
            self.waluta.addItem(waluta, waluta)
        self.ilosc = QSpinBox()
        self.ilosc.setAccessibleName("Ilość w każdym nowym szkicu")
        self.ilosc.setRange(0, 10000000)
        self.ilosc.setValue(1)
        self.waluta.setMinimumWidth(100)
        self.ilosc.setMaximumWidth(110)
        self.ilosc.setToolTip("Wspólna ilość. Wyjątki możesz ustawić w tabeli lub edycji masowej.")
        form.addWidget(etykieta("Waluta cen brutto"))
        form.addWidget(self.waluta, 1)
        form.addWidget(etykieta("Domyślna ilość"))
        form.addWidget(self.ilosc)
        self.sprawdz_przycisk = QPushButton("Przygotuj do wysyłki")
        self.sprawdz_przycisk.setToolTip(
            "Końcowe sprawdzenie paczki. Zmiana ustawień nie uruchamia go automatycznie."
        )
        self.produkt_przycisk = QPushButton("Wybierz produkt Allegro…")
        self.nowy_przycisk = QPushButton("Nowy produkt w Allegro…")
        self.nowy_przycisk.setToolTip(
            "Produkt nie istnieje w katalogu? Wybierz kategorię i przygotuj jego zgłoszenie."
        )
        self.uzupelnij_przycisk = QPushButton("Dane wybranej oferty…")
        self.utworz_przycisk = QPushButton("Utwórz szkice w Allegro…")
        self.utworz_przycisk.setObjectName("primary")
        self.wynik_przycisk = QPushButton("Sprawdź wyniki wysyłki")
        self.eksport = QPushButton("Eksportuj raport…")
        self.sygnatury = QPushButton("Popraw stare sygnatury…")
        self.sygnatury.setToolTip(
            "Dla szkiców utworzonych wcześniej z tej paczki: zamień vexlab-… na SKU."
        )
        self.anuluj = QPushButton("Zatrzymaj serię")
        self.anuluj.clicked.connect(self._zatrzymaj)
        self.przyciski: tuple[QPushButton, ...] = (
            self.sprawdz_przycisk,
            self.produkt_przycisk,
            self.uzupelnij_przycisk,
            self.utworz_przycisk,
            self.wynik_przycisk,
            self.eksport,
        )
        self.parametry_masowe = QPushButton("Parametry produktów…")
        self.sprzedaz_przycisk = QPushButton("GPSR, dostawa i warunki…")
        self.vat_przycisk = QPushButton("VAT według krajów…")
        self.przelicznik_przycisk = QPushButton("Przelicznik cen…")
        menu_cen = QMenu(self.przelicznik_przycisk)
        menu_cen.addAction("Ustaw dla nowych szkiców…", self.ustaw_przelicznik)
        menu_cen.addAction("Dokończ przypinanie do utworzonych…", self.dokoncz_przeliczniki)
        self.przelicznik_przycisk.setMenu(menu_cen)
        self.przyciski += (
            self.nowy_przycisk,
            self.sprzedaz_przycisk,
            self.vat_przycisk,
            self.przelicznik_przycisk,
        )
        przygotowanie = QHBoxLayout()
        przygotowanie.setSpacing(12)
        for naglowek, opis, widgets in (
            (
                "1. Dane produktów",
                "SKU, EAN i ceny pozostają osobne dla każdego produktu.",
                (self.formularz,),
            ),
            (
                "2. Ustawienia Allegro",
                "Ustaw dla zaznaczonych produktów lub wszystkich widocznych.",
                (self.automatyczny_dobor, self.kompletny),
            ),
        ):
            karta = PanelDashboardu("produkty" if widgets[0] is self.formularz else "aktywne")
            karta.setObjectName("karta")
            card = QVBoxLayout(karta)
            card.setContentsMargins(12, 10, 12, 10)
            card.setSpacing(6)
            card.setAlignment(Qt.AlignmentFlag.AlignTop)
            label = etykieta(naglowek)
            label.setObjectName("tytulSekcjiAllegro")
            card.addWidget(label)
            label.setToolTip(opis)
            buttons = QHBoxLayout()
            if widgets[0] is self.formularz:
                card.addWidget(self.formularz)
                self.zapis_lokalny = QCheckBox("Zapisz produkty z paczki w bazie lokalnej")
                self.zapis_lokalny.setChecked(katalog_uzytkownika is not None)
                self.zapis_lokalny.setVisible(katalog_uzytkownika is not None)
                self.zapis_lokalny.setToolTip(
                    "Wyłącz, aby wysłać szkice bez dodawania produktów do lokalnej bazy. "
                    "Nie usuwa produktów już zapisanych."
                )
                card.addWidget(self.zapis_lokalny)
                self.producent_lokalny = QComboBox()
                self.producent_lokalny.setEditable(True)
                self.producent_lokalny.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
                self.producent_lokalny.setAccessibleName("Producent produktów lokalnych")
                cast(QLineEdit, self.producent_lokalny.lineEdit()).setPlaceholderText(
                    "Wybierz lub wpisz nowego producenta"
                )
                self.producent_lokalny.setVisible(katalog_uzytkownika is not None)
                if katalog_uzytkownika is not None:
                    producent_row = QHBoxLayout()
                    producent_row.addWidget(etykieta("Producent lokalny *"))
                    producent_row.addWidget(self.producent_lokalny, 1)
                    card.addLayout(producent_row)
                else:
                    card.addWidget(self.producent_lokalny)
                self.info_katalogu = etykieta("Zapis lokalny: zdjęcie, SKU, EAN i cena.")
                self.info_katalogu.setToolTip(
                    "Gdy zapis lokalny jest włączony, produkty zapiszą się w katalogu. "
                    "Wybierz producenta lub wpisz nową nazwę."
                )
                self.info_katalogu.setVisible(katalog_uzytkownika is not None)
                self.lokalny_status.connect(self.info_katalogu.setText)
                card.addWidget(self.info_katalogu)
                buttons.addWidget(self.produkt_przycisk)
                buttons.addWidget(self.nowy_przycisk)
                buttons.addWidget(self.parametry_masowe)
                card.addLayout(buttons)
            else:
                buttons.addWidget(self.sprzedaz_przycisk)
                buttons.addWidget(self.vat_przycisk)
                buttons.addWidget(self.przelicznik_przycisk)
                card.addLayout(buttons)
                card.addWidget(self.kompletny)
            przygotowanie.addWidget(karta, 1)
        self.karty_ustawien = QWidget(self)
        self.karty_ustawien.setLayout(przygotowanie)
        layout.addWidget(self.karty_ustawien)
        self.pasek_wyboru = QWidget()
        wybor = QHBoxLayout(self.pasek_wyboru)
        wybor.setContentsMargins(0, 0, 0, 0)
        self.wszystkie = QPushButton("Zaznacz widoczne")
        self.odznacz = QPushButton("Odznacz")
        self.masowa = QPushButton("Edytuj dane…")
        self.filtr = QComboBox()
        for nazwa in (
            "Wszystkie pozycje",
            "Gotowe",
            "Do poprawy",
            "Odrzucone",
            "Niewysłane",
            "Do sprawdzenia",
            "Utworzone — do uzupełnienia",
            "Utworzone",
        ):
            self.filtr.addItem(nazwa)
        self.filtr.setAccessibleName("Filtr gotowości i wyników paczki")
        self.filtr.setMaximumWidth(230)
        self.zakres = etykieta("Wybrane: 0")
        self.zakres.setWordWrap(False)
        self.zakres.setObjectName("opis")
        self.duplikaty_przycisk = QPushButton("Sprawdź duplikaty")
        self.duplikaty_przycisk.clicked.connect(self.sprawdz_duplikaty)
        self.przyciski += (self.duplikaty_przycisk,)
        self.wiecej = QPushButton("Więcej działań")
        self.menu_dzialan = QMenu(self.wiecej)
        self.wiecej.setMenu(self.menu_dzialan)
        self.akcje_dodatkowe = []
        for button in (
            self.uzupelnij_przycisk,
            self.odznacz,
            self.wynik_przycisk,
            self.eksport,
            self.sygnatury,
        ):
            action = self.menu_dzialan.addAction(button.text())
            action.triggered.connect(button.click)
            self.akcje_dodatkowe.append((action, button))
            button.setParent(self)
            button.hide()
        self.aktualizacja_paczki_akcja = self.menu_dzialan.addAction(
            "Aktualizuj istniejące oferty z paczki…"
        )
        self.aktualizacja_paczki_akcja.triggered.connect(self.aktualizuj_z_paczki)
        self.kategorie_paczki_akcja = self.menu_dzialan.addAction(
            "Dobierz kategorie przez Allegro…"
        )
        self.kategorie_paczki_akcja.triggered.connect(self.dobierz_kategorie_paczki)
        if self.wznowienie is not None:
            self.menu_dzialan.addAction(
                "Zapisz konfigurację paczki na dysku",
                lambda: self.zapisz_wznowienie(self._krok_wznowienia),
            )
            self.menu_dzialan.addAction(
                "Wznów zapisaną konfigurację paczki",
                lambda: self.wczytaj_wznowienie(
                    lambda krok: setattr(self, "_krok_wznowienia", krok)
                ),
            )
        self.menu_dzialan.addAction("Wyślij małą partię szkiców…", self.wyslij_probe)
        self.menu_dzialan.addAction("Wyślij pozostałe po małej partii…", self.wyslij_po_probie)
        self.menu_dzialan.addSeparator()
        self.nowa_proba_akcja = self.menu_dzialan.addAction("Sprawdź blokadę i ponów…")
        self.nowa_proba_akcja.triggered.connect(self.sprawdz_blokade)
        self.menu_dzialan.aboutToShow.connect(self._menu_dzialan)
        self.rabat_przycisk = QPushButton("Rabat (%)…")
        self.przyciski += (self.rabat_przycisk,)
        for widget in (self.wszystkie, self.masowa, self.rabat_przycisk, self.duplikaty_przycisk):
            wybor.addWidget(widget)
        self.popraw_przycisk = QPushButton("Popraw wybrane…")
        self.popraw_przycisk.clicked.connect(self.popraw_wybrane)
        wybor.addWidget(self.popraw_przycisk)
        wybor.addStretch(1)
        wybor.addWidget(self.zakres)
        wybor.addWidget(self.filtr)
        wybor.addWidget(self.wiecej)
        layout.addWidget(self.pasek_wyboru)
        self.przyciski += (self.wszystkie, self.odznacz, self.masowa, self.parametry_masowe)
        self._robocze_sprzedazy: dict[tuple[str, ...], UstawieniaSprzedazy] = {}
        self.tabela = QTableWidget(len(oferty), 8)
        self.tabela.setHorizontalHeaderLabels(
            (
                "SKU",
                "Nazwa produktu",
                "Produkt Allegro",
                "Cena brutto",
                "Gotowość / wynik",
                "ID Allegro",
                "Ilość",
                "Zdjęcie",
            )
        )
        self.tabela.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabela.verticalHeader().hide()
        self.tabela.verticalHeader().setDefaultSectionSize(76)
        self.tabela.setShowGrid(False)
        self.tabela.setWordWrap(False)
        self.tabela.setAlternatingRowColors(True)
        header = self.tabela.horizontalHeader()
        header.setStretchLastSection(False)
        header.moveSection(7, 0)
        self.tabela.setColumnWidth(7, 84)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)
        self.tabela.viewport().installEventFilter(self)
        self.tabela.installEventFilter(self)
        self.tabela.verticalScrollBar().valueChanged.connect(
            lambda _: self.timer_miniatur.start(40)
        )
        self.timer_miniatur.start(0)
        for col, width in ((0, 140), (3, 115), (4, 190), (5, 105), (6, 65)):
            self.tabela.setColumnWidth(col, width)
        for col in (1, 2):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.Stretch)
        self.tabela.setAccessibleName("Plan i wyniki tworzenia szkiców z ZIP")
        for i, o in enumerate(oferty):
            for j, tekst in enumerate(
                (o.sku, o.tytul, "Do sprawdzenia", o.cena, "Nie sprawdzono", "", "1")
            ):
                item = QTableWidgetItem(tekst)
                item.setToolTip(tekst)
                self.tabela.setItem(i, j, item)
        layout.addWidget(self.tabela, 1)
        self.pasek = QProgressBar()
        self.pasek.hide()
        layout.addWidget(self.pasek)
        self.pomoc_wysylki = PanelPomocyWysylki()
        self._wiersz_pomocy: int | None = None
        self.pomoc_wysylki.akcja.connect(self._akcja_pomocy)
        self.producent_lokalny.currentTextChanged.connect(lambda _: self._odswiez_pomoc())
        self.zapis_lokalny.toggled.connect(self._zmien_zapis_lokalny)
        layout.addWidget(self.pomoc_wysylki)
        self.info = etykieta(
            "Uzupełnij dane i kliknij „Sprawdź paczkę”. "
            "Wybierz wiersz, aby zobaczyć szczegóły braków."
        )
        self.info.setObjectName("opis")
        layout.addWidget(self.info)
        self.podsumowanie = PodsumowanieWysylki()
        self.podsumowanie.grupa_wybrana.connect(self.wybierz_grupe_wyniku)
        self.podsumowanie.kontynuuj.connect(self.sprawdz_i_wyslij_pozostale)
        self.podsumowanie.setToolTip(
            "Utworzone — zapis potwierdzony przez Allegro. "
            "Do sprawdzenia — czeka na potwierdzenie; "
            "użyj Sprawdź wyniki wysyłki. Pominięte — już na Allegro. "
            "Ustawienia do sprawdzenia — oferta już utworzona, bez potwierdzenia wybranych pól. "
            "Szczegóły są pod przyciskiem Szczegóły wysyłki."
        )
        self.podsumowanie.hide()
        layout.addWidget(self.podsumowanie)
        self.pasek_akcji = QWidget()
        bottom = QHBoxLayout(self.pasek_akcji)
        bottom.setContentsMargins(0, 0, 0, 0)
        note = etykieta("Zapisujemy szkice. Sprzedaż uruchomisz osobno.")
        self.notatka_szkicu = note
        note.setObjectName("opis")
        bottom.addWidget(note, 1)
        self.pracuj_w_programie = QPushButton("Pracuj w programie")
        self.pracuj_w_programie.setAccessibleName(
            "Ukryj przygotowanie Allegro i pracuj w programie"
        )
        self.pracuj_w_programie.clicked.connect(self.w_tle_zadane.emit)
        bottom.addWidget(self.pracuj_w_programie)
        bottom.addWidget(self.anuluj)
        self.podglad_wysylki_przycisk = QPushButton("Kontrola przed wysyłką…")
        self.podglad_wysylki_przycisk.clicked.connect(self.pokaz_podglad_wysylki)
        self.przyciski += (self.podglad_wysylki_przycisk,)
        bottom.addWidget(self.podglad_wysylki_przycisk)
        self.szczegoly_przycisk = QPushButton("Szczegóły wysyłki")
        self.szczegoly_przycisk.setToolTip("Dlaczego nie wysłano i co wymaga poprawy")
        self.szczegoly_przycisk.clicked.connect(self.pokaz_szczegoly)
        self.szczegoly_przycisk.setEnabled(False)
        bottom.addWidget(self.szczegoly_przycisk)
        bottom.addWidget(self.wynik_przycisk)
        self.wynik_przycisk.hide()
        bottom.addWidget(self.sprawdz_przycisk)
        bottom.addWidget(self.utworz_przycisk)
        close = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        self.przyciski_zamkniecia = close
        close.button(QDialogButtonBox.StandardButton.Close).setText("Zamknij")
        close.rejected.connect(self.reject)
        bottom.addWidget(close)
        layout.addWidget(self.pasek_akcji)
        self.sprawdz_przycisk.clicked.connect(self.przygotuj)
        self.produkt_przycisk.clicked.connect(self.wybierz_produkt)
        self.sprzedaz_przycisk.clicked.connect(self.ustaw_sprzedaz)
        self.vat_przycisk.clicked.connect(self.ustaw_vat)
        self.kompletny.toggled.connect(self.uniewaznij)
        self.automatyczny_dobor.toggled.connect(self._zmien_tryb_doboru)
        self.nowy_przycisk.clicked.connect(self.nowy_produkt)
        self.uzupelnij_przycisk.clicked.connect(self.uzupelnij)
        self.utworz_przycisk.clicked.connect(self.tworz)
        self.wynik_przycisk.clicked.connect(self.sprawdz_wymagajace)
        self.eksport.clicked.connect(self.eksportuj)
        self.sygnatury.clicked.connect(self.popraw_sygnatury)
        self.przyciski += (self.sygnatury,)
        self.waluta.currentIndexChanged.connect(self.uniewaznij)
        self.ilosc.valueChanged.connect(self.uniewaznij)
        self.wszystkie.clicked.connect(self.zaznacz_widoczne)
        self.odznacz.clicked.connect(self.tabela.clearSelection)
        self.masowa.clicked.connect(self.edytuj_masowo)
        self.rabat_przycisk.clicked.connect(lambda: self.rabaty.otworz())
        self.parametry_masowe.clicked.connect(lambda: self.uzupelnij(True))
        self.filtr.currentIndexChanged.connect(self._filtruj)
        self.postep.connect(self._postep)
        self.postep_odczytu.connect(self._postep_odczytu)
        self.postep_etapu.connect(self._postep_etapu)
        self.plan_zmieniony.connect(self._plan_po_doborze)
        self.popraw_bledne_akcja = self.menu_dzialan.addAction(
            "Popraw błędne pozycje…", self.popraw_bledne
        )
        self.ponow_poprawione_akcja = self.menu_dzialan.addAction(
            "Ponów poprawione pozycje…", self.ponow_poprawione
        )
        self.wynik_pozycji.connect(self._wynik_na_zywo)
        self.rozpoczeto_pozycje.connect(self._rozpoczeto_na_zywo)
        self.menu_dzialan.addAction(
            "Przywróć automatyczny dobór zaznaczonych", self._przywroc_dobor
        )
        self.tabela.itemSelectionChanged.connect(self._szczegoly_wyniku)
        self.tabela.currentCellChanged.connect(lambda *_: self._szczegoly_wyniku())
        self._przyciski()
        if wysylka_presta and konfiguracja_presta and polacz_presta:
            self.kanaly = KanalyPrzygotowania(
                self, wysylka_presta, konfiguracja_presta, polacz_presta
            )
            layout.insertWidget(1, self.kanaly.wybor)
            layout.insertWidget(2, self.kanaly.widok)

    def _wybor_ppm(self, point: QPoint) -> bool:
        index = self.tabela.indexAt(point)
        if not index.isValid() or self.tabela.isRowHidden(index.row()):
            self.tabela.clearSelection()
            return False
        if index.row() not in self.wybrane():
            self.tabela.clearSelection()
            self.tabela.selectRow(index.row())
        self.tabela.setCurrentCell(
            index.row(), index.column(), QItemSelectionModel.SelectionFlag.NoUpdate
        )
        return True

    def _menu_wynikow(self, point: QPoint, *, klawiatura: bool = False) -> None:
        if not klawiatura and not self._wybor_ppm(point):
            return
        rows = self.wybrane()
        if not rows:
            return
        self._wybor()
        idle = not self.trwa and not self.nieaktualny
        menu = QMenu(self.tabela)
        menu.addAction(f"Zaznaczone produkty: {len(rows)}").setEnabled(False)
        menu.addSeparator()
        read = menu.addAction(f"Sprawdź zaznaczone wyniki ({len(rows)})")
        read.setToolTip("Tylko odczyt wskazanych wyników Allegro. Bez ponownej wysyłki.")
        read.setEnabled(idle and set(rows).issubset(self._odczytywalne_wyniki()))
        read.triggered.connect(lambda: self.sprawdz_z_raportu(rows))
        retry = menu.addAction("Sprawdź blokadę i ponów…")
        retry.setEnabled(idle and all(i < len(self.plany) for i in rows))
        retry.triggered.connect(lambda: self.sprawdz_blokade(zakres=rows))
        details = menu.addAction("Szczegóły zaznaczonych wyników…")
        details.setEnabled(idle and all(i < len(self.wyniki) for i in rows))
        details.triggered.connect(lambda: self.pokaz_szczegoly(zakres=rows))
        self.menu_wynikow = menu
        menu.aboutToHide.connect(menu.deleteLater)
        menu.popup(self.tabela.viewport().mapToGlobal(point))

    def eventFilter(self, obiekt: QObject, zdarzenie: QEvent) -> bool:
        if obiekt in (self.tabela, self.tabela.viewport()) and isinstance(
            zdarzenie, QContextMenuEvent
        ):
            keyboard = zdarzenie.reason() == QContextMenuEvent.Reason.Keyboard
            point = (
                self.tabela.visualRect(self.tabela.currentIndex()).center()
                if keyboard
                else self.tabela.viewport().mapFromGlobal(zdarzenie.globalPos())
            )
            self._menu_wynikow(point, klawiatura=keyboard)
            zdarzenie.accept()
            return True
        if (
            obiekt is self.tabela.viewport()
            and isinstance(zdarzenie, QMouseEvent)
            and zdarzenie.button() == Qt.MouseButton.RightButton
        ):
            if zdarzenie.type() == QEvent.Type.MouseButtonPress:
                self._wybor_ppm(zdarzenie.position().toPoint())
                return True
            if zdarzenie.type() == QEvent.Type.MouseButtonRelease:
                return True
        if obiekt is self.tabela.viewport() and zdarzenie.type() in (
            QEvent.Type.Show,
            QEvent.Type.Resize,
        ):
            self.timer_miniatur.start(0)
        return super().eventFilter(obiekt, zdarzenie)

    def _miniatury_widoczne(self) -> None:
        if not self.isVisible():
            return
        for row in range(len(self.oferty)):
            if self.tabela.isRowHidden(row) or not self.tabela.visualRect(
                self.tabela.model().index(row, 7)
            ).intersects(self.tabela.viewport().rect()):
                continue
            o = self.oferty[row]
            url = next(iter(o.zdjecia), "") or next(
                (e.adres for section in o.sekcje for e in section if e.typ == "obraz"), ""
            )
            if self._miniatury.get(row) == url:
                continue
            self._miniatury[row] = url
            image = self.obrazy.obraz(url)
            if not url:
                image.setText("—")
                image.setAccessibleName("Brak zdjęcia produktu")
            host = QWidget()
            box = QHBoxLayout(host)
            box.setContentsMargins(4, 4, 4, 4)
            box.addWidget(image, 0, Qt.AlignmentFlag.AlignCenter)
            self.tabela.setCellWidget(row, 7, host)

    def zastosuj_domyslne(self, wartosc: DomyslneOfert) -> None:
        if self.ustawienia or self.plany or self.wyniki or self.trwa:
            return
        sprawdz_domyslne(wartosc, self.sesja)
        if not self.waluta.currentData() and wartosc.waluta:
            self.waluta.setCurrentIndex(self.waluta.findData(wartosc.waluta))
        self.ilosc.setValue(wartosc.ilosc)
        for i in range(len(self.oferty)):
            self.ustawienia[i] = replace(
                self._ustawienia(i),
                vat=wartosc.vat,
                przelicznik=wartosc.przelicznik if self.waluta.currentData() == "PLN" else None,
            )
        self._przyciski()
        self.info.setText(
            "Wczytano domyślne ilość, VAT i przelicznik dla tego konta. "
            "Możesz zmienić je dla tej paczki."
            if wartosc.przelicznik is None or self.waluta.currentData() == "PLN"
            else "Wczytano domyślne ilość i VAT. Przelicznik pominięto: wymaga cen w PLN."
        )

    def aktualizuj_z_paczki(self) -> None:
        if self.aktualizacja_paczki is None or self.trwa or self.nieaktualny:
            self.info.setText("Aktualizacja wymaga aktywnej integracji Allegro.")
            return
        rows = self.wybrane() or tuple(
            i for i in range(len(self.oferty)) if not self.tabela.isRowHidden(i)
        )
        if not rows:
            return
        self._otworz_aktualizacje(rows)

    def _otworz_aktualizacje(self, rows: tuple[int, ...]) -> None:
        if self.aktualizacja_paczki is None or self.trwa or self.nieaktualny:
            return
        data = tuple(
            (
                replace(self.oferty[i], cena=self._ustawienia(i).cena or self.oferty[i].cena),
                self._ustawienia(i).waluta,
                self._ustawienia(i).ilosc,
            )
            for i in rows
        )
        dialog = AktualizacjaPaczkiAllegro(
            self,
            self.aktualizacja_paczki,
            self.sesja,
            data,
            self.uruchom,
            lambda: not self.nieaktualny and not self.stop.is_set(),
            zdjecia=self.obrazy.serwis,
            edycja=self.edycja_paczki,
        )

        for row, source in enumerate(rows):
            items = self.duplikaty.get(source, ())
            if items:
                dialog.ustaw_kandydatow(row, items)

        def busy(value: bool) -> None:
            self.etap_postepu = "Aktualizacja ofert z paczki"
            self.trwa = value
            if value:
                self.stop.clear()
            self.praca_zmieniona.emit(value, "Aktualizacja ofert z paczki")
            self._przyciski()

        dialog.praca_zmieniona.connect(busy)
        dialog.exec()
        dialog.deleteLater()

    def _zaproponuj_aktualizacje(self, rows: tuple[int, ...]) -> None:
        if self.trwa or self.nieaktualny or self.stop.is_set() or self.aktualizacja_paczki is None:
            return
        keys = {
            i: tuple(x.ident for x in self.duplikaty[i])
            if self.duplikaty.get(i)
            else (self.wyniki[i].ident,)
            for i in rows
            if self.duplikaty.get(i)
            or (
                i < len(self.wyniki)
                and self.wyniki[i].stan == "Już na Allegro"
                and self.wyniki[i].ident
            )
        }
        pending = tuple(i for i, ids in keys.items() if (i, ids) not in self._zapytane_duplikaty)
        if not pending:
            return
        self._zapytane_duplikaty.update((i, keys[i]) for i in pending)
        answer = QMessageBox.question(
            self,
            "Istniejące oferty Allegro",
            f"Znaleziono istniejące oferty dla {len(pending)} pozycji paczki. "
            "Czy chcesz przejść do aktualizacji ich danych i zdjęć?\n\n"
            "Wybierzesz oferty i pola, zobaczysz podgląd i osobno zatwierdzisz zapis. "
            "ID i status publikacji pozostaną zachowane. "
            "Brak zdjęć w paczce zachowa obecną galerię.\n"
            "Nie — pomiń aktualizację i pozostaw oferty bez zmian.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self._otworz_aktualizacje(pending)

    def _menu_dzialan(self) -> None:
        self.kategorie_paczki_akcja.setEnabled(not self.trwa and not self.nieaktualny)
        self.aktualizacja_paczki_akcja.setEnabled(
            self.aktualizacja_paczki is not None and not self.trwa and not self.nieaktualny
        )
        self.nowa_proba_akcja.setEnabled(
            not self.trwa and not self.nieaktualny and bool(self.plany)
        )
        for action, button in self.akcje_dodatkowe:
            action.setText(button.text())
            action.setToolTip(button.toolTip())
            action.setEnabled(button.isEnabled())

    def wybrane(self) -> tuple[int, ...]:
        return tuple(
            sorted(
                i.row()
                for i in self.tabela.selectionModel().selectedRows()
                if not self.tabela.isRowHidden(i.row())
            )
        )

    def zakres_wysylki(self) -> tuple[int, ...]:
        return self.wybrane() or tuple(
            i for i in range(len(self.plany)) if not self.tabela.isRowHidden(i)
        )

    def _edytowalny(self, i: int) -> bool:
        return mozna_poprawic_przed_utworzeniem(self.wyniki[i] if i < len(self.wyniki) else None)

    def _sprawdz_edycje(self, rows: tuple[int, ...]) -> bool:
        if any(not self._edytowalny(i) for i in rows):
            self.info.setText(
                "Wybór obejmuje ofertę już utworzoną lub z niepewnym wynikiem. "
                "Sprawdź wynik wysyłki. Istniejącą ofertę edytuj w zakładce Allegro."
            )
            return False
        return True

    def _mozna_wyslac(self, i: int) -> bool:
        return (
            i < len(self.plany)
            and not self.plany[i].bledy
            and not self.duplikaty.get(i)
            and self._edytowalny(i)
            and (i >= len(self.wyniki) or self.wyniki[i].stan not in {"Odrzucono", "Do poprawy"})
        )

    def _powod_poprawki(self, i: int) -> str:
        w = self.wyniki[i] if i < len(self.wyniki) else None
        poprzedni = self._odrzucenia.get(i)
        tekst = (w.komunikat + "\n" + pomoc_wysylki(w).kroki) if w else ""
        if poprzedni and poprzedni != w:
            tekst += (
                "\n\nPoprzedni powód przed wysyłką:\n"
                + poprzedni.komunikat
                + "\n"
                + pomoc_wysylki(poprzedni).kroki
            )
        return tekst

    def popraw_wybrane(self) -> None:
        if self.trwa or self.nieaktualny:
            return
        rows = self.wybrane()
        if not rows:
            self.info.setText("Zaznacz oferty do poprawienia lub użyj „Zaznacz widoczne”.")
            return
        if not self._sprawdz_edycje(rows):
            return
        d = QDialog(self)
        d.setWindowTitle(f"Popraw wybrane oferty • {len(rows)}")
        d.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        d.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
        d.setMinimumSize(700, 420)
        d.resize(840, 520)
        box = QVBoxLayout(d)
        box.addWidget(etykieta("Powód i wskazówki dla zaznaczonych ofert"))
        powod = QPlainTextEdit()
        powod.setReadOnly(True)
        powod.setAccessibleName("Powody i wskazówki poprawy wybranych ofert")
        powod.setPlainText(
            "\n\n".join(f"{self.oferty[i].sku}\n{self._powod_poprawki(i)}" for i in rows)
        )
        box.addWidget(powod, 1)
        box.addWidget(etykieta("Wybierz dane do poprawienia. Zapis w tym oknie nie wysyła oferty."))
        wybor: list[str] = []
        for nazwa, typ in (
            ("Parametry produktu, np. numer katalogowy…", "parametry"),
            ("Tytuł, cena i ilość…", "dane"),
            ("GPSR, dostawa i warunki…", "gpsr"),
            ("VAT…", "vat"),
        ):
            button = QPushButton(nazwa)

            def klik(_checked: bool = False, typ: str = typ) -> None:
                wybor.append(typ)
                d.accept()

            button.clicked.connect(klik)
            box.addWidget(button)
        close = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
        close.button(QDialogButtonBox.StandardButton.Cancel).setText("Anuluj")
        close.rejected.connect(d.reject)
        box.addWidget(close)
        accepted = d.exec() == QDialog.DialogCode.Accepted
        d.deleteLater()
        if not accepted or not wybor or self.nieaktualny:
            return
        self._poprawiane = rows
        self.tabela.setCurrentCell(rows[0], 4, QItemSelectionModel.SelectionFlag.NoUpdate)
        if wybor[0] == "parametry":
            self.uzupelnij(len(rows) > 1)
        elif wybor[0] == "dane":
            self.edytuj_masowo()
        elif wybor[0] == "gpsr":
            self.ustaw_sprzedaz()
        else:
            self.ustaw_vat()
        if not self.trwa and not set(rows).intersection(self._zmienione):
            self._poprawiane = ()

    def _wybor(self) -> None:
        rows = self.wybrane()
        gotowe = sum(self._mozna_wyslac(i) for i in rows if i < len(self.plany))
        self.zakres.setText(f"Wybrane: {len(rows)} • gotowe: {gotowe}")
        self.utworz_przycisk.setEnabled(
            not self.trwa
            and not self.nieaktualny
            and any(self._mozna_wyslac(i) for i in self.zakres_wysylki() if i < len(self.plany))
        )
        self.utworz_przycisk.setText(
            "Wyślij poprawione szkice…"
            if rows and any(i in self._odrzucenia for i in rows)
            else "Utwórz zaznaczone szkice…"
            if rows
            else "Utwórz gotowe szkice…"
        )
        bledne = tuple(
            i
            for i, w in enumerate(self.wyniki)
            if w.stan in {"Odrzucono", "Do poprawy"} and not self.tabela.isRowHidden(i)
        )
        self.popraw_przycisk.setVisible(bool(bledne))
        self.popraw_przycisk.setEnabled(
            not self.trwa and not self.nieaktualny and bool(bledne) and bool(rows)
        )
        niepewne = STANY_DO_SPRAWDZENIA
        do_sprawdzenia = sum(
            self.wyniki[i].stan in niepewne for i in self.zakres_wysylki() if i < len(self.wyniki)
        )
        self.wynik_przycisk.setVisible(any(w.stan in niepewne for w in self.wyniki))
        self.wynik_przycisk.setEnabled(
            bool(do_sprawdzenia) and bool(self.plany) and not self.trwa and not self.nieaktualny
        )
        self.wynik_przycisk.setText(f"Sprawdź wyniki ({do_sprawdzenia})")
        self.wynik_przycisk.setToolTip(
            "Odczytuje wyniki już wysłanych żądań w bieżącym zakresie. Nie tworzy szkiców ponownie."
            if do_sprawdzenia
            else "Brak niepewnych wyników w bieżącym zakresie. Zmień zaznaczenie lub filtr."
        )
        self.wybor_zmieniony.emit()
        if self.kanaly:
            self.kanaly.przyciski()

    def _filtruj(self) -> None:
        self.timer_miniatur.start(0)
        for i in range(len(self.oferty)):
            w = self.wyniki[i] if i < len(self.wyniki) else None
            stan = w.stan if w else "Nie sprawdzono"
            index = self.filtr.currentIndex()
            pasuje = (
                index == 0
                or (index == 1 and self._mozna_wyslac(i))
                or (index == 2 and stan == "Do poprawy" and self._edytowalny(i))
                or (index == 3 and stan == "Odrzucono")
                or (
                    index == 4
                    and stan
                    in {"Nie wysłano", "Wstrzymano", "Anulowano", "Nie sprawdzono", "Pominięto"}
                )
                or (
                    index == 5 and stan in {"Wymaga sprawdzenia", "Wynik nieznany", "Przetwarzanie"}
                )
                or (index == 6 and stan in {"Szkic do poprawy", USTAWIENIA_DO_SPRAWDZENIA})
                or (
                    index == 7
                    and bool(w and w.ident)
                    and stan
                    in {
                        "Utworzono szkic",
                        "Szkic kompletny",
                        "Szkic do poprawy",
                        USTAWIENIA_DO_SPRAWDZENIA,
                        "Już na Allegro",
                        "Opublikowane",
                    }
                )
            )
            hide = not pasuje or bool(
                self.filtr_prezentacji is not None and not self.filtr_prezentacji(i)
            )
            if hide:
                for col in range(self.tabela.columnCount()):
                    self._komorka(i, col).setSelected(False)
            self.tabela.setRowHidden(i, hide)
        self._wybor()
        self._odswiez_pomoc()

    def zaznacz_widoczne(self) -> None:
        self.tabela.selectAll()
        self._filtruj()

    def popraw_sygnatury(self) -> None:
        rows = self.wybrane()
        if not rows or self.trwa or self.nieaktualny:
            self.info.setText("Zaznacz pozycje z wcześniej utworzonymi szkicami.")
            return
        if (
            QMessageBox.question(
                self,
                "Popraw sygnatury własnych szkiców",
                f"Konto: {self.sesja.konto.login}. Sprawdzić {len(rows)} pozycji "
                "i zamienić stare sygnatury vexlab-… na ich SKU? Zmienione zostaną "
                "wyłącznie własne, zarejestrowane szkice INACTIVE.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            != QMessageBox.StandardButton.Yes
        ):
            return

        def praca() -> tuple[WynikTworzenia, ...]:
            wyniki = (
                list(self.wyniki)
                if len(self.wyniki) == len(self.oferty)
                else [WynikTworzenia(o.sku, "Nie sprawdzono", "") for o in self.oferty]
            )
            for row in rows:
                if self.stop.is_set():
                    break
                try:
                    wyniki[row] = napraw_sygnature(
                        self.serwis,
                        cast(APISygnatur, self.serwis.api),
                        self.sesja,
                        self.oferty[row].sku,
                    )
                except BladAllegro as exc:
                    wyniki[row] = WynikTworzenia(
                        self.oferty[row].sku, "Wymaga sprawdzenia", str(exc)
                    )
                    break
                if wyniki[row].stan == "Wynik nieznany":
                    break
            return tuple(wyniki)

        def gotowe(w: object) -> None:
            self.wyniki = cast(tuple[WynikTworzenia, ...], w)
            self._pokaz_wyniki()
            self.info.setText(
                "Sprawdzono sygnatury. Zachowaj raport. Możesz ponownie sprawdzić "
                "operacje w toku tym samym przyciskiem."
            )

        self._zadanie(praca, gotowe)

    def sprawdz_blokade(self, *, zakres: tuple[int, ...] | None = None) -> None:
        if self.trwa or self.nieaktualny or not self.plany:
            return
        rows = self.wybrane() if zakres is None else zakres
        if len(rows) > 1:
            self.sprawdz_blokady_masowo(rows)
            return
        if not rows:
            QMessageBox.information(self, "Nowa próba", "Zaznacz zablokowane oferty.")
            return
        i = rows[0]
        p = self.plany[i]
        serwis = PrzygotujNowaProbe(self.serwis)

        def sprawdzono(w: object) -> None:
            kontrola = cast(KontrolaPonowienia, w)
            if (
                QMessageBox.question(
                    self,
                    "Potwierdź nową próbę",
                    f"Konto: {self.sesja.konto.login}\nSKU: {p.oferta.sku}\n"
                    f"Zapisane ID: {kontrola.poprzednia.ident or 'brak'}.\n"
                    "Nie znaleziono oferty w wykonanych odczytach SKU i tytułu/EAN. "
                    "Poprzedni wynik może być nieznany, a odczyt Allegro opóźniony. "
                    "Nowa próba może wtedy utworzyć duplikat. "
                    "Potwierdź także brak oferty w panelu Allegro.\n\n"
                    "Archiwizować poprzednią próbę i zezwolić na przygotowanie nowej? "
                    "To jeszcze nie wysyła oferty.",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No,
                )
                != QMessageBox.StandardButton.Yes
            ):
                return

            def odblokowano(_w: object) -> None:
                wyniki = list(self.wyniki)
                while len(wyniki) <= i:
                    wyniki.append(WynikTworzenia(self.oferty[len(wyniki)].sku, "Nie wysłano", ""))
                wyniki[i] = WynikTworzenia(
                    p.oferta.sku,
                    "Do poprawy",
                    "Nowa próba odblokowana po Twoim potwierdzeniu. "
                    "Sprawdź paczkę i wyślij osobno.",
                )
                self.wyniki = tuple(wyniki)
                self._odrzucenia.pop(i, None)
                self._uniewaznij_wiersze((i,))

            QTimer.singleShot(
                0,
                lambda: self._zadanie(
                    lambda: serwis.potwierdz(self.sesja, p, kontrola, True),
                    odblokowano,
                    "Ponowna kontrola i archiwizacja próby",
                ),
            )

        self._zadanie(lambda: serwis.sprawdz(self.sesja, p), sprawdzono, "Sprawdzanie blokady SKU")

    def sprawdz_blokady_masowo(self, rows: tuple[int, ...]) -> None:
        if self.trwa or self.nieaktualny or not rows or any(i >= len(self.plany) for i in rows):
            return
        plany = tuple(self.plany[i] for i in rows)
        serwis = PrzygotujNoweProby(self.serwis)

        def postep(n: int, total: int) -> None:
            self.postep.emit(n, f"Kontrola blokad {n}/{total} · {plany[n - 1].oferta.sku}")

        def sprawdzono(w: object) -> None:
            if self.nieaktualny:
                return
            partia = cast(PartiaKontroliPonowien, w)
            d = PodgladNowychProb(self, partia, self.sesja.konto.login)
            if (
                d.exec() != QDialog.DialogCode.Accepted
                or not d.zgoda.isChecked()
                or self.nieaktualny
            ):
                return

            def odblokowano(w: object) -> None:
                raport = cast(tuple[WynikPonowienia, ...], w)
                wyniki = list(self.wyniki)
                while len(wyniki) < len(self.oferty):
                    wyniki.append(WynikTworzenia(self.oferty[len(wyniki)].sku, "Nie wysłano", ""))
                zmienione = []
                for i, rezultat in zip(rows, raport, strict=True):
                    if rezultat.odblokowano:
                        wyniki[i] = WynikTworzenia(rezultat.sku, "Do poprawy", rezultat.komunikat)
                        self._odrzucenia.pop(i, None)
                        zmienione.append(i)
                    else:
                        wyniki[i] = replace(
                            wyniki[i], komunikat="Nowa próba: " + rezultat.komunikat
                        )
                self.wyniki = tuple(wyniki)
                self._pokaz_wyniki()
                self.podsumowanie.setText(
                    f"Odblokowano: {len(zmienione)} • "
                    f"Pozostawiono bez zmian: {len(rows) - len(zmienione)}. "
                    "Szczegóły dla każdej pozycji w Szczegółach wysyłki."
                )
                self.podsumowanie.show()
                if zmienione:
                    self.filtr.setCurrentIndex(0)
                    self._uniewaznij_wiersze(tuple(zmienione))
                else:
                    self.info.setText(
                        "Nie odblokowano pozycji. Sprawdź powody w Szczegółach wysyłki."
                    )

            QTimer.singleShot(
                0,
                lambda: self._zadanie(
                    lambda: serwis.potwierdz(self.sesja, partia, True, self.stop.is_set, postep),
                    odblokowano,
                    "Odblokowywanie zaznaczonych pozycji",
                ),
            )

        self._zadanie(
            lambda: serwis.sprawdz(self.sesja, plany, self.stop.is_set, postep),
            sprawdzono,
            "Sprawdzanie blokad zaznaczonych ofert",
        )

    def ustaw_przelicznik(self) -> None:
        if self.trwa or self.nieaktualny:
            return
        rows = self.wybrane() or tuple(
            i for i in range(len(self.oferty)) if not self.tabela.isRowHidden(i)
        )
        if not rows or not self._sprawdz_edycje(rows):
            return
        if any(self._ustawienia(i).waluta != "PLN" for i in rows):
            QMessageBox.information(
                self, "Przelicznik cen", "Ustaw cenę bazową w PLN na allegro.pl."
            )
            return
        d = WyborPrzelicznika(
            self,
            self.sesja,
            len(rows),
            self._ustawienia(rows[0]).przelicznik,
            lambda: self.serwis.api.reguly_kursowe(self.sesja, True),
            self.uruchom,
            lambda: not self.nieaktualny,
        )
        if d.exec() == QDialog.DialogCode.Accepted and not self.nieaktualny:
            for i in rows:
                self.ustawienia[i] = replace(self._ustawienia(i), przelicznik=d.wynik)
            self._uniewaznij_wiersze(rows)

    def dokoncz_przeliczniki(self) -> None:
        if self.trwa or self.nieaktualny:
            return
        rows = tuple(
            i
            for i in (self.wybrane() or tuple(range(len(self.plany))))
            if not self.tabela.isRowHidden(i)
            and i < len(self.plany)
            and self.plany[i].ustawienia.przelicznik is not None
            and i < len(self.wyniki)
            and self.wyniki[i].ident
        )
        if not rows:
            QMessageBox.information(
                self,
                "Przelicznik cen",
                "Brak utworzonych ofert z wybranym przelicznikiem w tym zakresie.",
            )
            return
        if (
            QMessageBox.question(
                self,
                "Przelicznik cen",
                f"Przypiąć wybraną regułę do {len(rows)} utworzonych ofert? "
                "Nie tworzy to nowych ofert i nie uruchamia sprzedaży. "
                "Istniejące próby zostaną tylko sprawdzone.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            != QMessageBox.StandardButton.Yes
        ):
            return
        poprzednie, plany = self.wyniki, self.plany

        def praca() -> tuple[WynikTworzenia, ...]:
            wynik = list(poprzednie)
            for i in rows:
                if self.stop.is_set():
                    break
                self.postep.emit(i + 1, plany[i].oferta.sku)
                try:
                    wynik[i] = self.serwis.dokoncz_przelicznik(
                        self.sesja, plany[i], self.stop.is_set
                    )
                except BladAllegro as exc:
                    wynik[i] = replace(
                        wynik[i], komunikat=wynik[i].komunikat + " Przelicznik cen: " + str(exc)
                    )
            return tuple(wynik)

        def gotowe(w: object) -> None:
            self.wyniki = cast(tuple[WynikTworzenia, ...], w)
            self._pokaz_wyniki()
            self.podsumowanie.setText(podsumuj_wysylke(self.wyniki))
            self.podsumowanie.show()
            self.info.setText("Przelicznik cen: sprawdź wynik w Szczegółach wysyłki.")

        self._zadanie(praca, gotowe, "Przelicznik cen Allegro")

    def _dane_edycji(self, row: int) -> DaneEdycjiSzkicu | None:
        if row < len(self.plany):
            self.metadane_edycji.zapamietaj((self.plany[row],))
        return self.metadane_edycji.odczytaj(self.oferty[row], self._ustawienia(row))

    def _metadane_do_edycji(
        self, rows: tuple[int, ...], ponow: Callable[[], None], *, sledz_wiersz: bool = True
    ) -> bool:
        missing = {
            self.metadane_edycji.klucz(self.oferty[i], self._ustawienia(i))
            for i in rows
            if self._dane_edycji(i) is None
        }
        if not missing:
            return True
        if None in missing or any(k and k[0] == "ean" for k in missing):
            self.info.setText(
                "Wybierz produkt z katalogu lub Nowy produkt w Allegro i jego kategorię."
            )
            return False
        keys = tuple(sorted(k for k in missing if k is not None))
        current_row = self.tabela.currentRow()
        selection = self.wybrane()
        snapshot = tuple((self.oferty[i], self._ustawienia(i)) for i in rows)

        def pobierz() -> dict[KluczMetadanych, ProduktSzkicu]:
            result = {}
            for key in keys:
                if self.stop.is_set():
                    break
                result[key] = (
                    self.serwis.api.nowy_produkt(self.sesja, key[1])
                    if key[0] == "kategoria"
                    else self.serwis.api.produkt_szkicu(self.sesja, key[1])
                )
            return result

        def gotowe(value: object) -> None:
            if self.nieaktualny or self.stop.is_set():
                return
            self.metadane_edycji.produkty.update(cast(dict[KluczMetadanych, ProduktSzkicu], value))
            if (
                (not sledz_wiersz or self.tabela.currentRow() == current_row)
                and self.wybrane() == selection
                and tuple((self.oferty[i], self._ustawienia(i)) for i in rows) == snapshot
            ):
                ponow()
            else:
                self.info.setText(
                    "Pobrano metadane. Wybierz ponownie ustawienia dla bieżącej pozycji."
                )

        self._zadanie(pobierz, gotowe, "Pobieranie parametrów wybranej kategorii / produktu")
        return False

    def ustaw_vat(self) -> None:
        if self.trwa or self.nieaktualny:
            return
        rows = self.wybrane() or tuple(
            i for i in range(len(self.oferty)) if not self.tabela.isRowHidden(i)
        )
        if not rows or not self._sprawdz_edycje(rows):
            return

        def kategoria(row: int) -> str:
            u = self._ustawienia(row)
            dane = self._dane_edycji(row)
            return u.kategoria if u.nowy else dane.produkt.kategoria if dane else ""

        missing = tuple(i for i in rows if not kategoria(i))
        if missing and not self._metadane_do_edycji(missing, self.ustaw_vat):
            return
        if any(not kategoria(i) for i in rows):
            QMessageBox.information(
                self,
                "VAT — wybierz kategorię",
                "Najpierw wybierz kategorię lub produkt Allegro i sprawdź paczkę.",
            )
            return
        categories = {kategoria(i) for i in rows}
        if len(categories) != 1:
            QMessageBox.information(
                self,
                "VAT — jedna kategoria",
                "Stawki zależą od kategorii. Zaznacz grupę ofert jednej kategorii.",
            )
            return
        category = next(iter(categories))
        d = VATAllegro(
            self,
            category,
            len(rows),
            self._ustawienia(rows[0]).vat,
            lambda: self.serwis.api.vat_kategorii(self.sesja, category, True),
            lambda ident: self.serwis.api.vat_oferty(self.sesja, ident, category),
            self.uruchom,
            lambda: not self.nieaktualny,
            konto=self.sesja.konto.login,
        )
        if d.exec() == QDialog.DialogCode.Accepted and not self.nieaktualny:
            for i in rows:
                self.ustawienia[i] = replace(self._ustawienia(i), vat=d.wynik)
            self._uniewaznij_wiersze(rows)

    def ustaw_sprzedaz(self, krok: int = 0) -> None:
        if self.trwa or self.nieaktualny:
            return
        rows = self.wybrane() or tuple(
            i for i in range(len(self.oferty)) if not self.tabela.isRowHidden(i)
        )
        if not rows or not self._sprawdz_edycje(rows):
            return

        key = (
            self.sesja.srodowisko.value,
            self.sesja.konto.id,
            *(self.oferty[i].sku for i in rows),
        )
        d = DaneSprzedazyAllegro(
            self,
            SlownikiSprzedazy((), (), (), (), (), ()),
            self._robocze_sprzedazy.get(key, self._ustawienia(rows[0]).sprzedaz),
            len(rows),
            pobierz=lambda: self.serwis.api.slowniki_sprzedazy(self.sesja, True, True),
            odnow_polaczenie=self._odnow_polaczenie,
            uruchom=self.uruchom,
            aktualne=lambda: not self.nieaktualny,
            szablony_ofert=self.szablony_ofert,
            zapisz_roboczo=lambda value: self._robocze_sprzedazy.__setitem__(key, value),
        )
        d.tabs.setCurrentIndex(max(0, min(2, krok)))
        row = rows[0]
        if len(rows) == 1 and row < len(self.wyniki):
            reason = self.wyniki[row].komunikat.casefold()
            for words, field, page in (
                (("producent", "responsibleproducer"), d.producent, 0),
                (("osob", "responsibleperson"), d.osoba, 0),
                (("dostaw", "delivery"), d.dostawa, 1),
                (("zwrot",), d.zwroty, 2),
                (("reklamac",), d.reklamacje, 2),
                (("gwaranc",), d.gwarancja, 2),
            ):
                if any(word in reason for word in words):
                    d.tabs.setCurrentIndex(page)
                    QTimer.singleShot(0, d, field.setFocus)
                    break
        if d.exec() == QDialog.DialogCode.Accepted and d.wynik and not self.nieaktualny:
            self._robocze_sprzedazy.pop(key, None)
            for row in rows:
                self.ustawienia[row] = replace(self._ustawienia(row), sprzedaz=d.wynik)
            self._uniewaznij_wiersze(rows)
            self._potwierdz_ustawienia(
                f"✓ Zastosowano GPSR, dostawę i warunki sprzedaży do {len(rows)} ofert. "
                "Ustawienia zatwierdzone w paczce. Oferty nie zostały wysłane."
            )

    def edytuj_masowo(self) -> None:
        rows = self.wybrane()
        if not rows or self.trwa or self.nieaktualny:
            self.info.setText("Zaznacz pozycje do edycji (Ctrl/Shift lub Zaznacz widoczne).")
            return
        if not self._sprawdz_edycje(rows):
            return
        d = MasowaPaczkaAllegro(self, tuple((self.oferty[i], self._ustawienia(i)) for i in rows))
        if d.exec() != QDialog.DialogCode.Accepted or self.nieaktualny or not d.wynik:
            return
        oferty = list(self.oferty)
        for i, (o, u) in zip(rows, d.wynik, strict=True):
            oferty[i], self.ustawienia[i], self.ilosci[i] = o, u, u.ilosc
        self.oferty = tuple(oferty)
        self._uniewaznij_wiersze(rows)

    def _szczegoly_wyniku(self) -> None:
        self._wybor()
        self._odswiez_pomoc()
        row = self.tabela.currentRow()
        if not self.trwa and 0 <= row < len(self.wyniki):
            self.info.setText(
                self.wyniki[row].stan + " • Pełny powód i następny krok w panelu powyżej."
            )

    def _odswiez_pomoc(self) -> None:
        if not hasattr(self, "pomoc_wysylki"):
            return
        row = self.tabela.currentRow()
        if self._blad_operacji and not self.trwa and not self.nieaktualny:
            self._wiersz_pomocy = next(
                (i for i in range(len(self.oferty)) if not self.tabela.isRowHidden(i)), None
            )
            check_result = bool(self.plany)
            self.pomoc_wysylki.pokaz(
                "Operacja",
                PomocWysylki(
                    "Nie udało się zakończyć operacji",
                    self._blad_operacji,
                    "Przeczytaj pełny powód. Jeśli błąd dotyczy połączenia, sprawdź Ustawienia → "
                    "Integracje → Allegro. Jeśli rozpoczęto tworzenie, nie ponawiaj go bez "
                    "sprawdzenia wyników. W przeciwnym razie popraw wskazane dane "
                    "i sprawdź paczkę.",
                    "wynik" if check_result else "sprawdz",
                    "Sprawdź wyniki wysyłki" if check_result else "Sprawdź paczkę",
                ),
                self._wiersz_pomocy is not None,
            )
            return
        if row < 0 or row >= len(self.oferty) or self.tabela.isRowHidden(row):
            visible = [(i, w) for i, w in enumerate(self.wyniki) if not self.tabela.isRowHidden(i)]
            row = next(
                (
                    i
                    for i, w in visible
                    if w.stan
                    not in {
                        "Gotowa do utworzenia",
                        "Utworzono szkic",
                        "Szkic kompletny",
                        "Już na Allegro",
                        "Opublikowane",
                    }
                ),
                visible[0][0] if visible else -1,
            )
        self._wiersz_pomocy = row if row >= 0 else None
        if row < 0:
            self.pomoc_wysylki.pokaz("", None, False)
            return
        result = (
            self.wyniki[row]
            if row < len(self.wyniki)
            else WynikTworzenia(
                self.oferty[row].sku, "Nie sprawdzono", "Nie sprawdzono jeszcze danych tej oferty."
            )
        )
        pomoc = pomoc_wysylki(result)
        if (
            pomoc.akcja == "utworz"
            and self.katalog_uzytkownika is not None
            and self.zapis_lokalny.isChecked()
            and not self.producent_lokalny.currentText().strip()
        ):
            pomoc = replace(
                pomoc,
                kroki="Najpierw wybierz lub wpisz producenta w polu "
                "„Producent lokalny”.\n" + pomoc.kroki,
                akcja="producent",
                przycisk="Wybierz producenta lokalnego",
            )
        if pomoc.akcja == "utworz" and len(self.wybrane()) > 1:
            pomoc = replace(pomoc, przycisk="Utwórz zaznaczone szkice…")
        if len(self.wybrane()) > 1 and pomoc.akcja in AKCJE_BEZPOSREDNIE:
            pomoc = replace(pomoc, akcja="popraw", przycisk="Popraw wybrane…")
        if self.trwa:
            pomoc = replace(pomoc, tytul="Trwa operacja — poczekaj na wynik", akcja="", przycisk="")
        elif self.nieaktualny:
            pomoc = replace(
                pomoc,
                kroki="Zmieniono konto lub dane sesji. Otwórz przygotowanie "
                "ponownie dla właściwego konta. Nie wysyłaj z nieaktualnego okna.",
                akcja="",
                przycisk="",
            )
        enabled = not self.trwa and not self.nieaktualny
        if pomoc.akcja == "utworz":
            enabled = enabled and self._mozna_wyslac(row)
        if pomoc.akcja == "popraw" or pomoc.akcja in AKCJE_BEZPOSREDNIE:
            enabled = enabled and self._edytowalny(row)
        if pomoc.akcja in {"wynik", "blokada"}:
            enabled = enabled and bool(self.plany)
        self.pomoc_wysylki.pokaz(result.sku, pomoc, enabled)

    def _akcja_pomocy(self, akcja: str) -> None:
        row = self._wiersz_pomocy
        if self.trwa or self.nieaktualny or row is None or not 0 <= row < len(self.oferty):
            return
        if self.tabela.isRowHidden(row):
            return
        direct = AKCJE_BEZPOSREDNIE
        if akcja in direct and not self._edytowalny(row):
            return
        if row not in self.wybrane() or akcja in direct:
            self.tabela.clearSelection()
            self.tabela.selectRow(row)
        self.tabela.setCurrentCell(row, 4, QItemSelectionModel.SelectionFlag.NoUpdate)
        callbacks = {
            "popraw": self.popraw_wybrane,
            "parametry": self.uzupelnij,
            "gpsr": self.ustaw_sprzedaz,
            "dostawa": lambda: self.ustaw_sprzedaz(1),
            "warunki": lambda: self.ustaw_sprzedaz(2),
            "vat": self.ustaw_vat,
            "kategoria": self.nowy_produkt,
            "dane": self.edytuj_masowo,
            "sprawdz": self.przygotuj,
            "utworz": self.tworz,
            "wynik": self.sprawdz_wymagajace,
            "blokada": self.sprawdz_blokade,
            "szczegoly": self.pokaz_szczegoly,
            "otworz": self.otworz_zapisany_szkic,
            "polaczenie": self.polaczenie_zadane.emit,
            "producent": self.producent_lokalny.setFocus,
            "zapis_lokalny": self.zapis_lokalny.setFocus,
        }
        callback = callbacks.get(akcja)
        if callback is not None:
            callback()

    def _wybierz_wiersze_wyniku(self, rows: tuple[int, ...]) -> bool:
        valid = tuple(i for i in rows if 0 <= i < len(self.oferty))
        if not valid:
            return False
        self.filtr.setCurrentIndex(0)
        self.wiersz_wyniku_wybrany.emit(valid[0])
        self._filtruj()
        self.tabela.clearSelection()
        valid = tuple(row for row in valid if not self.tabela.isRowHidden(row))
        if not valid:
            self.info.setText("Pozycja jest ukryta przez filtry. Wyczyść filtry paczki.")
            return False
        for row in valid:
            self.tabela.selectionModel().select(
                self.tabela.model().index(row, 0),
                QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Rows,
            )
        self.tabela.setCurrentCell(valid[0], 0, QItemSelectionModel.SelectionFlag.NoUpdate)
        self.tabela.scrollToItem(self._komorka(valid[0], 0))
        self.tabela.setFocus()
        self._szczegoly_wyniku()
        return True

    def pokaz_szczegoly(self, *, zakres: tuple[int, ...] | None = None) -> None:
        if not self.wyniki:
            return

        def przejdz(row: int) -> None:
            self._wybierz_wiersze_wyniku((row,))

        def ponow(rows: tuple[int, ...]) -> None:
            if self._wybierz_wiersze_wyniku(rows):
                QTimer.singleShot(0, self.sprawdz_blokade)

        dialog = SzczegolyWysylki(
            self,
            self.wyniki,
            f"{self.sesja.konto.login} · {self.sesja.srodowisko.value}",
            przejdz,
            ponow,
            bool(self.plany) and not self.trwa and not self.nieaktualny,
            sprawdz=self.sprawdz_z_raportu,
            do_sprawdzenia=self._odczytywalne_wyniki(),
            zakres=frozenset(zakres) if zakres is not None else None,
            raport_csv=self.raport_wysylki,
            kontekst_raportu=KontekstRaportu(self.sesja.konto.login, self.sesja.srodowisko.value),
            uruchom=self.uruchom,
        )
        dialog.exec()
        dialog.deleteLater()

    def sprawdz_wymagajace(self) -> None:
        if self.trwa or self.nieaktualny:
            return
        rows = tuple(
            i
            for i in self.zakres_wysylki()
            if i < len(self.wyniki) and self.wyniki[i].stan in STANY_DO_SPRAWDZENIA
        )
        if not rows:
            self.info.setText("Brak wyników wymagających sprawdzenia w bieżącym zakresie.")
            return
        self.sprawdz_z_raportu(rows)

    def _odczytywalne_wyniki(self) -> frozenset[int]:
        if self.trwa or self.nieaktualny:
            return frozenset()
        return frozenset(
            i
            for i, p in enumerate(self.plany)
            if i < len(self.wyniki)
            and not p.bledy
            and p.produkt is not None
            and p.oferta.sku == self.wyniki[i].sku
            and (p.konto, p.srodowisko) == (self.sesja.konto.id, self.sesja.srodowisko.value)
        )

    def _postep_odczytu(self, done: int, total: int, sku: str) -> None:
        if not self.trwa or self.nieaktualny:
            return
        self._postep_etapu("Odczyt zaznaczonych wyników Allegro", done, total)
        if not self.stop.is_set():
            self.info.setText(
                f"Sprawdzono {done} z {total} zaznaczonych · {sku}. Tylko odczyt Allegro."
            )

    def sprawdz_z_raportu(self, rows: tuple[int, ...]) -> None:
        if self.trwa or self.nieaktualny:
            return
        if (
            not rows
            or len(set(rows)) != len(rows)
            or not set(rows).issubset(self._odczytywalne_wyniki())
        ):
            self.info.setText(
                "Zaznaczone pozycje wymagają aktualnego planu Allegro. Nie uruchomiono odczytu."
            )
            return
        session = self.sesja
        previous = self.wyniki
        request = ZlecenieOdczytuSzkicow(session, self.plany, rows, previous)
        service = SprawdzWynikiSzkicow(self.serwis)

        def done(value: object) -> None:
            if self.nieaktualny or self.sesja is not session:
                self.info.setText("Zmieniono sesję. Nie zastosowano odczytanych wyników.")
                return
            report = cast(RaportOdczytuSzkicow, value)
            results = list(previous)
            for i, result in report.aktualizacje:
                results[i] = result
            self.wyniki = tuple(results)
            self._pokaz_wyniki()
            summary = (
                f"Sprawdzono {len(report.aktualizacje)} z {report.wybranych} "
                "zaznaczonych pozycji Allegro."
            )
            self.podsumowanie.setText(
                summary + "\nWyniki całej paczki: " + licz_wyniki(self.wyniki).tekst
            )
            self.podsumowanie.show()
            self.info.setText(
                summary
                + (
                    " Zatrzymano dalszy odczyt: " + report.zatrzymano
                    if report.zatrzymano
                    else " Otwórz Szczegóły wysyłki, aby przeczytać wyniki."
                )
            )

        self._zadanie(
            lambda: service.wykonaj(
                request,
                stop=self.stop.is_set,
                nieaktualne=lambda: self.nieaktualny or self.sesja is not session,
                postep=lambda n, total, sku: self.postep_odczytu.emit(n, total, sku),
            ),
            done,
            "Odczyt zaznaczonych wyników Allegro",
        )
        if self.trwa:
            self._postep_odczytu(0, len(rows), "Rozpoczęcie")

    def _przywroc_dobor(self) -> None:
        rows = self.wybrane()
        if not rows or self.trwa or self.nieaktualny or not self._sprawdz_edycje(rows):
            return
        self._reczne_dopasowania.difference_update(rows)
        self.automatyczny_dobor.setChecked(True)
        self._uniewaznij_wiersze(rows)

    def _plan_po_doborze(self, row: int, value: object) -> None:
        if not self.trwa or self.nieaktualny or not 0 <= row < len(self.plany):
            return
        plan = cast(PlanNowegoSzkicu, value)
        plans = list(self.plany)
        plans[row] = plan
        self.plany = self._ostatnie_plany = tuple(plans)
        self.ustawienia[row] = plan.ustawienia
        self.metadane_edycji.zapamietaj((plan,))
        if plan.produkt:
            self._komorka(row, 2).setToolTip(
                f"{plan.produkt.nazwa}\n{plan.produkt.id}\nKategoria: {plan.produkt.kategoria}\n"
                "Dobór automatyczny podczas wysyłki"
            )
        self._komorka(row, 2).setText(
            ("Nowy produkt · " if plan.ustawienia.nowy else "")
            + (plan.produkt.nazwa if plan.produkt else "Do wyboru")
        )

    def _postep_etapu(self, etap: str, zakonczone: int, razem: int) -> None:
        self.etap_postepu = etap
        wyjasnienie = opis_etapu(etap)[1]
        self.info.setToolTip(wyjasnienie)
        if wyjasnienie and not self.stop.is_set():
            self.info.setText(wyjasnienie)
        self.pasek.setRange(0, max(1, razem))
        self.pasek.setValue(max(0, min(zakonczone, razem)))
        self.pasek.setFormat(f"{etap} • {zakonczone}/{razem} • %p%")
        self.wybor_zmieniony.emit()

    def _postep(self, numer: int, sku: str) -> None:
        if self.stop.is_set():
            return
        _, wyjasnienie = opis_etapu(self.etap_postepu)
        self.info.setText(f"Pozycja {numer} • {sku}. " + wyjasnienie)
        self.info.setToolTip(self.info.text())

    def _opis_gotowosci(self) -> str:
        if self.trwa:
            return "Gotowość sprawdzona\nTrwa operacja — poczekaj"
        if self._blad_operacji:
            return "Gotowość sprawdzona\nSprawdź wynik operacji"
        return "Gotowa do wysłania\nJeszcze nie wysłano"

    def _odswiez_opisy_gotowosci(self) -> None:
        for i, wynik in enumerate(self.wyniki):
            if wynik.stan != "Gotowa do utworzenia":
                continue
            widget = self.tabela.cellWidget(i, 4)
            if widget is None:
                continue
            label = widget.findChild(QLabel, "opisGotowosci")
            if label is not None:
                label.setText(self._opis_gotowosci())
                widget.setAccessibleName(self._opis_gotowosci().replace("\n", " — "))

    def _przyciski(self) -> None:
        self._zastosuj_odnowienie()
        self.szczegoly_przycisk.setEnabled(bool(self.wyniki) and not self.trwa)
        self.zapis_lokalny.setEnabled(not self.trwa and not self.nieaktualny)
        self.producent_lokalny.setEnabled(
            not self.trwa and not self.nieaktualny and self.zapis_lokalny.isChecked()
        )
        for b in self.przyciski:
            b.setEnabled(not self.trwa and not self.nieaktualny)
        self.utworz_przycisk.setEnabled(
            not self.trwa and not self.nieaktualny and any(not p.bledy for p in self.plany)
        )
        self.eksport.setEnabled(not self.trwa and bool(self.wyniki))
        self.formularz.setEnabled(not self.trwa and not self.nieaktualny)
        self.kompletny.setEnabled(not self.trwa and not self.nieaktualny)
        self.automatyczny_dobor.setEnabled(not self.trwa and not self.nieaktualny)
        self.anuluj.setText(
            "Zatrzymywanie…" if self.trwa and self.stop.is_set() else "Zatrzymaj serię"
        )
        self.anuluj.setEnabled(self.trwa and not self.stop.is_set())
        self.anuluj.setVisible(self.trwa)
        self._wybor()
        self._odswiez_opisy_gotowosci()
        self._odswiez_pomoc()
        self._odswiez_podsumowanie()

    def _uniewaznij_wiersze(self, rows: tuple[int, ...]) -> None:
        self._potwierdzenie_ustawien = False
        self._zmienione.update(i for i in rows if self._edytowalny(i))
        if self.plany:
            self._ostatnie_plany = self.plany
        self.metadane_edycji.zapamietaj(self.plany)
        self.duplikaty.clear()
        self.plany = ()
        self.wyniki = (
            tuple(
                WynikTworzenia(
                    o.sku,
                    "Nie sprawdzono",
                    "Dane robocze. Przygotuj paczkę do wysyłki po zakończeniu zmian.",
                )
                if self._edytowalny(i)
                and (
                    i >= len(self.wyniki) or self.wyniki[i].stan not in {"Odrzucono", "Do poprawy"}
                )
                else self.wyniki[i]
                for i, o in enumerate(self.oferty)
            )
            if self.wyniki
            else ()
        )
        self._pokaz_wyniki()
        for i, offer in enumerate(self.oferty):
            if self._edytowalny(i):
                self._komorka(i, 0).setText(offer.sku)
                self._komorka(i, 1).setText(offer.tytul)
                self._komorka(i, 2).setText(
                    ("Kategoria " + self._ustawienia(i).kategoria)
                    if self._ustawienia(i).nowy
                    else "Do sprawdzenia"
                )
                self._komorka(i, 3).setText(self._ustawienia(i).cena or offer.cena)
                self._komorka(i, 6).setText(str(self._ustawienia(i).ilosc))
        self._przyciski()
        self.info.setText("Zmiany zapisane roboczo. Na końcu kliknij Przygotuj do wysyłki.")

    def uniewaznij(self) -> None:
        self._uniewaznij_wiersze(tuple(range(len(self.oferty))))

    def odnow_sesje(self, stara: SesjaAllegro, nowa: SesjaAllegro) -> None:
        previous = self._odnowiona_sesja or self.sesja
        if self.nieaktualny:
            return
        if previous is not stara or not kontynuacja_sesji(stara, nowa):
            self.zmiana_sesji()
            return
        self._odnowiona_sesja = nowa
        self._zastosuj_odnowienie()

    def _zastosuj_odnowienie(self) -> None:
        if not self.trwa and not self.nieaktualny and self._odnowiona_sesja is not None:
            self.sesja = self._odnowiona_sesja
            self._odnowiona_sesja = None

    def zmiana_sesji(self) -> None:
        self._robocze_sprzedazy.clear()
        self.nieaktualny = True
        self.metadane_edycji.produkty.clear()
        self.stop.set()
        self.info.setText(
            "Sesja konta zmieniła się. Zatrzymano dalsze żądania; zachowaj "
            "raport i otwórz plan ponownie."
        )
        self._przyciski()

    def _zadanie(
        self,
        funkcja: Callable[[], object],
        sukces: Callable[[object], None],
        opis_pracy: str = "Przygotowanie Allegro",
    ) -> None:
        if self.trwa or self.nieaktualny:
            return
        self._potwierdzenie_ustawien = False
        self.etap_postepu = opis_pracy
        self.info.setText(opis_pracy + ". " + opis_etapu(opis_pracy)[1])
        self.trwa = True
        self._blad_operacji = ""
        self.stop.clear()
        self.pasek.setRange(0, 1)
        self.pasek.setValue(0)
        self.praca_zmieniona.emit(True, opis_pracy)
        self.pasek.show()
        self._przyciski()

        def gotowe(wynik: object) -> None:
            if not self.stop.is_set():
                self.pasek.setValue(self.pasek.maximum())
            self.trwa = False
            self._zastosuj_odnowienie()
            self._wysylany_indeks = None
            self.pasek.hide()
            sukces(wynik)
            self._przyciski()
            self.praca_zmieniona.emit(
                False,
                self.podsumowanie.text()
                if not self.podsumowanie.isHidden()
                else "Operacja zakończona",
            )

        def blad(kod: str, opis: str) -> None:
            self._blad_operacji = opis
            if self._wysylany_indeks is not None:
                i = self._wysylany_indeks
                previous = self.wyniki[i] if i < len(self.wyniki) else None
                self._wynik_na_zywo(
                    i,
                    WynikTworzenia(
                        self.oferty[i].sku,
                        "Wymaga sprawdzenia",
                        "Przerwano obsługę pozycji. Sprawdź wynik przed ponowieniem. " + opis,
                        previous.ident if previous else "",
                    ),
                )
            self.trwa = False
            self._zastosuj_odnowienie()
            self._wysylany_indeks = None
            self.pasek.hide()
            self.info.setText(opis if len(opis) <= 180 else opis[:180] + "… Pełny powód powyżej.")
            self.info.setToolTip(opis)
            self._przyciski()
            self.praca_zmieniona.emit(False, "Błąd: " + opis)

        self.uruchom(funkcja, gotowe, blad)

    def _zmien_tryb_doboru(self, enabled: bool) -> None:
        if enabled:
            self._odrzucone_kategorie.clear()
        self.uniewaznij()

    def _ustawienia(self, i: int) -> UstawieniaSzkicu:
        return replace(
            self.ustawienia.get(i, UstawieniaSzkicu("", 1)),
            waluta=str(self.waluta.currentData()),
            ilosc=self.ilosci.get(i, self.ilosc.value()),
            gotowosc=self.kompletny.isChecked(),
            automatyczny=self.automatyczny_dobor.isChecked()
            and i not in self._odrzucone_kategorie
            and (
                i not in self._reczne_dopasowania
                or not self.ustawienia.get(i, UstawieniaSzkicu("", 1)).produkt
            ),
        )

    def przygotuj(
        self,
        *,
        po_przygotowaniu: Callable[[], None] | None = None,
        wznow_odrzucone: frozenset[int] = frozenset(),
    ) -> None:
        if self.trwa or self.nieaktualny:
            return
        poprzednie = self.wyniki
        stare_plany = self.plany or self._ostatnie_plany
        zmienione = frozenset(self._zmienione)
        if stare_plany:
            self._ostatnie_plany = stare_plany
        self.duplikaty.clear()
        self.plany = ()
        ustawienia = tuple(self._ustawienia(i) for i in range(len(self.oferty)))
        kontrolowane = frozenset(i for i in range(len(self.oferty)) if self._edytowalny(i))

        def postep_zdjec(n: int, total: int, sku: str) -> None:
            self.postep_etapu.emit("Kontrola zdjęć", n, total)
            self.postep.emit(n, sku)

        def postep_odczytow(done: int, total: int, i: int) -> None:
            self.postep_etapu.emit("Sprawdzanie ofert", done, total)
            self.postep.emit(i + 1, self.oferty[i].sku)

        def zadanie() -> tuple[PlanNowegoSzkicu, ...]:
            self.postep_etapu.emit("Sprawdzanie ofert", 0, len(self.oferty))
            plans = przygotuj_paczke(
                self.serwis,
                self.sesja,
                self.oferty,
                ustawienia,
                poprzednie,
                stare_plany,
                self.stop.is_set,
                postep_odczytow,
            )
            if self.obrazy.serwis is not None:
                plans = KontrolaZdjecPaczki(self.obrazy.serwis).sprawdz(
                    plans,
                    kontrolowane.intersection(range(len(plans))),
                    self.stop.is_set,
                    postep_zdjec,
                )
            return plans

        def gotowe(w: object) -> None:
            self.plany = cast(tuple[PlanNowegoSzkicu, ...], w)
            self._ostatnie_plany = self.plany + stare_plany[len(self.plany) :]
            self.metadane_edycji.zapamietaj(self.plany)
            for i, plan in enumerate(self.plany):
                if plan.ustawienia.automatyczny:
                    self.ustawienia[i] = plan.ustawienia
            self.wyniki = tuple(
                poprzednie[i]
                if i < len(poprzednie)
                and (
                    not mozna_poprawic_przed_utworzeniem(poprzednie[i])
                    or (
                        poprzednie[i].stan == "Odrzucono"
                        and i not in zmienione
                        and not (
                            i in wznow_odrzucone
                            and stan_wysylki(poprzednie[i]).grupa == "wstrzymane"
                            and not poprzednie[i].ident
                        )
                    )
                )
                else WynikTworzenia(
                    p.oferta.sku,
                    "Do poprawy" if p.bledy else "Gotowa do utworzenia",
                    "; ".join(p.bledy)
                    or "Sprawdź nazwę dopasowanego produktu przed potwierdzeniem.",
                )
                for i, p in enumerate(self.plany)
            )
            self._zmienione.difference_update(range(len(self.plany)))
            self.wyniki += tuple(
                WynikTworzenia(
                    o.sku, "Nie sprawdzono", "Sprawdzanie zostało przerwane. Nie wysłano tworzenia."
                )
                if i >= len(poprzednie)
                else poprzednie[i]
                for i, o in enumerate(self.oferty[len(self.plany) :], len(self.plany))
            )
            self._pokaz_plan()
            if self._poprawiane:
                rows = self._poprawiane
                self._poprawiane = ()
                self.filtr.setCurrentIndex(0)
                self.tabela.clearSelection()
                for row in rows:
                    self.tabela.selectionModel().select(
                        self.tabela.model().index(row, 0),
                        QItemSelectionModel.SelectionFlag.Select
                        | QItemSelectionModel.SelectionFlag.Rows,
                    )
            self.info.setText(
                f"Sprawdzono {len(self.plany)} pozycji. "
                f"Do wysłania: {sum(self._mozna_wyslac(i) for i in range(len(self.plany)))}. "
                f"Do poprawy: {sum(bool(p.bledy) for p in self.plany)}."
            )

            if po_przygotowaniu is not None and not self.stop.is_set() and not self.nieaktualny:
                QTimer.singleShot(0, self, po_przygotowaniu)

        self._zadanie(zadanie, gotowe)

    def _komorka(self, row: int, col: int) -> QTableWidgetItem:
        item = self.tabela.item(row, col)
        if item is None:
            item = QTableWidgetItem()
            self.tabela.setItem(row, col, item)
        return item

    def _pokaz_plan(self) -> None:
        for i, p in enumerate(self.plany):
            self._komorka(i, 2).setText(
                ("Nowy produkt • " if p.ustawienia.nowy else "") + p.produkt.nazwa
                if p.produkt
                else "Wybierz lub utwórz produkt"
            )
            self._komorka(i, 2).setToolTip(
                f"{p.produkt.nazwa}\n{p.produkt.id}\nKategoria: {p.produkt.kategoria}"
                + ("\nDobór automatyczny" if p.ustawienia.automatyczny else "\nWybór ręczny")
                if p.produkt
                else ""
            )
            self._komorka(i, 1).setText(p.oferta.tytul)
            self._komorka(i, 1).setToolTip(p.oferta.tytul)
            self._komorka(i, 6).setText(str(p.ustawienia.ilosc))
            self._komorka(i, 3).setText(
                (p.ustawienia.cena or p.oferta.cena) + " " + p.ustawienia.waluta
            )
        self._pokaz_wyniki()
        self._filtruj()

    def _pokaz_wyniki(self) -> None:
        for i, w in enumerate(self.wyniki):
            self._pokaz_wynik(i, w)
        for i, w in enumerate(self.wyniki):
            if w.stan == "Odrzucono" or (w.stan == "Do poprawy" and i not in self._odrzucenia):
                self._odrzucenia[i] = w
        self.szczegoly_przycisk.setEnabled(bool(self.wyniki))
        self._filtruj()
        self._odswiez_pomoc()
        self._odswiez_podsumowanie()

    def _pokaz_wynik(self, i: int, w: WynikTworzenia) -> None:
        item = self._komorka(i, 4)
        item.setData(Qt.ItemDataRole.AccessibleTextRole, w.stan)
        if w.stan == "Gotowa do utworzenia" and not self.status_delegowany:
            item.setText("")
            znak = QWidget()
            status_layout = QHBoxLayout(znak)
            status_layout.setContentsMargins(4, 0, 4, 0)
            status_layout.setSpacing(5)
            symbol = QLabel()
            symbol.setPixmap(ikona("aktywne", "#55B294").pixmap(20, 20))
            status_layout.addWidget(symbol)
            label = etykieta(self._opis_gotowosci())
            label.setObjectName("opisGotowosci")
            status_layout.addWidget(label, 1)
            znak.setAccessibleName(self._opis_gotowosci().replace("\n", " — "))
            znak.setToolTip("Gotowa do utworzenia szkicu. " + w.komunikat)
            self.tabela.setCellWidget(i, 4, znak)
        else:
            poprzedni = self.tabela.cellWidget(i, 4)
            if poprzedni is not None:
                poprzedni.hide()
            self.tabela.removeCellWidget(i, 4)
            item.setText(stan_wysylki(w).tekst)
        pomoc = pomoc_wysylki(w)
        self._komorka(i, 4).setToolTip(w.komunikat + "\n\nCo zrobić:\n" + pomoc.kroki)
        self._komorka(i, 5).setText(w.ident)

    def _wynik_na_zywo(self, i: int, value: object) -> None:
        if not 0 <= i < len(self.oferty):
            return
        w = cast(WynikTworzenia, value)
        if w.sku != self.oferty[i].sku:
            return
        if self._wysylany_indeks == i:
            self._wysylany_indeks = None
        results = list(self.wyniki)
        while len(results) <= i:
            results.append(WynikTworzenia(self.oferty[len(results)].sku, "Nie sprawdzono", ""))
        results[i] = w
        self.wyniki = tuple(results)
        if w.stan in {"Odrzucono", "Do poprawy", "Wstrzymano"}:
            self._odrzucenia[i] = w
        self._pokaz_wynik(i, w)
        self.podsumowanie.setText(podsumuj_wysylke(self.wyniki))
        self._odswiez_podsumowanie()
        self.podsumowanie.show()
        self.wybor_zmieniony.emit()

    def _rozpoczeto_na_zywo(self, i: int) -> None:
        if 0 <= i < len(self.oferty):
            self._wysylany_indeks = i
            old = self.tabela.cellWidget(i, 4)
            if old is not None:
                old.hide()
            self.tabela.removeCellWidget(i, 4)
            self._komorka(i, 4).setText("W trakcie")
            self._komorka(i, 4).setData(Qt.ItemDataRole.AccessibleTextRole, "W trakcie")
            self._komorka(i, 4).setToolTip("Czekamy na odpowiedź Allegro dla tej pozycji.")
            self.wybor_zmieniony.emit()

    def _wybierz_dokladny_zakres(self, rows: tuple[int, ...]) -> bool:
        self.filtr.setCurrentIndex(0)
        self.tabela.clearSelection()
        for row in rows:
            self.tabela.selectionModel().select(
                self.tabela.model().index(row, 0),
                QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Rows,
            )
        if self.wybrane() != rows:
            self.tabela.clearSelection()
            self.info.setText("Wyłącz filtry ukrywające poprawiane pozycje i spróbuj ponownie.")
            return False
        return True

    def _status_podsumowania(self, i: int) -> StanWysylkiUI:
        status = stan_wysylki(self.wyniki[i])
        if status.grupa == "gotowe" and (
            not self._mozna_wyslac(i)
            or i in self._zmienione
            or self._blad_operacji
            or (
                self.katalog_uzytkownika is not None
                and self.zapis_lokalny.isChecked()
                and not self.producent_lokalny.currentText().strip()
            )
        ):
            return StanWysylkiUI("Do poprawy", "popraw", "zloty")
        return status

    def _odswiez_podsumowanie(self) -> None:
        if hasattr(self, "podsumowanie"):
            self.podsumowanie.ustaw(
                self.wyniki,
                not self.trwa and not self.nieaktualny,
                tuple(self._status_podsumowania(i) for i in range(len(self.wyniki))),
            )
            if self.wyniki and any(
                w.stan not in {"Nie sprawdzono", "Gotowa do utworzenia"} for w in self.wyniki
            ):
                self.podsumowanie.show()

    def wybierz_grupe_wyniku(self, grupa: str) -> None:
        if self.trwa or self.nieaktualny:
            return
        rows = tuple(
            i for i, w in enumerate(self.wyniki) if self._status_podsumowania(i).grupa == grupa
        )
        if rows and self._wybierz_wiersze_wyniku(rows):
            self.info.setText(
                f"Zaznaczono {len(rows)} pozycji tej grupy. "
                "Wybierz pozycję, aby zobaczyć powód i następny krok."
            )

    def sprawdz_i_wyslij_pozostale(self) -> None:
        if self.trwa or self.nieaktualny:
            return
        if self.kanaly and self.kanaly.presta.isChecked():
            self.info.setText("Ta akcja dotyczy Allegro. Wybierz wyłącznie Allegro.")
            return
        rows = tuple(
            i
            for i, w in enumerate(self.wyniki)
            if stan_wysylki(w).grupa in {"popraw", "bledy", "niewyslane", "gotowe", "wstrzymane"}
            and self._edytowalny(i)
            and not self.duplikaty.get(i)
        )
        if not rows:
            self.info.setText(
                "Brak niewysłanych pozycji do ponowienia. Niepewne wyniki sprawdź osobno."
            )
            return
        if not self._wybierz_dokladny_zakres(rows):
            return

        def sprawdzone() -> None:
            if self.trwa or self.nieaktualny or self.stop.is_set():
                return
            ready = tuple(i for i in rows if self._mozna_wyslac(i))
            if not ready:
                self.info.setText(
                    "Brak pozycji gotowych do wysłania. "
                    "Wybierz pozycję i skorzystaj ze wskazanego następnego kroku."
                )
                return
            if self._wybierz_dokladny_zakres(ready):
                self.tworz()

        paused = frozenset(i for i in rows if stan_wysylki(self.wyniki[i]).grupa == "wstrzymane")
        self.przygotuj(po_przygotowaniu=sprawdzone, wznow_odrzucone=paused)

    def otworz_zapisany_szkic(self) -> None:
        row = self._wiersz_pomocy
        if row is None or row >= len(self.wyniki):
            return
        wynik = self.wyniki[row]
        if stan_wysylki(wynik).grupa not in {"zapisane", "istniejace"} or not wynik.ident:
            return
        self.otworz_szkic_zadane.emit(wynik.ident)

    def popraw_bledne(self) -> None:
        if self.trwa or self.nieaktualny:
            return
        rows = tuple(
            i
            for i, w in enumerate(self.wyniki)
            if w.stan in {"Odrzucono", "Do poprawy"} and self._edytowalny(i)
        )
        if not rows:
            self.info.setText(
                "Brak błędnych pozycji do poprawienia. Niepewne wyniki sprawdź osobno."
            )
            return
        if self._wybierz_dokladny_zakres(rows):
            self.popraw_wybrane()

    def ponow_poprawione(self) -> None:
        if self.trwa or self.nieaktualny:
            return
        if self.kanaly and self.kanaly.presta.isChecked():
            self.info.setText(
                "Ponów poprawione dotyczy Allegro. Wybierz wyłącznie Allegro jako kanał wysyłki."
            )
            return
        rows = tuple(i for i in sorted(self._odrzucenia) if self._mozna_wyslac(i))
        if not rows:
            self.info.setText(
                "Najpierw popraw błędne pozycje i kliknij Sprawdź paczkę. "
                "Udane i niepewne wyniki nie są ponawiane."
            )
            return
        if self._wybierz_dokladny_zakres(rows):
            self.tworz()

    def wybierz_produkt(self) -> None:
        i = self.tabela.currentRow()
        if not 0 <= i < len(self.oferty) or self.trwa or self.nieaktualny:
            return
        if not self._sprawdz_edycje((i,)):
            return
        d = QDialog(self)
        d.setWindowTitle("Wybierz istniejący produkt z Katalogu Allegro")
        d.resize(700, 240)
        widok = WidokUstawienOfert(
            d,
            "Produkt z katalogu Allegro",
            "Wyszukaj produkt po EAN lub nazwie i wybierz właściwy wynik.",
            "1 oferta",
            wysokosc=560,
        )
        layout = widok.sekcja("Wyszukaj produkt", "search")
        fraza = QLineEdit(self.oferty[i].ean or self.oferty[i].tytul)
        fraza.setAccessibleName("EAN lub nazwa produktu Allegro")
        search = QPushButton("Szukaj w Katalogu Allegro")
        wybor = QComboBox()
        wybor.setAccessibleName("Wyniki wyszukiwania produktów Allegro")
        info = etykieta("Wybór nie tworzy ani nie zmienia produktu w katalogu.")
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Wybierz")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Anuluj")
        buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(False)
        layout.addWidget(etykieta("EAN lub nazwa produktu"))
        layout.addWidget(fraza)
        layout.addWidget(search)
        wyniki = widok.sekcja("Wybierz produkt", "package")
        wyniki.addWidget(etykieta("Wyniki wyszukiwania w katalogu Allegro"))
        wyniki.addWidget(wybor)
        wyniki.addWidget(info)
        widok.stopka(buttons)

        def szukaj() -> None:
            query = fraza.text().strip()
            self.trwa = True
            self._przyciski()
            d.setEnabled(False)

            def gotowe(w: object) -> None:
                self.trwa = False
                self._przyciski()
                d.setEnabled(True)
                wybor.clear()
                for p in cast(tuple[ProduktSzkicu, ...], w):
                    wybor.addItem(p.nazwa + " • " + p.id, p.id)
                buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(wybor.count() > 0)
                info.setText("Wybierz właściwy produkt. Dla kolejnych wyników zawęź wyszukiwanie.")

            def blad(k: str, m: str) -> None:
                self.trwa = False
                self._przyciski()
                d.setEnabled(True)
                info.setText(m)

            self.uruchom(lambda: self.serwis.api.znajdz_produkty(self.sesja, query), gotowe, blad)

        def wybierz() -> None:
            if self.nieaktualny:
                d.reject()
                return
            self._reczne_dopasowania.add(i)
            self.ustawienia[i] = replace(
                self._ustawienia(i),
                produkt=str(wybor.currentData()),
                wartosci=(),
                nowy=False,
                kategoria="",
                zrodla=(),
            )
            d.accept()
            self._uniewaznij_wiersze((i,))

        search.clicked.connect(szukaj)
        buttons.accepted.connect(wybierz)
        buttons.rejected.connect(d.reject)
        d.exec()

    def _zastosuj_kategorie(
        self, i: int, kategoria: str, wszystkie: bool, wiersze: tuple[int, ...] = ()
    ) -> None:
        zmienione = []
        for row in range(len(self.oferty)):
            u = self._ustawienia(row)
            dopasowany = self._dane_edycji(row) is not None and not u.nowy
            if self._edytowalny(row) and (
                row == i or row in wiersze or (wszystkie and not u.produkt and not dopasowany)
            ):
                zmienione.append(row)
                self._reczne_dopasowania.add(row)
                self.ustawienia[row] = replace(
                    u, nowy=True, kategoria=kategoria, produkt="", wartosci=(), zrodla=()
                )
        self._uniewaznij_wiersze(tuple(zmienione))
        if zmienione:
            self._potwierdz_ustawienia(
                f"✓ Kategoria nowego produktu zastosowana • Oferty: {len(zmienione)}. "
                "Uzupełnij parametry kategorii. Oferty nie zostały wysłane."
            )

    def dobierz_kategorie_paczki(self) -> None:
        if self.trwa or self.nieaktualny:
            return
        rows = self.wybrane() or tuple(
            i for i in range(len(self.oferty)) if not self.tabela.isRowHidden(i)
        )
        rows = tuple(
            i
            for i in rows
            if self._wznowienie_kategorii.get(i) != (self.oferty[i], self._ustawienia(i))
        )
        if not rows or not self._sprawdz_edycje(rows):
            return
        snapshot = tuple((self.oferty[i], self._ustawienia(i)) for i in rows)

        def done(value: object) -> None:
            if (
                self.nieaktualny
                or self.stop.is_set()
                or snapshot != tuple((self.oferty[i], self._ustawienia(i)) for i in rows)
            ):
                return
            results = cast(tuple[DoborKategorii, ...], value)
            paused = tuple(r for r in results if r.wstrzymano)
            if all(r.wstrzymano for r in results) and paused:
                self.info.setText(paused[0].komunikat + " Kliknij dobór ponownie po odczekaniu.")
                return
            choices = sprawdz_propozycje(
                self, tuple(self.oferty[i] for i in rows[: len(results)]), results
            )
            if choices is None or self.nieaktualny or self.stop.is_set():
                self.info.setText("Anulowano propozycje. Kategorie pozostały bez zmian.")
                return
            if snapshot != tuple((self.oferty[i], self._ustawienia(i)) for i in rows):
                return
            changed = []
            for row, (i, result) in enumerate(zip(rows, results, strict=False)):
                if result.wstrzymano or snapshot[row][1].produkt:
                    continue
                selected = result.ustawienia
                if row not in choices:
                    selected = replace(selected, nowy=True, kategoria="", wartosci=(), zrodla=())
                    self._odrzucone_kategorie.add(i)
                else:
                    self._odrzucone_kategorie.discard(i)
                self.ustawienia[i] = selected
                self._reczne_dopasowania.add(i)
                if selected.kategoria and result.produkt is not None:
                    self.nazwy_kategorii[selected.kategoria] = result.nazwa
                    self.metadane_edycji.produkty[("kategoria", selected.kategoria)] = (
                        result.produkt
                    )
                changed.append(i)
                if result.produkt is not None:
                    self._wznowienie_kategorii[i] = (self.oferty[i], selected)
            if changed:
                self._uniewaznij_wiersze(tuple(changed))
            for i, result in zip(rows, results, strict=False):
                if result.wstrzymano:
                    continue
                chosen = self._ustawienia(i)
                if chosen.produkt:
                    continue
                self._komorka(i, 2).setText(
                    "Kategoria " + chosen.kategoria
                    if chosen.kategoria
                    else "Wybierz kategorię ręcznie"
                )
                self._komorka(i, 2).setToolTip(result.nazwa or result.komunikat)
            if not paused:
                self._wznowienie_kategorii.clear()
            self.info.setText(
                f"Zastosowano propozycje dla {len(changed)} pozycji. "
                f"Pozostało {len(paused)}. {paused[0].komunikat} "
                "Po odczekaniu kliknij dobór ponownie — kontynuujesz pozostałe pozycje."
                if paused
                else "Propozycje zastosowane. Przygotowanie dobiera kategorie osobno "
                "dla każdej pozycji przy włączonym automacie. Nic nie wysłano."
            )

        self._zadanie(
            lambda: dobierz_kategorie(
                self.serwis,
                self.sesja,
                snapshot,
                lambda: not self.nieaktualny,
                self.stop.is_set,
                ponownie=True,
            ),
            done,
            "Dobór kategorii Allegro",
        )

    def nowy_produkt(self) -> None:
        rows = self.wybrane()
        current = self.tabela.currentRow()
        i = current if current in rows else rows[0] if rows else current
        if (
            not 0 <= i < len(self.oferty)
            or self.tabela.isRowHidden(i)
            or self.trwa
            or self.nieaktualny
        ):
            self.info.setText("Zaznacz pozycję, dla której chcesz przygotować nowy produkt.")
            return
        if not self._sprawdz_edycje(rows or (i,)):
            return
        d = WyborKategoriiAllegro(self, self.oferty[i].tytul, len(rows) or 1)
        fraza, szukaj, wybor = d.fraza, d.szukaj, d.wybor
        razem, info, buttons, ok = d.razem, d.info, d.buttons, d.ok

        def search() -> None:
            query = fraza.text().strip()
            self.trwa = True
            self._przyciski()
            d.setEnabled(False)

            def gotowe(w: object) -> None:
                self.trwa = False
                self._przyciski()
                d.setEnabled(True)
                wybor.clear()
                wybor.addItem("Wybierz kategorię…", "")
                for k in cast(tuple[KategoriaSzkicu, ...], w):
                    wybor.addItem(k.nazwa + " • " + k.id, k.id)
                info.setText(
                    "Wybierz kategorię z listy."
                    if wybor.count() > 1
                    else "Brak kategorii. Zmień wyszukiwaną nazwę."
                )

            def blad(k: str, opis: str) -> None:
                self.trwa = False
                self._przyciski()
                d.setEnabled(True)
                info.setText(opis)

            self.uruchom(lambda: self.serwis.api.kategorie(self.sesja, query), gotowe, blad)

        wybor.currentIndexChanged.connect(lambda: ok.setEnabled(bool(wybor.currentData())))
        szukaj.clicked.connect(search)
        buttons.accepted.connect(d.accept)
        buttons.rejected.connect(d.reject)
        if d.exec() == QDialog.DialogCode.Accepted and not self.nieaktualny and wybor.currentData():
            self._zastosuj_kategorie(
                i, str(wybor.currentData()), razem.isChecked(), rows if razem.isChecked() else ()
            )

    def _zastosuj_parametry(
        self,
        i: int,
        cena: str,
        wartosci: tuple[tuple[str, str], ...],
        zrodla: tuple[tuple[str, str], ...],
        wszystkie: bool,
        pomin_ean: bool | None = None,
    ) -> None:
        if not self._sprawdz_edycje((i,)):
            return
        zmienione = [i]
        p = self._dane_edycji(i)
        if p is None:
            return
        self.ustawienia[i] = replace(
            p.ustawienia,
            cena=cena,
            wartosci=wartosci,
            zrodla=zrodla,
            pomin_ean=p.ustawienia.pomin_ean if pomin_ean is None else pomin_ean,
        )
        if wszystkie and p.ustawienia.nowy:
            for row in range(len(self.oferty)):
                u = self._ustawienia(row)
                if (
                    row != i
                    and self._edytowalny(row)
                    and u.nowy
                    and u.kategoria == p.ustawienia.kategoria
                ):
                    zmienione.append(row)
                    self.ustawienia[row] = replace(
                        u,
                        wartosci=wartosci,
                        zrodla=zrodla,
                        pomin_ean=u.pomin_ean if pomin_ean is None else pomin_ean,
                    )
        self._uniewaznij_wiersze(tuple(zmienione))

    def uzupelnij(self, masowo: bool = False) -> None:
        i = self.tabela.currentRow()
        wybrane = self.wybrane()
        if masowo and wybrane and i not in wybrane:
            i = wybrane[0]
        if not 0 <= i < len(self.oferty) or self.trwa or self.nieaktualny:
            return
        rows = wybrane if masowo else (i,)
        if not rows or not self._sprawdz_edycje(rows):
            return
        if masowo:
            rows = tuple(
                row
                for row in rows
                if (key := self.metadane_edycji.klucz(self.oferty[row], self._ustawienia(row)))
                is not None
                and (key[0] != "ean" or self._dane_edycji(row) is not None)
            )
            if not rows:
                self.info.setText(
                    "Najpierw dobierz kategorie przez Allegro lub wybierz je ręcznie."
                )
                return
            i = i if i in rows else rows[0]
        if not self._metadane_do_edycji(
            rows, lambda: self.uzupelnij(masowo), sledz_wiersz=not masowo
        ):
            return
        p = self._dane_edycji(i)
        if p is None:
            return
        if masowo:
            groups: dict[tuple[str, bool], list[int]] = {}
            for row in rows:
                data = self._dane_edycji(row)
                if data is not None:
                    groups.setdefault((data.produkt.kategoria, data.ustawienia.nowy), []).append(
                        row
                    )
            if len(groups) > 1:
                keys = tuple(groups)
                snapshot = tuple((self.oferty[row], self._ustawienia(row)) for row in rows)
                descriptions = tuple(
                    GrupaParametrowPaczki(
                        category,
                        self.nazwy_kategorii.get(category, "—"),
                        new,
                        tuple(
                            (self.oferty[row].sku, self.oferty[row].tytul)
                            for row in groups[(category, new)]
                        ),
                        sum(self._mozna_wyslac(row) for row in groups[(category, new)]),
                    )
                    for category, new in keys
                )
                selected = wybierz_grupe(self, descriptions)
                if selected is None:
                    return
                if (
                    self.nieaktualny
                    or self.trwa
                    or not 0 <= selected < len(keys)
                    or snapshot != tuple((self.oferty[row], self._ustawienia(row)) for row in rows)
                ):
                    self.info.setText("Dane grup zmieniły się. Otwórz parametry ponownie.")
                    return
                rows = tuple(groups[keys[selected]])
                i = rows[0]
                p = self._dane_edycji(i)
                if p is None:
                    return
        d = QDialog(self)
        d.setWindowTitle("Uzupełnij dane szkicu • " + p.oferta.sku)
        root = QVBoxLayout(d)
        root.setContentsMargins(0, 0, 0, 0)
        url = next(iter(p.oferta.zdjecia), "") or next(
            (e.adres for section in p.oferta.sekcje for e in section if e.typ == "obraz"), ""
        )
        widok = WidokParametrowSzkicu(
            d, p.produkt.nazwa, p.produkt.kategoria, len(rows), self.obrazy.cache.get(url, b"")
        )
        root.addWidget(widok)
        poprzedni_blad = self._odrzucenia.get(i)
        if poprzedni_blad is not None:
            powod = QPlainTextEdit()
            powod.setReadOnly(True)
            powod.setAccessibleName("Powód odrzucenia i wskazówka poprawy")
            powod.setPlainText(self._powod_poprawki(i))
            wiersze = min(3, max(2, powod.document().blockCount()))
            powod.setFixedHeight(powod.fontMetrics().lineSpacing() * wiersze + 20)
            widok.globalne.addWidget(powod)
        pomin_ean = QCheckBox("Nie wysyłaj EAN do Allegro (zachowaj w paczce)")
        pomin_ean.setObjectName("pomin_ean_allegro")
        pomin_ean.setChecked(p.ustawienia.pomin_ean)
        pomin_ean.setToolTip(
            "Pomija EAN z paczki w parametrach i dopasowaniu Allegro. "
            "Nie zmienia PrestaShop. Kategoria może nadal wymagać EAN. "
            "Odznaczenie parametru w edycji masowej oznacza tylko brak jego zmiany."
        )
        widok.ustaw_ean(pomin_ean)
        advanced = QCheckBox("Zaawansowane: zmień źródła wartości")
        source_rows: list[tuple[QFormLayout, QWidget]] = []
        cena = QLineEdit(p.ustawienia.cena or p.oferta.cena)
        cena.setObjectName("cena_szkicu")
        if not masowo:
            widok.dodaj_parametr(
                "Cena brutto (" + p.ustawienia.waluta + ")", False, cena, licz=False
            )
        else:
            widok.wskazowka.setText(
                f"Zaznaczono {len(rows)} pozycji. "
                "Zmień wartość, aby automatycznie zaznaczyć pole do zastosowania. "
                "Odznacz pole, aby zachować jego dotychczasowe wartości."
            )
        zmieniane: dict[str, QCheckBox] = {}
        pola: dict[str, QComboBox | QLineEdit] = {}
        zrodla: dict[str, QComboBox] = {}
        for req in p.produkt.parametry:
            produktowy = req.produktowy or (p.ustawienia.nowy and req.wymagany_produkt)
            wymagany = req.wymagany or (produktowy and req.wymagany_produkt)
            if req.produktowy and not p.ustawienia.nowy:
                continue
            value = dict(p.ustawienia.wartosci).get(req.id, "")
            if req.typ == "dictionary":
                pole = QComboBox()
                pole.addItem("Wybierz wartość", "")
                for ident, nazwa in req.slownik:
                    pole.addItem(nazwa, ident)
                pole.setCurrentIndex(max(0, pole.findData(value)))
                pola[req.id] = pole
            else:
                tekst = QLineEdit(value)
                tekst.setMaxLength(1000)
                pola[req.id] = tekst
            pola[req.id].setAccessibleName(req.nazwa)
            pola[req.id].setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            if isinstance(pola[req.id], QComboBox):
                box = cast(QComboBox, pola[req.id])
                box.setMinimumContentsLength(18)
                box.setSizeAdjustPolicy(
                    QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
                )
            produktowy = req.produktowy or (p.ustawienia.nowy and req.wymagany_produkt)
            wymagany = req.wymagany or (produktowy and req.wymagany_produkt)
            nazwa = req.nazwa + (" *" if wymagany else "")
            if masowo:
                check = QCheckBox(nazwa)
                zmieniane[req.id] = check
                form = widok.dodaj_parametr(req.nazwa, wymagany, pola[req.id], check)
                widget = pola[req.id]
                if isinstance(widget, QComboBox):
                    widget.currentIndexChanged.connect(
                        lambda _idx, check=check: check.setChecked(True)
                    )
                    widget.activated.connect(lambda _idx, check=check: check.setChecked(True))
                else:
                    widget.textEdited.connect(lambda _text, check=check: check.setChecked(True))
            else:
                form = widok.dodaj_parametr(req.nazwa, wymagany, pola[req.id])
            if p.ustawienia.nowy and req.typ != "dictionary":
                source = QComboBox()
                source.setAccessibleName("Źródło parametru " + req.nazwa)
                jawny_kod = domyslne_zrodlo(req) == "sku"
                if jawny_kod:
                    source.addItem("Z paczki — SKU każdego produktu", "sku")
                    source.addItem(
                        "Wpisz ręcznie — wspólna wartość" if masowo else "Wpisz ręcznie", ""
                    )
                    if dict(p.ustawienia.zrodla).get(req.id) == "ean":
                        source.addItem("EAN z paczki — wcześniejsze ustawienie", "ean")
                else:
                    source.addItem("Wspólna wartość wpisana powyżej", "")
                    source.addItem("SKU z każdej pozycji paczki", "sku")
                    source.addItem("EAN z każdej pozycji paczki", "ean")
                source.setCurrentIndex(
                    max(0, source.findData(dict(p.ustawienia.zrodla).get(req.id, "")))
                )
                widget = pola[req.id]

                def odswiez_zrodlo(
                    _index: int = 0,
                    combo: QComboBox = source,
                    control: QComboBox | QLineEdit = widget,
                ) -> None:
                    control.setEnabled(not bool(combo.currentData()))
                    if isinstance(control, QLineEdit):
                        control.setPlaceholderText(
                            "Każdy produkt: własne SKU z paczki"
                            if combo.currentData() == "sku"
                            else "Każdy produkt: własny EAN z paczki"
                            if combo.currentData() == "ean"
                            else "Wpisz wartość do zastosowania"
                        )

                odswiez_zrodlo()
                source.currentIndexChanged.connect(odswiez_zrodlo)
                if masowo:
                    checkbox = zmieniane[req.id]
                    source.activated.connect(
                        lambda _idx, checkbox=checkbox: checkbox.setChecked(True)
                    )
                    source.currentIndexChanged.connect(
                        lambda _idx, checkbox=checkbox: (
                            checkbox.setChecked(True) if checkbox else None
                        )
                    )
                    if isinstance(widget, QLineEdit):
                        widget.textEdited.connect(
                            lambda _text, checkbox=checkbox: (
                                checkbox.setChecked(True) if checkbox else None
                            )
                        )
                widget.setToolTip(
                    (
                        "Wybierz poniżej wpisanie ręczne albo SKU z każdej pozycji paczki."
                        if jawny_kod
                        else "Wartość z bieżącej pozycji. Dla każdej oferty pobierana osobno. "
                        "Źródło zmienisz w Zaawansowane."
                    )
                    if source.currentData()
                    else ""
                )
                zrodla[req.id] = source
                widok.zrodlo(widget, source)
                source.setMinimumContentsLength(18)
                source.setSizeAdjustPolicy(
                    QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
                )
                form.addRow("Sposób uzupełniania" if jawny_kod else "Źródło", source)
                if jawny_kod:
                    sku_button = QPushButton("Użyj SKU każdego produktu")
                    sku_button.setAccessibleName("Użyj SKU: " + req.nazwa)
                    sku_button.setToolTip(
                        "Każdy produkt otrzyma własne SKU z paczki jako numer katalogowy."
                    )

                    sku_check = zmieniane.get(req.id)

                    def ustaw_sku(
                        _checked: bool = False,
                        source: QComboBox = source,
                        check: QCheckBox | None = sku_check,
                    ) -> None:
                        source.setCurrentIndex(source.findData("sku"))
                        if check is not None:
                            check.setChecked(True)

                    sku_button.clicked.connect(ustaw_sku)
                    form.addRow("", sku_button)
                if not jawny_kod:
                    form.setRowVisible(source, False)
                    source_rows.append((form, source))
            if (
                self.szablony_ofert is not None
                and "taryf" in req.nazwa.casefold()
                and isinstance(pola[req.id], QLineEdit)
            ):
                field = cast(QLineEdit, pola[req.id])

                def wstaw_taryfe(value: str, ident: str = req.id, field: QLineEdit = field) -> None:
                    if ident in zrodla:
                        zrodla[ident].setCurrentIndex(zrodla[ident].findData(""))
                    field.setText(value)
                    if ident in zmieniane:
                        zmieniane[ident].setChecked(True)

                form.addRow(
                    "Moje taryfy",
                    WyborSzablonu(d, self.szablony_ofert, "taryfa", field.text, wstaw_taryfe),
                )
        advanced.toggled.connect(
            lambda visible: [f.setRowVisible(w, visible) for f, w in source_rows]
        )
        widok.advanced_layout.addWidget(advanced)
        razem = QCheckBox("Zastosuj parametry i źródła do nowych produktów w tej samej kategorii")
        razem.setObjectName("stosuj_parametry_wspolne")
        razem.setVisible(p.ustawienia.nowy and not masowo)
        widok.opcje.addWidget(razem)
        if masowo:
            tylko_puste = QCheckBox("Uzupełnij tylko puste pola — zachowaj istniejące wartości")
            tylko_puste.setObjectName("tylkoPusteParametry")
            tylko_puste.setToolTip(
                "Dotyczy wyłącznie zaznaczonych parametrów tej grupy. "
                "Zachowuje także źródła SKU/EAN. "
                "Niepoprawne niepuste wartości popraw w zwykłym trybie."
            )
            widok.opcje.addWidget(tylko_puste)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Save).setText("Zastosuj")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Anuluj")
        buttons.accepted.connect(d.accept)
        buttons.rejected.connect(d.reject)
        widok.przyciski(buttons)
        if masowo:
            podsumowanie = widok.podsumowanie

            def odswiez_wybor() -> None:
                count = sum(check.isChecked() for check in zmieniane.values())
                ean_changed = pomin_ean.isChecked() != p.ustawienia.pomin_ean
                podsumowanie.setText(
                    f"Do zastosowania • Pola: {count} • Oferty: {len(rows)}"
                    + (" • zmiana wysyłania EAN" if ean_changed else "")
                    + (" • tylko puste parametry" if tylko_puste.isChecked() else "")
                    + ". Pozostałe wartości zostaną zachowane."
                )
                save = buttons.button(QDialogButtonBox.StandardButton.Save)
                save.setEnabled(bool(count or ean_changed))
                save.setText(f"Zastosuj do {len(rows)} ofert")

            for check in zmieniane.values():
                check.toggled.connect(odswiez_wybor)
            pomin_ean.toggled.connect(odswiez_wybor)
            tylko_puste.toggled.connect(odswiez_wybor)
            odswiez_wybor()
        for button in d.findChildren(QPushButton):
            button.setAutoDefault(False)
        area = d.screen().availableGeometry()
        d.setMinimumSize(min(760, area.width() - 48), min(560, area.height() - 80))
        d.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
        d.setSizeGripEnabled(True)
        d.resize(area.size())
        d.setWindowState(d.windowState() | Qt.WindowState.WindowMaximized)
        current = self.wyniki[i] if i < len(self.wyniki) else self._odrzucenia.get(i)
        reason = current.komunikat.casefold() if current is not None else ""
        targets = sorted(
            (
                req
                for req in p.produkt.parametry
                if req.id in pola
                and re.search(r"(?<!\w)" + re.escape(req.nazwa.casefold()) + r"(?!\w)", reason)
            ),
            key=lambda req: len(req.nazwa),
            reverse=True,
        )
        if targets:
            ident = targets[0].id
            widget = pola[ident]
            card = next((c for c in widok.karty if c.pole is widget), None)
            widok.tabs.setCurrentIndex(0 if card in widok.wymagane_karty else 1)
            if not widget.isEnabled() and ident in zrodla:
                advanced.setChecked(True)
                widget = zrodla[ident]
            QTimer.singleShot(0, d, widget.setFocus)
        snapshot = tuple((self.oferty[row], self._ustawienia(row)) for row in rows)
        if d.exec() == QDialog.DialogCode.Accepted:
            if (
                self.nieaktualny
                or self.trwa
                or snapshot != tuple((self.oferty[row], self._ustawienia(row)) for row in rows)
                or not self._sprawdz_edycje(rows)
            ):
                self.info.setText("Dane zmieniły się podczas edycji. Otwórz parametry ponownie.")
                return
            wartosci = tuple(
                (ident, str(w.currentData()) if isinstance(w, QComboBox) else w.text())
                for ident, w in pola.items()
            )
            sources = tuple(
                (ident, str(w.currentData())) for ident, w in zrodla.items() if w.currentData()
            )
            if masowo:
                chosen = {ident for ident, check in zmieniane.items() if check.isChecked()}
                if not chosen and pomin_ean.isChecked() == p.ustawienia.pomin_ean:
                    self.info.setText("Nie zaznaczono parametrów do zmiany.")
                    return
                updates: dict[int, UstawieniaSzkicu] = {}
                try:
                    for row in rows:
                        old = self._ustawienia(row)
                        values = tuple(v for v in wartosci if v[0] in chosen)
                        sources_for_row = tuple(v for v in sources if v[0] in chosen)
                        if tylko_puste.isChecked():
                            data = self._dane_edycji(row)
                            if data is None:
                                self.info.setText("Brak metadanych grupy. Sprawdź paczkę ponownie.")
                                return
                            updated = uzupelnij_puste_parametry(
                                old, data.produkt, values, sources_for_row
                            )
                        else:
                            updated = zmien_parametry(old, values, sources_for_row)
                        updated = replace(
                            updated,
                            pomin_ean=(
                                pomin_ean.isChecked()
                                if pomin_ean.isChecked() != p.ustawienia.pomin_ean
                                else old.pomin_ean
                            ),
                        )
                        if updated != old or not tylko_puste.isChecked():
                            updates[row] = updated
                except BladAllegro as exc:
                    self.info.setText(str(exc))
                    return
                if not updates:
                    self.info.setText(
                        "Nie zmieniono parametrów. Wybrane pola mają już wartości lub źródła."
                    )
                    return
                self.ustawienia.update(updates)
                self._uniewaznij_wiersze(tuple(updates))
                zakres = "Zmienione oferty" if tylko_puste.isChecked() else "Oferty"
                self._potwierdz_ustawienia(
                    f"✓ Zastosowano parametry • Pola: {len(chosen)} • "
                    f"{zakres}: {len(updates)}. "
                    + ("Uzupełniono tylko braki. " if tylko_puste.isChecked() else "")
                    + "Pozostałe wartości zachowano. Oferty nie zostały wysłane."
                )
            else:
                self._zastosuj_parametry(
                    i,
                    cena.text().strip(),
                    wartosci,
                    sources,
                    razem.isChecked(),
                    pomin_ean.isChecked(),
                )
                self._potwierdz_ustawienia(
                    "✓ Parametry zastosowane w paczce. Oferty nie zostały wysłane."
                )

    def _potwierdz_ustawienia(self, tekst: str) -> None:
        self._potwierdzenie_ustawien = True
        self.info.setText(tekst)
        self.info.show()

    def sprawdz_duplikaty(self) -> None:
        if self.kontrola_duplikatow is None:
            self.info.setText("Sprawdzanie konta jest niedostępne. Otwórz okno z programu VexLab.")
            return
        rows = self.wybrane() or tuple(
            i for i in range(len(self.oferty)) if not self.tabela.isRowHidden(i)
        )
        kontrola = self.kontrola_duplikatow

        def gotowe(w: object) -> None:
            matches = cast(tuple[tuple[IstniejacaOferta, ...], ...], w)
            if self.nieaktualny:
                return
            self.duplikaty.update(zip(rows, matches, strict=True))
            wyniki = (
                list(self.wyniki)
                if len(self.wyniki) == len(self.oferty)
                else [WynikTworzenia(o.sku, "Nie sprawdzono", "") for o in self.oferty]
            )
            for row, items in zip(rows, matches, strict=True):
                if items:
                    wyniki[row] = WynikTworzenia(
                        self.oferty[row].sku,
                        "Opublikowane"
                        if any(x.status == "ACTIVE" for x in items)
                        else "Już na Allegro",
                        opis_duplikatow(items),
                        items[0].ident,
                    )
                elif wyniki[row].stan == "Już na Allegro":
                    p = self.plany[row] if row < len(self.plany) else None
                    wyniki[row] = WynikTworzenia(
                        self.oferty[row].sku,
                        "Gotowa do utworzenia" if p and not p.bledy else "Nie sprawdzono",
                        "Nie znaleziono dopasowania na koncie.",
                    )
            self.wyniki = tuple(wyniki)
            self._pokaz_wyniki()
            self.info.setText(
                f"Sprawdzono konto: {len(rows)} pozycji. "
                f"Znaleziono istniejące oferty dla {sum(bool(x) for x in matches)} pozycji. "
                "Istniejące oferty można zaktualizować po zatwierdzeniu podglądu."
            )

            QTimer.singleShot(0, lambda: self._zaproponuj_aktualizacje(rows))

        self._zadanie(
            lambda: kontrola.sprawdz(self.sesja, tuple(self.oferty[i] for i in rows)), gotowe
        )

    def _zmien_zapis_lokalny(self) -> None:
        self.info_katalogu.setText(
            "Zapis lokalny: zdjęcie, SKU, EAN i cena."
            if self.zapis_lokalny.isChecked()
            else "Bez zapisu produktów do lokalnej bazy. Istniejące produkty pozostaną."
        )
        self._przyciski()
        self._odswiez_pomoc()
        self.wybor_zmieniony.emit()

    def odswiez_producentow_lokalnych(self) -> None:
        if self.katalog_uzytkownika is None:
            return

        def ok(value: object) -> None:
            if self._lokalny_zamkniety:
                return
            text = self.producent_lokalny.currentText()
            self.producent_lokalny.blockSignals(True)
            self.producent_lokalny.clear()
            self.producent_lokalny.addItems(cast(tuple[str, ...], value))
            self.producent_lokalny.setCurrentIndex(-1)
            self.producent_lokalny.setEditText(text)
            self.producent_lokalny.blockSignals(False)

        self.uruchom(
            self.katalog_uzytkownika.producenci,
            ok,
            lambda _code, text: (
                None if self._lokalny_zamkniety else self.info_katalogu.setText(text)
            ),
        )

    def pokaz_podglad_wysylki(self) -> None:
        if self.trwa or self.nieaktualny:
            return
        rows = podglad_planow(self)
        if not rows:
            self.info.setText("Wybierz kanał docelowy i pozycje paczki do podglądu.")
            self.info.show()
            return
        dialog = PodgladWysylki(self, rows)
        dialog.exec()
        dialog.deleteLater()

    def _allegro_dla_proby(self) -> bool:
        if self.kanaly and (self.kanaly.presta.isChecked() or not self.kanaly.allegro.isChecked()):
            self.info.setText("Mała partia dotyczy Allegro. Wybierz wyłącznie Allegro.")
            return False
        return True

    def _potwierdz_wybrany_zakres(self, rows: tuple[int, ...]) -> bool:
        previous = self.wybrane()
        filtr = self.filtr.currentIndex()
        if not rows or not self._wybierz_dokladny_zakres(rows):
            self._wybierz_dokladny_zakres(previous)
            self.filtr.setCurrentIndex(filtr)
            return False
        self.tworz()
        if not self.trwa:
            self._wybierz_dokladny_zakres(previous)
            self.filtr.setCurrentIndex(filtr)
            return False
        return True

    def wyslij_probe(self) -> None:
        if self.trwa or self.nieaktualny or not self._allegro_dla_proby():
            return
        scope = self.zakres_wysylki()
        ready = tuple(i for i in scope if self._mozna_wyslac(i))
        if not ready:
            self.info.setText("Najpierw sprawdź paczkę. Brak gotowych pozycji do małej partii.")
            return
        plans = self.plany
        chosen = wybierz_probe(self, plans, ready)
        if chosen is None:
            return
        if (
            self.nieaktualny
            or self.trwa
            or self.plany is not plans
            or not self._allegro_dla_proby()
        ):
            return
        if (
            not chosen
            or len(chosen) > 10
            or len(set(chosen)) != len(chosen)
            or any(i not in ready or not self._mozna_wyslac(i) for i in chosen)
        ):
            self.info.setText("Zmienił się zakres małej partii. Sprawdź paczkę ponownie.")
            return
        if self._potwierdz_wybrany_zakres(chosen):
            self._zakres_po_probie = scope
            self._proba_indeksy = chosen

    def wyslij_po_probie(self) -> None:
        if self.trwa or self.nieaktualny or not self._allegro_dla_proby():
            return
        if not self._proba_indeksy:
            self.info.setText("Najpierw wykonaj małą partię szkiców.")
            return
        if any(
            i >= len(self.wyniki)
            or not self.wyniki[i].ident
            or self.wyniki[i].stan not in {"Utworzono szkic", "Szkic kompletny", "Opublikowane"}
            for i in self._proba_indeksy
        ):
            self.info.setText(
                "Najpierw sprawdź wyniki małej partii i popraw błędne pozycje. "
                "Niepewnych żądań nie ponawiaj."
            )
            return
        rows = tuple(i for i in self._zakres_po_probie if self._mozna_wyslac(i))
        if not rows:
            self.info.setText(
                "Brak pozostałych gotowych pozycji w pierwotnym zakresie. "
                "Po zmianie danych sprawdź paczkę ponownie."
            )
            return
        self._potwierdz_wybrany_zakres(rows)

    def tworz(self) -> None:
        if self.kanaly and not (self.kanaly.allegro.isChecked() or self.kanaly.presta.isChecked()):
            self.info.setText("Wybierz kanał docelowy: Allegro lub PrestaShop.")
            return
        if self.kanaly and self.kanaly.presta.isChecked():
            self.kanaly.tworz()
            return
        rows = self.zakres_wysylki()
        gotowe = sum(self._mozna_wyslac(i) for i in rows if i < len(self.plany))
        if not gotowe or self.nieaktualny or self.trwa:
            return
        if (
            self.katalog_uzytkownika is not None
            and self.zapis_lokalny.isChecked()
            and not self.producent_lokalny.currentText().strip()
        ):
            self.info_katalogu.setText("Wybierz lub wpisz producenta lokalnych produktów.")
            self.producent_lokalny.setFocus()
            return
        do_wyslania = tuple(i for i in rows if i < len(self.plany) and self._mozna_wyslac(i))
        nowych = sum(self.plany[i].ustawienia.nowy for i in do_wyslania)
        przeliczniki = sum(self.plany[i].ustawienia.przelicznik is not None for i in do_wyslania)
        katalog = (
            f"\nUWAGA: dla {nowych} pozycji wyślesz definicje NOWYCH PRODUKTÓW "
            "do Katalogu Allegro. "
            "Allegro może utworzyć produkty lub dopasować istniejące. "
            "Potwierdzasz także ten skutek katalogowy.\n"
            if nowych
            else ""
        )
        if (
            potwierdz_szkice(
                self,
                "Utwórz nowe szkice Allegro",
                f"Konto: {self.sesja.konto.login} · {self.sesja.srodowisko.value}\n\n"
                f"Zakres: {len(rows)} pozycji\n"
                f"Do wysłania: {gotowe} nowych szkiców INACTIVE\n"
                f"Pominięte w tym zakresie: {len(rows) - gotowe}\n"
                f"Waluta: {self.waluta.currentData()} · Ilość: według planu\n\n"
                "Zdjęcia zostaną przesłane do Allegro. Oferty nie zostaną opublikowane "
                f"do sprzedaży.{katalog}"
                + (
                    "\nAutomatyczny dobór: przed zapisem możemy połączyć nowy produkt "
                    "z istniejącym po jednoznacznym EAN. Po odrzuceniu HTTP 422 "
                    "możliwa jest jedna próba tej ścieżki. Niejednoznaczne pozycje pominiemy."
                    if any(
                        self.plany[i].ustawienia.nowy and not self.plany[i].ustawienia.pomin_ean
                        for i in do_wyslania
                    )
                    else ""
                )
                + (
                    f"\n\nPrzelicznik cen: wybrany dla {przeliczniki} szkiców. "
                    "Po ich utworzeniu ustawimy "
                    "reguły dla wybranych rynków. To osobny etap, bez ponownego tworzenia ofert."
                    if przeliczniki
                    else ""
                )
                + (
                    "\n\nZapis lokalny: włączony. Producent: "
                    + self.producent_lokalny.currentText().strip()
                    if self.katalog_uzytkownika is not None and self.zapis_lokalny.isChecked()
                    else "\n\nZapis lokalny: wyłączony. Bez zapisywania produktów w lokalnej bazie."
                ),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            == QMessageBox.StandardButton.Yes
        ):
            self.wyslij(False)

    def wyslij(self, sprawdzenie: bool) -> None:
        if self.kanaly and not (self.kanaly.allegro.isChecked() or self.kanaly.presta.isChecked()):
            return
        if self.kanaly and self.kanaly.presta.isChecked():
            self.kanaly.wyslij(sprawdzenie)
            return
        if not self.plany or self.nieaktualny or self.trwa:
            return
        plany = self.plany
        rows = self.zakres_wysylki()
        poprzednie = self.wyniki
        do_utworzenia = frozenset(i for i in rows if self._mozna_wyslac(i))
        lokalny = self.katalog_uzytkownika if self.zapis_lokalny.isChecked() else None
        producent = self.producent_lokalny.currentText().strip()
        zapis = PunktRoboczy.zapamietaj(self, self._krok_wznowienia)

        def praca() -> tuple[WynikTworzenia, ...]:
            if self.wznowienie is not None and not sprawdzenie:
                self.wznowienie.zapisz(self.sesja, self._zrodlo_wznowienia, zapis)
            seria = WyslijSerieSzkicow(self.serwis, lokalny, self.kontrola_duplikatow)
            wynik = seria.wykonaj(
                ZlecenieSeriiSzkicow(
                    self.sesja, plany, rows, poprzednie, do_utworzenia, producent, sprawdzenie
                ),
                ObserwatorSeriiSzkicow(
                    self.stop.is_set,
                    lambda: self.nieaktualny,
                    self.postep.emit,
                    self.lokalny_status.emit,
                    self.katalog_zmieniony.emit,
                    self.postep_etapu.emit,
                    self.plan_zmieniony.emit,
                    self.wynik_pozycji.emit,
                    self.rozpoczeto_pozycje.emit,
                ),
            )
            return wynik + tuple(
                WynikTworzenia(
                    o.sku, "Nie sprawdzono", "Pozycja nie została sprawdzona ani wysłana."
                )
                for o in self.oferty[len(plany) :]
            )

        def gotowe(w: object) -> None:
            self.wyniki = cast(tuple[WynikTworzenia, ...], w)
            if not sprawdzenie:
                QTimer.singleShot(0, lambda: self._zaproponuj_aktualizacje(rows))
            if lokalny is not None:
                self.katalog_zmieniony.emit()
            self._pokaz_wyniki()
            wskazane = tuple(w for i, w in enumerate(self.wyniki) if i in rows)
            self.podsumowanie.setText(
                f"Zakres operacji: {len(rows)} · " + podsumuj_wysylke(wskazane)
            )
            self.podsumowanie.show()
            liczniki = licz_wyniki(wskazane)
            self.info.setText(
                "Sprawdź wyniki wysyłki, aby potwierdzić niepewne wyniki i ustawienia. "
                "Nie wysyłaj tych pozycji ponownie."
                if liczniki.niepewne or liczniki.ustawienia or liczniki.weryfikacja_tresci
                else "Szkice są już w Allegro. Uzupełnij wskazane dane w Allegro; "
                "nie wysyłaj tych szkiców ponownie."
                if liczniki.uzupelnienia
                else "Wybierz pozycję z błędem, popraw dane i przygotuj ją ponownie do wysyłki."
                if liczniki.odrzucone or liczniki.niewyslane
                else "Zakończono. Szkice są w Allegro; publikację do sprzedaży wykonujesz osobno."
            )

        self._zadanie(
            praca, gotowe, "Sprawdzanie wyników" if sprawdzenie else "Wysyłka szkiców Allegro"
        )

    def eksportuj(self) -> None:
        nazwa, _ = QFileDialog.getSaveFileName(
            self, "Zapisz raport", "raport-szkicow-allegro.csv", "CSV (*.csv)"
        )
        if nazwa:
            try:
                zapisz_raport(
                    Path(nazwa), self.wyniki, self.sesja.konto.login, self.sesja.srodowisko.value
                )
            except OSError:
                self.info.setText(
                    "Nie zapisano raportu. Wybierz nową nazwę; istniejące pliki nie są nadpisywane."
                )

    def _zatrzymaj(self) -> None:
        if not self.trwa:
            return
        self.stop.set()
        self.anuluj.setText("Zatrzymywanie…")
        self.anuluj.setEnabled(False)
        self.info.setText("Kończymy bieżące żądanie. Już wysłane szkice pozostają w Allegro.")

    def zapisz_wznowienie(self, krok: int = 0, zamknij: bool = False) -> None:
        if self.trwa or self.nieaktualny or self.wznowienie is None:
            return
        self._krok_wznowienia = krok
        stan = PunktRoboczy.zapamietaj(self, krok)
        service = self.wznowienie

        def done(_: object) -> None:
            self.info.setText(
                "Zapisano konfigurację na dysku. Możesz wznowić po wczytaniu tej paczki."
            )
            if zamknij:
                super(DialogNowychSzkicow, self).reject()

        self._zadanie(
            lambda: service.zapisz(self.sesja, self._zrodlo_wznowienia, stan),
            done,
            "Zapis konfiguracji paczki",
        )

    def wczytaj_wznowienie(self, gotowe: Callable[[int], None]) -> None:
        if self.trwa or self.nieaktualny or self.wznowienie is None:
            return
        service = self.wznowienie

        def done(value: object) -> None:
            if value is None:
                self.info.setText("Brak zapisu roboczego dla tej paczki i konta.")
                return
            stan = cast(StanPrzygotowania, value)
            punkt = PunktRoboczy(**{f.name: getattr(stan, f.name) for f in fields(stan)})
            if not punkt.przywroc(self):
                self.info.setText("Nie przywrócono danych. Najpierw zakończ bieżącą operację.")
                return
            self.wyniki = stan.wyniki
            self._zmienione.clear()
            self._pokaz_wyniki()
            self.info.setText(
                "Wznowiono konfigurację. Sprawdź paczkę i odczytaj wcześniejsze wyniki."
            )
            gotowe(stan.krok)

        self._zadanie(
            lambda: service.odczytaj(self.sesja, self._zrodlo_wznowienia, self.serwis),
            done,
            "Odczyt konfiguracji paczki",
        )

    def reject(self) -> None:
        if self.trwa:
            self.stop.set()
            self.info.setText(
                "Zatrzymywanie serii po bieżącym żądaniu. Zaczekaj na raport przed zamknięciem."
            )
            return
        if self.wznowienie is not None and not self.nieaktualny:
            self.zapisz_wznowienie(self._krok_wznowienia, zamknij=True)
            return
        super().reject()
