"""Skrzynka otwierająca niezależne karty rozmów klientów w pamięci sesji."""

from collections.abc import Callable
from dataclasses import dataclass, field

from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import (
    QTabBar,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.pelna_karta_klienta import UkladPelnejKartyKlienta
from vexlab.gui.podglad_zamowien_skrzynki import PodgladZamowienSkrzynki
from vexlab.gui.prezentacja_wiadomosci import data_wiadomosci
from vexlab.gui.producenci import Uruchom
from vexlab.gui.wiadomosci_allegro import PanelWiadomosci
from vexlab.przypadki_uzycia.allegro import SesjaAllegro
from vexlab.przypadki_uzycia.powiazania_rozmow import (
    DopasowaneZamowienia,
    PowiazanieZamowienia,
    PowiazZamowienieRozmowy,
)
from vexlab.przypadki_uzycia.sprawy_allegro import OdczytajSprawyAllegro
from vexlab.przypadki_uzycia.wiadomosci_allegro import (
    OdczytajWiadomosciAllegro,
    StronaWatkow,
    WatekAllegro,
)


@dataclass
class OtwartaKartaKlienta:
    rozmowa: WatekAllegro
    panel: PanelWiadomosci
    widok: UkladPelnejKartyKlienta
    powiazane: set[str] = field(default_factory=set)
    offset_zamowien: int = 0
    ladowanie_zamowien: bool = False
    ponow_offset: int | None = None
    wybrane: str = ""
    pomin: set[str] = field(default_factory=set)


class CentrumKartKlientow(PanelWiadomosci):
    def __init__(
        self,
        uc: OdczytajWiadomosciAllegro,
        uruchom: Uruchom,
        sesja: Callable[[], SesjaAllegro | None],
        login: str,
        parent: QWidget | None = None,
        *,
        pobierz_od_razu: bool = True,
        sprawy: OdczytajSprawyAllegro | None = None,
        odswiezanie_minuty: int = 10,
        powiazania: PowiazZamowienieRozmowy | None = None,
    ) -> None:
        super().__init__(
            uc,
            uruchom,
            sesja,
            login,
            parent,
            pobierz_od_razu=False,
            sprawy=sprawy,
            odswiezanie_minuty=odswiezanie_minuty,
            powiazania=powiazania,
        )
        self._otwieraj_karty = True
        self.otwarte_karty: dict[str, OtwartaKartaKlienta] = {}
        self.podglad_zamowien = PodgladZamowienSkrzynki(powiazania, uruchom, sesja)
        self.powitanie = self.podglad_zamowien
        self.podglad_zamowien.otwarcie_zadane.connect(self.otworz_karte)
        self.split.insertWidget(1, self.powitanie)
        self.split.setStretchFactor(1, 1)
        self.split.setSizes([260, 850, 0, 0, 270])
        layout = self.layout()
        if layout is None:
            raise TypeError("Skrzynka wymaga układu.")
        self.skrzynka = QWidget()
        self.skrzynka.setLayout(layout)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        self.karty = QTabWidget()
        self.karty.setDocumentMode(True)
        self.karty.setTabsClosable(True)
        self.karty.setAccessibleName("Skrzynka i otwarte karty klientów")
        self.karty.addTab(self.skrzynka, "Skrzynka")
        for side in (QTabBar.ButtonPosition.LeftSide, QTabBar.ButtonPosition.RightSide):
            self.karty.tabBar().setTabButton(0, side, None)
        root.addWidget(self.karty)
        self.karty.tabCloseRequested.connect(self.zamknij_karte)
        self.rozmowa_zadana.connect(self.podglad_zamowien.wybierz)
        self.lista.itemDoubleClicked.connect(lambda _item: self._otworz_wybrana())
        self.odswiezanie_zmienione.connect(self._interwal_kart)
        self.pokaz_konwersacje(False)
        if pobierz_od_razu:
            self.aktywuj()

    def pokaz_konwersacje(self, selected: bool) -> None:
        self._konwersacja = False
        self.lewy.show()
        self.klient_scroll.hide()
        self.konwersacja.hide()
        self.wroc.hide()
        self.klient_button.hide()
        self.ai_scroll.setVisible(self.ai_button.isChecked())
        if hasattr(self, "powitanie"):
            self.powitanie.show()

    def _wyczysc_liste(self) -> None:
        super()._wyczysc_liste()
        if hasattr(self, "podglad_zamowien"):
            self.podglad_zamowien.wyczysc()

    def _otworz_wybrana(self) -> None:
        item = self.lista.currentItem()
        if item is not None:
            self.otworz_karte(
                item.data(Qt.ItemDataRole.UserRole),
                str(self.podglad_zamowien.lista.currentData() or ""),
            )

    def otworz_karte(self, value: object, zamowienie: str = "") -> None:
        if not isinstance(value, WatekAllegro) or not self._aktualne():
            return
        row = value
        if row.id in self.otwarte_karty:
            card = self.otwarte_karty[row.id]
            self.karty.setCurrentWidget(card.panel)
            index = card.panel.klient.powiazane_lista.findData(zamowienie)
            if index >= 0:
                card.panel.klient.powiazane_lista.setCurrentIndex(index)
            return
        child = PanelWiadomosci(
            self.uc,
            self.uruchom,
            self.sesja,
            row.login,
            self.karty,
            pobierz_od_razu=False,
            odswiezanie_minuty=self._minuty,
            powiazania=self.powiazania,
        )
        child.timer.stop()  # Konto nadzoruje skrzynka; odczyty nadal sprawdzają tożsamość sesji.
        view = UkladPelnejKartyKlienta(child, row)
        view.powrot.clicked.connect(lambda: self.karty.setCurrentWidget(self.skrzynka))
        view.dane.refresh.setEnabled(False)
        child.edytor.wyslij.setEnabled(False)
        child._robocze[row.id] = self._robocze.get(row.id, ("", ""))
        self.otwarte_karty[row.id] = OtwartaKartaKlienta(row, child, view, wybrane=zamowienie)
        index = self.karty.addTab(child, row.login or "Klient")
        self.karty.setTabToolTip(index, "Rozmowa: " + row.id)
        child.edytor.zmieniono.connect(lambda ident=row.id: self._zapamietaj(ident))
        child.podglad_zmieniony.connect(self._podglad_karty)
        child.powiazania_wczytane.connect(
            lambda rows, ident=row.id: self._po_powiazaniach(ident, rows)
        )
        child.klient.powiazane_lista.currentIndexChanged.connect(
            lambda _index, ident=row.id: self._uprawnienia_zamowienia(ident)
        )
        view.dane.wiecej.clicked.connect(
            lambda checked=False, ident=row.id: self._zamowienia_klienta(ident, dolacz=True)
        )
        self.karty.setCurrentIndex(index)
        child._wczytane = (row,)
        child._watki = StronaWatkow((row,), 0)
        child._pokaz_watki()
        child.lista.setCurrentRow(0)

    def _po_powiazaniach(self, ident: str, rows: object) -> None:
        card = self.otwarte_karty.get(ident)
        if card is None or not isinstance(rows, tuple):
            return
        powiazane = {p.zamowienie for p in rows if isinstance(p, PowiazanieZamowienia)}
        card.pomin.update(card.powiazane - powiazane)
        card.pomin.difference_update(powiazane)
        card.powiazane = powiazane
        index = card.panel.klient.powiazane_lista.findData(card.wybrane)
        if index >= 0:
            card.panel.klient.powiazane_lista.setCurrentIndex(index)
            card.wybrane = ""
        card.ladowanie_zamowien = False
        card.ponow_offset = None
        self._zamowienia_klienta(ident)

    def _uprawnienia_zamowienia(self, ident: str) -> None:
        card = self.otwarte_karty.get(ident)
        if card is not None:
            chosen = str(card.panel.klient.powiazane_lista.currentData() or "")
            card.panel.klient.odlacz_zamowienie.setEnabled(
                chosen in card.powiazane and not card.ladowanie_zamowien
            )

    def _zamowienia_klienta(self, ident: str, *, dolacz: bool = False) -> None:
        card = self.otwarte_karty.get(ident)
        uc, session = self.powiazania, self._sesja
        if card is None or uc is None or session is None or not self._aktualne():
            return
        if card.ladowanie_zamowien:
            return
        panel = card.panel
        nr = panel._powiazania_nr
        offset = card.offset_zamowien + 20 if dolacz else 0
        if card.ponow_offset is not None:
            offset = card.ponow_offset
        card.ladowanie_zamowien = True
        card.widok.dane.wiecej.setEnabled(False)
        self._uprawnienia_zamowienia(ident)

        def aktualne() -> bool:
            return (
                self._aktualne()
                and self._sesja is session
                and self.otwarte_karty.get(ident) is card
                and panel._powiazania_nr == nr
            )

        def ok(value: object) -> None:
            if not aktualne():
                return
            card.ladowanie_zamowien = False
            if not isinstance(value, DopasowaneZamowienia):
                return
            card.powiazane = {p.zamowienie for p in value.powiazania}
            page = value.strona
            combo = panel.klient.powiazane_lista
            chosen = combo.currentData()
            with QSignalBlocker(combo):
                for order in page.pozycje:
                    index = combo.findData(order.id)
                    title = (
                        data_wiadomosci(order.kupiono or order.kiedy)
                        + " · "
                        + order.kwota
                        + " · …"
                        + order.id[-8:]
                    )
                    if index < 0:
                        combo.addItem(title, order.id)
                        index = combo.count() - 1
                    else:
                        combo.setItemText(index, title)
                    combo.setItemData(index, order.id, Qt.ItemDataRole.ToolTipRole)
                if chosen is not None:
                    index = combo.findData(chosen)
                    if index >= 0:
                        combo.setCurrentIndex(index)
            card.ponow_offset = None
            card.widok.dane.wiecej.setText("Wczytaj więcej zamówień klienta")
            card.offset_zamowien = offset
            more = len(page.pozycje) == 20 and offset + 20 < page.razem and offset < 20000
            card.widok.dane.wiecej.setVisible(more)
            card.widok.dane.wiecej.setEnabled(True)
            panel.klient.zamowienia.setText(
                f"Wczytane zamówienia: {combo.count()} · "
                f"Zapamiętane powiązania: {len(card.powiazane)}"
            )
            self._uprawnienia_zamowienia(ident)
            panel.stan.setText(f"✓ Zapisane powiązania zamówień klienta: {len(card.powiazane)}.")
            if chosen is None and combo.currentData():
                panel._pokaz_powiazane_zamowienie()
            elif not combo.count():
                card.widok.dane.status.setText("Brak zamówień klienta w odczycie Allegro.")

        def error(kod: str, text: str) -> None:
            if not aktualne():
                return
            card.ladowanie_zamowien = False
            card.widok.dane.wiecej.setEnabled(True)
            card.ponow_offset = offset
            card.widok.dane.wiecej.setText("Spróbuj pobrać zamówienia ponownie")
            card.widok.dane.wiecej.show()
            card.widok.dane.status.setText("Nie pobrano listy zamówień: " + text)
            self._uprawnienia_zamowienia(ident)

        self.uruchom(
            lambda: uc.dopasuj_automatycznie(
                session, card.rozmowa, offset, pomin=tuple(card.pomin)
            ),
            ok,
            error,
        )

    def _zapamietaj(self, ident: str) -> None:
        if ident in self.otwarte_karty and self._aktualne():
            self._robocze[ident] = self.otwarte_karty[ident].panel.edytor.dane()

    def _podglad_karty(self, ident: str, temat: str, fragment: str) -> None:
        if ident not in self.otwarte_karty or not self._aktualne():
            return
        self._podglady[ident] = (temat, fragment)
        for i in range(self.lista.count()):
            item = self.lista.item(i)
            row = item.data(Qt.ItemDataRole.UserRole)
            if isinstance(row, WatekAllegro) and row.id == ident:
                item.setData(int(Qt.ItemDataRole.UserRole) + 1, (temat, fragment))
        self.lista.viewport().update()

    def zamknij_karte(self, index: int, *, zachowaj: bool = True) -> None:
        widget = self.karty.widget(index)
        if widget is None or widget is self.skrzynka:
            return
        ident = next((key for key, card in self.otwarte_karty.items() if card.panel is widget), "")
        if not ident:
            return
        if zachowaj:
            self._zapamietaj(ident)
        card = self.otwarte_karty.pop(ident)
        card.widok.rozmowa_dialog.close()
        card.panel._wyczysc()
        self.karty.removeTab(index)
        card.panel.hide()
        card.panel.deleteLater()

    def _wyczysc(self) -> None:
        if hasattr(self, "otwarte_karty"):
            for card in tuple(self.otwarte_karty.values()):
                self.zamknij_karte(self.karty.indexOf(card.panel), zachowaj=False)
        if hasattr(self, "podglad_zamowien"):
            self.podglad_zamowien.wyczysc()
        super()._wyczysc()

    def _interwal_kart(self, minutes: int) -> None:
        for card in self.otwarte_karty.values():
            card.panel.ustaw_odswiezanie(minutes)

    def ustaw_odswiezanie(self, minuty: int) -> None:
        super().ustaw_odswiezanie(minuty)
        if hasattr(self, "otwarte_karty"):
            self._interwal_kart(minuty)
