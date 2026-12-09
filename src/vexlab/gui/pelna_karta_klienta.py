"""Duża karta rozmowy i danych wybranego zamówienia; wyłącznie prezentacja."""

from typing import cast

from PySide6.QtCore import QEvent, Qt, QTimer
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLayout,
    QLayoutItem,
    QMenu,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.dopasowane_podsumowania import KartaDostawy, TekstPodsumowania, pokaz_pelny_tekst
from vexlab.gui.kafelek_kpi import KafelekKPI
from vexlab.gui.loga_operatorow import LogoOperatora, logo_dostawy, logo_platnosci
from vexlab.gui.mini_czat_zamowienia import MiniCzatZamowienia
from vexlab.gui.panele_wiadomosci import napis
from vexlab.gui.prezentacja_wiadomosci import data_wiadomosci
from vexlab.gui.produkty_karty_zamowienia import ProduktyKartyZamowienia, suma_pozycji
from vexlab.gui.statusy_zamowien import (
    PLATNOSC,
    REALIZACJA,
    TYP_PLATNOSCI,
    ZAKUP,
    etykieta,
    kolor,
    stan_platnosci,
)
from vexlab.gui.styl_szczegolow_zamowienia import KafelekZamowienia
from vexlab.gui.uklad_konfiguracji_sprzedazy import ikona_konfiguracji
from vexlab.gui.uklad_przestrzeni_zamowienia import PrzestrzenZamowienia
from vexlab.gui.uklad_wiadomosci import WidokCentrumWiadomosci
from vexlab.przypadki_uzycia.wiadomosci_allegro import WatekAllegro
from vexlab.przypadki_uzycia.zamowienia_allegro import ZamowienieAllegro


def tekst(text: str, title: bool = False) -> QLabel:
    label = napis(text)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setMinimumWidth(0)
    label.setWordWrap(True)
    label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
    label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    label.setObjectName("tytulDanychKlienta" if title else "wartoscDanychKlienta")
    return label


class DaneKartyKlienta(QFrame):
    def __init__(self, panel: WidokCentrumWiadomosci, row: WatekAllegro) -> None:
        super().__init__()
        self.setObjectName("danePelnejKartyKlienta")
        self.setMinimumWidth(0)
        self._styl = False
        self._pola: dict[str, QLabel] = {}
        self._opcjonalne: dict[str, QWidget] = {}
        box = QVBoxLayout(self)
        box.setContentsMargins(10, 6, 10, 6)
        box.setSpacing(6)
        header = QHBoxLayout()
        self.naglowek = TekstPodsumowania("Zamówienie klienta")
        self.naglowek.setFixedHeight(30)
        self.naglowek.setObjectName("naglowekPelnegoZamowienia")
        header.addWidget(self.naglowek, 1)
        allegro = tekst("Allegro")
        allegro.setObjectName("kanalPelnegoZamowienia")
        allegro.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        header.addWidget(allegro)
        self.kopiuj = QPushButton("Kopiuj ID")
        self.kopiuj.setEnabled(False)
        self.kopiuj.clicked.connect(self._kopiuj)
        self.kopiuj.setIcon(ikona_konfiguracji("file-text"))
        header.addWidget(self.kopiuj)
        self.wiecej_akcji = QToolButton()
        self.wiecej_akcji.setText("Więcej akcji")
        self.wiecej_akcji.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu = QMenu(self.wiecej_akcji)
        self._akcje = []
        for original in (
            panel.klient.karta_zamowienia.odswiez,
            panel.klient.podglad_zamowienia,
            panel.klient.odlacz_zamowienie,
        ):
            action = menu.addAction(original.text())
            action.triggered.connect(original.click)
            self._akcje.append((action, original))
        menu.aboutToShow.connect(self._stan_menu)
        self.wiecej_akcji.setMenu(menu)
        self.drukuj = QPushButton("Drukuj")
        self.drukuj.setEnabled(False)
        self.drukuj.setToolTip("Drukowanie nie jest jeszcze dostępne w tym widoku.")
        header.addWidget(self.drukuj)
        header.addWidget(self.wiecej_akcji)
        self.poprzednie = QPushButton("←")
        self.nastepne = QPushButton("→")
        self.poprzednie.setAccessibleName("Poprzednie zamówienie klienta")
        self.nastepne.setAccessibleName("Następne zamówienie klienta")
        orders = panel.klient.powiazane_lista
        self.poprzednie.clicked.connect(lambda: orders.setCurrentIndex(orders.currentIndex() - 1))
        self.nastepne.clicked.connect(lambda: orders.setCurrentIndex(orders.currentIndex() + 1))
        self._lista_zamowien = orders
        orders.currentIndexChanged.connect(self._nawigacja)
        orders.model().rowsInserted.connect(self._nawigacja)
        orders.model().rowsRemoved.connect(self._nawigacja)
        self._nawigacja()
        header.addWidget(self.poprzednie)
        header.addWidget(self.nastepne)
        box.addLayout(header)
        self.metadata = TekstPodsumowania("Login kupującego: " + row.login)
        self.metadata.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        box.addWidget(self.metadata)
        kpis = QHBoxLayout()
        kpis.setSpacing(6)
        self.kpi: dict[str, KafelekKPI] = {}
        for key, title, symbol, color, icon in (
            ("platnosc", "Płatność", "Zamówienia", "#22C55E", "circle-check"),
            ("realizacja", "Realizacja", "Nowe oferty", "#3B82F6", "truck"),
            ("produkty", "Produkty", "Produkty", "#8B5CF6", "package"),
            ("kwota", "Wartość zamówienia", "Cenniki", "#F59E0B", "layers"),
        ):
            tile = KafelekZamowienia(title, symbol, color, icon)
            for label in (tile.liczba, tile.tytul, tile.podpis):
                label.setTextFormat(Qt.TextFormat.PlainText)
            self.kpi[key] = tile
            kpis.addWidget(tile, 1)
        box.addLayout(kpis)
        selector = QHBoxLayout()
        selector.addWidget(panel.klient.powiazane_lista, 1)
        self.wiecej = QPushButton("Więcej zamówień")
        self.wiecej.hide()
        selector.addWidget(self.wiecej)
        selector.addWidget(panel.klient.powiaz_przycisk)
        box.addLayout(selector)
        panel.klient.zamowienia.hide()
        self.workspace = QSplitter()
        self.workspace.setChildrenCollapsible(False)
        left_scroll, left = self._stala_kolumna()
        self.obszar = left_scroll
        self._sekcja(
            "Kupujący",
            left,
            (
                ("klient", "Imię i nazwisko"),
                ("login", "Login Allegro"),
                ("email", "E-mail"),
                ("telefon", "Telefon"),
                ("kraj", "Kraj"),
                ("adres", "Adres klienta"),
            ),
        )
        self._sekcja(
            "Dostawa",
            left,
            (
                ("dostawa", "Sposób dostawy"),
                ("punkt", "Punkt odbioru"),
                ("adres_dostawy", "Adres dostawy"),
            ),
        )
        self._sekcja(
            "Płatność",
            left,
            (
                ("platnosc", "Status płatności"),
                ("metoda", "Metoda"),
                ("operator", "Operator"),
                ("wplacono", "Wpłacono"),
            ),
        )
        left.addStretch(1)
        self.workspace.addWidget(left_scroll)
        middle = QWidget()
        middle.setMinimumWidth(0)
        middle.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.body = QVBoxLayout(middle)
        self.body.setContentsMargins(0, 0, 4, 0)
        self.body.setSpacing(8)
        self.body.setAlignment(Qt.AlignmentFlag.AlignTop)
        products, pb = self._karta("Produkty zamówienia")
        self.karta_produktow = products
        self.tytul_produktow = products.findChild(TekstPodsumowania, "tytulDanychKlienta")
        products.setMinimumHeight(140)
        pb.setContentsMargins(12, 10, 12, 10)
        pb.setSpacing(3)
        products.setObjectName("glownaKartaProduktow")
        self.liczba = tekst("Brak wczytanego zamówienia")
        self.liczba.setParent(products)
        self.liczba.hide()  # Liczniki są już w KPI; pełny tekst pozostaje opisem dostępności.
        self.produkty = ProduktyKartyZamowienia(dopasowane=True)
        self.produkty.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.produkty.setAccessibleName("Wszystkie produkty wybranego zamówienia")
        self.produkty.setWordWrap(True)
        self.produkty.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.produkty.setMinimumWidth(0)
        self.produkty.setMinimumHeight(108)
        self.produkty.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)
        pb.addWidget(self.produkty, 1)
        self.body.addWidget(products, 1)
        self.produkty.wysokosc_tresci.connect(
            lambda height: products.setMaximumHeight(max(140, height))
        )
        history_scroll, history_box = self._stala_kolumna()
        history, hb = self._karta("Historia i status zamówienia")
        self.os_czasu = QVBoxLayout()
        self.os_czasu.setSpacing(0)
        hb.addLayout(self.os_czasu)
        history_box.addWidget(history)
        self.pelne_dane = QToolButton()
        self.pelne_dane.setText("Pełne dane zamówienia ▾")
        self.pelne_dane.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
        hb.addWidget(self.pelne_dane)
        self.szczegoly_dialog = QDialog(self)
        self.szczegoly_dialog.setWindowTitle("Pełne dane zamówienia")
        self.szczegoly_dialog.resize(720, 420)
        full_box = QVBoxLayout(self.szczegoly_dialog)
        self.pelne_dane.clicked.connect(self.szczegoly_dialog.show)
        self._sekcja(
            "Szczegóły zamówienia",
            full_box,
            (
                ("numer", "Numer zamówienia"),
                ("data", "Złożono"),
                ("kwota", "Wartość"),
                ("realizacja", "Bieżąca realizacja"),
                ("zakup", "Status zakupu"),
            ),
        )
        history_box.setSpacing(0)
        history_scroll.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        history_scroll.setFixedHeight(96)
        self.body.addWidget(history_scroll)
        self.workspace.addWidget(middle)
        right, right_box = self._stala_kolumna()
        ai, ab = self._karta("VexAI · BETA")
        status_ai = TekstPodsumowania("Brak analizy")
        status_ai.setToolTip("Sentyment, ryzyko problemów i sugestia działania nie są dostępne.")
        ab.addWidget(status_ai)
        analyze = QPushButton("Nowa analiza")
        analyze.setEnabled(False)
        analyze.setToolTip("Analiza VexAI nie jest jeszcze połączona.")
        ai_header = ab.itemAt(0)
        ai_layout = ai_header.layout() if ai_header is not None else None
        if isinstance(ai_layout, QHBoxLayout):
            ai_layout.addWidget(analyze)
        right_box.addWidget(ai)
        convo, cb = self._karta("Wiadomości z klientem")
        self.czat = QPushButton("Otwórz czat")
        chat_header = cb.itemAt(0)
        chat_layout = chat_header.layout() if chat_header is not None else None
        if isinstance(chat_layout, QHBoxLayout):
            chat_layout.addWidget(self.czat)
        self.podglad_rozmowy = MiniCzatZamowienia()
        self.podglad_rozmowy.setPlaceholderText("Brak wczytanych wiadomości.")
        self.podglad_rozmowy.setMinimumWidth(0)
        self.podglad_rozmowy.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)
        self.karta_rozmowy = convo
        self.podglad_rozmowy.wysokosc_tresci.connect(self._wysokosc_rozmowy)
        cb.addWidget(self.podglad_rozmowy, 1)
        right_box.addWidget(convo, 1)
        documents, db = self._karta("Dokumenty")
        db.addWidget(TekstPodsumowania("Brak wczytanych dokumentów."))
        add_document = QPushButton("Dodaj dokument")
        add_document.setEnabled(False)
        add_document.setToolTip("Obsługa dokumentów zamówienia nie jest jeszcze połączona.")
        documents_header = db.itemAt(0)
        documents_layout = documents_header.layout() if documents_header is not None else None
        if isinstance(documents_layout, QHBoxLayout):
            documents_layout.addWidget(add_document)
        right_box.addWidget(documents)
        right_box.addStretch(1)
        self.workspace.addWidget(right)
        for i, size in enumerate((4, 11, 5)):
            self.workspace.setStretchFactor(i, size)
        self.workspace.setSizes([280, 620, 340])
        self.przestrzen = PrzestrzenZamowienia(self.workspace, self.body, right_box, convo, right)
        box.addWidget(self.workspace, 1)
        self.status = TekstPodsumowania("")
        self.status.setAccessibleName("Komunikat zamówienia")
        footer = QFrame()
        footer.setObjectName("stopkaZamowienia")
        actions = QHBoxLayout(footer)
        actions.setContentsMargins(6, 3, 6, 3)
        actions.setSpacing(5)
        for button in (
            panel.klient.karta_zamowienia.odswiez,
            panel.klient.podglad_zamowienia,
            panel.klient.odlacz_zamowienie,
        ):
            button.hide()  # Te same operacje pozostają w menu Więcej akcji.
        for name in ("Zwrot", "Reklamacja"):
            actions.addWidget(self._niedostepny_przycisk(name))
        self.wiadomosc = QPushButton("Wiadomość i szkic")
        self.wiadomosc.setObjectName("primaryZamowienia")
        self.wiadomosc.setIcon(ikona_konfiguracji("file-text"))
        self.wiadomosc.clicked.connect(self.czat.click)
        actions.addWidget(self.wiadomosc)
        for name in ("Faktura", "Etykieta", "Edytuj"):
            actions.addWidget(self._niedostepny_przycisk(name))
        actions.addWidget(self.status, 1)
        cancel = self._niedostepny_przycisk("Anuluj zamówienie")
        cancel.setObjectName("dangerZamowienia")
        actions.addWidget(cancel)
        box.addWidget(footer)
        self.refresh = panel.klient.karta_zamowienia.odswiez
        self._login = row.login
        self._ident = ""
        self.ustaw(None)
        self._motyw()

    def _wysokosc_rozmowy(self, needed: int) -> None:
        frame = self.karta_rozmowy
        host = frame.parentWidget()
        available = self.workspace.height() - self.karta_produktow.height() - 112
        if host is not None and isinstance(layout := host.layout(), QVBoxLayout):
            available = host.height() - layout.spacing() * max(0, layout.count() - 2)
            for i in range(layout.count()):
                item = layout.itemAt(i)
                other = item.widget() if item is not None else None
                if other is not None and other is not frame and not other.isHidden():
                    available -= other.height()
        frame.setFixedHeight(max(70, min(needed, available)))

    @staticmethod
    def _stala_kolumna() -> tuple[QWidget, QVBoxLayout]:
        host = QWidget()
        host.setMinimumSize(0, 0)
        host.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        layout = QVBoxLayout(host)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        return host, layout

    @staticmethod
    def _niedostepny_przycisk(name: str) -> QPushButton:
        button = QPushButton(name)
        button.setEnabled(False)
        button.setToolTip("Ta operacja nie jest jeszcze dostępna w tym widoku zamówienia.")
        return button

    def _nawigacja(self) -> None:
        index, count = self._lista_zamowien.currentIndex(), self._lista_zamowien.count()
        self.poprzednie.setEnabled(index > 0)
        self.nastepne.setEnabled(0 <= index < count - 1)

    def _stan_menu(self) -> None:
        for action, button in self._akcje:
            action.setEnabled(button.isEnabled())

    def _kopiuj(self) -> None:
        if self._ident:
            QApplication.clipboard().setText(self._ident)
            self.status.setText("✓ Skopiowano identyfikator zamówienia.")

    @staticmethod
    def _karta(title: str) -> tuple[QFrame, QVBoxLayout]:
        frame = KartaDostawy() if title == "Dostawa" else QFrame()
        frame.setObjectName("sekcjaDanychKlienta")
        frame.setMinimumWidth(0)
        box = QVBoxLayout(frame)
        if isinstance(frame, KartaDostawy):
            box.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
        box.setContentsMargins(10, 7, 10, 7)
        box.setSpacing(4)
        header = QHBoxLayout()
        icon = QLabel()
        icon.setFixedSize(18, 18)
        name = {
            "Kupujący": "user-round",
            "Dostawa": "truck",
            "Płatność": "layers",
            "Produkty zamówienia": "package",
            "Szczegóły zamówienia": "file-text",
            "Wiadomości z klientem": "file-text",
        }.get(title, "info")
        icon.setPixmap(ikona_konfiguracji(name, "#38BDF8").pixmap(16, 16))
        header.addWidget(icon)
        short = {
            "Produkty zamówienia": "Produkty",
            "Historia i status zamówienia": "Historia i status",
            "Wiadomości z klientem": "Wiadomości",
        }.get(title, title)
        label = TekstPodsumowania(short)
        label.setObjectName("tytulDanychKlienta")
        label.setAccessibleName(title)
        label.setToolTip(title)
        header.addWidget(label, 1)
        box.addLayout(header)
        return frame, box

    def _sekcja(self, title: str, target: QVBoxLayout, fields: tuple[tuple[str, str], ...]) -> None:
        frame, box = self._karta(title)
        if title in {"Kupujący", "Dostawa", "Płatność"}:
            self._podsumowanie(title, box, fields)
            if title in {"Dostawa", "Płatność"}:
                badge = LogoOperatora()
                header_item = box.itemAt(0)
                if header_item is None:
                    raise TypeError("Brak nagłówka sekcji zamówienia.")
                header = header_item.layout()
                if not isinstance(header, QHBoxLayout):
                    raise TypeError("Nagłówek wymaga układu poziomego.")
                header.addWidget(badge)
                if title == "Dostawa":
                    self.logo_kuriera = badge
                else:
                    self.logo_platnosci = badge
            if isinstance(frame, KartaDostawy):
                self.karta_dostawy = frame
                frame.ustaw_pola(
                    tuple(
                        label
                        for key, _ in fields
                        if isinstance(label := self._pola[key], TekstPodsumowania)
                    )
                )
                target.addWidget(frame)
            else:
                if title == "Kupujący":
                    self.karta_kupujacego = frame
                    box.setContentsMargins(10, 7, 10, 7)
                    box.setSpacing(3)
                frame.setMaximumHeight(frame.sizeHint().height() + 8)
                target.addWidget(frame)
            return
        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(12)
        for i, (key, name) in enumerate(fields):
            label = tekst(name)
            label.setObjectName("etykietaDanychKlienta")
            value = tekst("—")
            value.setAccessibleName(name)
            self._pola[key] = value
            grid.addWidget(label, i, 0)
            grid.addWidget(value, i, 1)
        grid.setColumnStretch(0, 2)
        grid.setColumnStretch(1, 3)
        box.addLayout(grid)
        target.addWidget(frame)

    def _podsumowanie(
        self, title: str, box: QVBoxLayout, fields: tuple[tuple[str, str], ...]
    ) -> None:
        symbols = {
            "klient": "user-round",
            "login": "user-round",
            "email": "file-text",
            "telefon": "info",
            "kraj": "info",
            "dostawa": "truck",
            "punkt": "package",
            "adres_dostawy": "info",
            "platnosc": "circle-check",
            "metoda": "layers",
            "operator": "layers",
            "wplacono": "layers",
        }
        for key, name in fields:
            value = TekstPodsumowania("—", linie=2 if key == "adres_dostawy" else 1)
            value.setAccessibleName(name)
            value.setToolTip(name)
            value.setObjectName("profilKupujacego" if key == "klient" else "wartoscPodsumowania")
            self._pola[key] = value
            if key == "adres":
                expander = QToolButton()
                expander.setText("Dane adresowe ▾")
                expander.clicked.connect(
                    lambda checked=False, field=value: pokaz_pelny_tekst(
                        self, "Dane adresowe klienta", field.text()
                    )
                )
                box.addWidget(expander)
                value.setParent(self)
                value.hide()
                continue
            host = QWidget()
            host.setMinimumWidth(0)
            line = QHBoxLayout(host)
            line.setContentsMargins(0, 0, 0, 0)
            line.setSpacing(4)
            icon = QLabel()
            icon.setFixedSize(16, 16)
            icon.setAlignment(Qt.AlignmentFlag.AlignTop)
            icon.setPixmap(ikona_konfiguracji(symbols.get(key, "info")).pixmap(16, 16))
            line.addWidget(icon, 0, Qt.AlignmentFlag.AlignTop)
            line.addWidget(value, 1)
            if title == "Płatność":
                index = [k for k, _ in fields].index(key)
                if index % 2 == 0:
                    pair = QHBoxLayout()
                    pair.setSpacing(4)
                    box.addLayout(pair)
                pair.addWidget(host, 1)
            elif title == "Kupujący" and key in {"telefon", "kraj"}:
                if key == "telefon":
                    contact = QHBoxLayout()
                    contact.setSpacing(4)
                    box.addLayout(contact)
                contact.addWidget(host, 1)
            else:
                box.addWidget(host)
            if key in {"operator", "wplacono", "punkt", "adres_dostawy"}:
                self._opcjonalne[key] = host
        box.setSpacing(2)

    def _historia(self, row: ZamowienieAllegro | None) -> None:
        while self.os_czasu.count():
            item = self.os_czasu.takeAt(0)
            widget = item.widget() if item is not None else None
            if widget is not None:
                widget.hide()
                widget.deleteLater()
        if row is None:
            self.os_czasu.addWidget(tekst("Brak wczytanego zamówienia"))
            return
        events = (
            (
                "Zamówienie utworzone" if row.kupiono else "Aktualizacja danych zamówienia",
                data_wiadomosci(row.kupiono or row.kiedy),
                "circle-check",
            ),
            (etykieta(stan_platnosci(row), PLATNOSC), "Bieżący stan płatności", "layers"),
            (etykieta(row.realizacja, REALIZACJA), "Bieżący stan realizacji", "truck"),
        )
        strip = QHBoxLayout()
        strip.setSpacing(8)
        host = QWidget()
        strip.setContentsMargins(0, 0, 0, 0)
        host.setLayout(strip)
        for title, caption, _symbol in events:
            labels = QVBoxLayout()
            labels.setSpacing(2)
            heading = TekstPodsumowania(title)
            heading.setAccessibleName("Etap lub bieżący stan zamówienia")
            helper = TekstPodsumowania(caption)
            helper.setObjectName("etykietaDanychKlienta")
            labels.addWidget(heading)
            labels.addWidget(helper)
            strip.addLayout(labels, 1)
        self.os_czasu.addWidget(host)

    def ustaw(self, value: object) -> None:
        self.logo_kuriera.ustaw("")
        self.logo_platnosci.ustaw("")
        for label in self._pola.values():
            label.setText("—")
            label.setToolTip(label.accessibleName())
        self._pola["login"].setText(self._login or "—")
        self.produkty.clear()
        if self.tytul_produktow is not None:
            self.tytul_produktow.setText("Produkty (0)")
        self.fotografie: dict[str, list[QLabel]] = {}
        self._historia(value if isinstance(value, ZamowienieAllegro) else None)
        self._ident = ""
        self.kopiuj.setEnabled(False)
        self.naglowek.setText("Zamówienie klienta")
        self.naglowek.setToolTip("")
        self.metadata.setText("Login kupującego: " + self._login)
        for tile in self.kpi.values():
            tile.liczba.setText("—")
            tile.podpis.setText("")
        self.liczba.setText("Brak wczytanego zamówienia")
        if not isinstance(value, ZamowienieAllegro):
            self.refresh.setEnabled(False)
            self.status.setText("Wybierz lub powiąż zamówienie, aby wczytać pełne dane.")
            return
        row = value
        self.logo_kuriera.ustaw(logo_dostawy(row.dostawa, row.punkt_odbioru))
        self.logo_platnosci.ustaw(logo_platnosci(row.operator_platnosci))
        self._ident = row.id
        self.kopiuj.setEnabled(True)
        self.naglowek.setText("Zamówienie #…" + row.id[-12:])
        self.naglowek.setToolTip(row.id)
        self.metadata.setText(
            "Złożono: "
            + data_wiadomosci(row.kupiono or row.kiedy)
            + " · Kanał sprzedaży: Allegro · Kupujący: "
            + row.kupujacy
        )
        for key, text, caption in (
            (
                "platnosc",
                etykieta(stan_platnosci(row), PLATNOSC),
                "Wpłacono: " + (row.zaplacono or "Brak danych"),
            ),
            ("realizacja", etykieta(row.realizacja, REALIZACJA), "Bieżący status Allegro"),
            (
                "produkty",
                str(len(row.pozycje)),
                "Łącznie: " + str(sum(p.ilosc for p in row.pozycje)) + " szt.",
            ),
            ("kwota", row.kwota or "—", "Wartość całego zamówienia"),
        ):
            self.kpi[key].liczba.setText(text)
            self.kpi[key].liczba.setToolTip(text)
            self.kpi[key].podpis.setText(caption)
        self._nawigacja()
        self.kpi["platnosc"].akcent = kolor(stan_platnosci(row)).name()
        self.kpi["platnosc"].update()
        fields = {
            "klient": row.klient,
            "login": row.kupujacy,
            "email": row.email,
            "telefon": row.telefon,
            "kraj": row.kraj,
            "adres": row.adres,
            "numer": row.id,
            "data": data_wiadomosci(row.kupiono or row.kiedy),
            "kwota": row.kwota,
            "platnosc": etykieta(stan_platnosci(row), PLATNOSC),
            "wplacono": row.zaplacono,
            "metoda": etykieta(row.platnosc, TYP_PLATNOSCI),
            "operator": row.operator_platnosci,
            "realizacja": etykieta(row.realizacja, REALIZACJA),
            "zakup": etykieta(row.status, ZAKUP),
            "dostawa": row.dostawa,
            "adres_dostawy": row.adres_dostawy,
            "punkt": row.punkt_odbioru,
        }
        for key, text in fields.items():
            self._pola[key].setText(text or "—")
            self._pola[key].setToolTip(text or self._pola[key].accessibleName())
            if key in self._opcjonalne:
                self._opcjonalne[key].setVisible(bool(text))
        self.karta_dostawy.dopasuj_linie()
        self._pola["klient"].setText(row.klient or row.kupujacy or "Klient")
        self.liczba.setText(
            f"Pozycje: {len(row.pozycje)} · Sztuki: {sum(p.ilosc for p in row.pozycje)}"
        )
        if self.tytul_produktow is not None:
            self.tytul_produktow.setText(f"Produkty ({len(row.pozycje)})")
        for product in row.pozycje:
            description = f"{product.nazwa}\n{product.ilosc} szt. × {product.cena}" + (
                f"\nSKU: {product.sku}" if product.sku else ""
            )
            widget = QWidget()
            layout = QHBoxLayout(widget)
            layout.setContentsMargins(4, 4, 4, 4)
            layout.setSpacing(8)
            icon = QLabel()
            icon.setFixedSize(80, 80)
            icon.setObjectName("miniaturaPozycjiZamowienia")
            icon.setPixmap(ikona_konfiguracji("package").pixmap(28, 28))
            icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
            icon.setAccessibleName("Produkt — miniatura niedostępna w odczycie")
            self.fotografie.setdefault(product.oferta_id, []).append(icon)
            layout.addWidget(icon)
            details = QVBoxLayout()
            details.setSpacing(2)
            name = TekstPodsumowania(product.nazwa)
            name.setObjectName("nazwaPozycjiZamowienia")
            details.addWidget(name)
            sku = TekstPodsumowania("SKU: " + (product.sku or "—"))
            sku.setObjectName("etykietaDanychKlienta")
            details.addWidget(sku)
            prices = QGridLayout()
            prices.setContentsMargins(0, 3, 0, 0)
            prices.setHorizontalSpacing(12)
            prices.setVerticalSpacing(2)
            for column, (caption, value) in enumerate(
                (
                    ("Cena jednostkowa", product.cena),
                    ("Ilość", f"{product.ilosc} szt."),
                    ("Wartość", suma_pozycji(product.cena, product.ilosc)),
                )
            ):
                heading = TekstPodsumowania(caption)
                heading.setObjectName("etykietaDanychKlienta")
                amount = TekstPodsumowania(value)
                amount.setAccessibleName(caption + ": " + value)
                amount.setObjectName("sumaPozycjiZamowienia")
                prices.addWidget(heading, 0, column)
                prices.addWidget(amount, 1, column)
                prices.setColumnStretch(column, 1)
            details.addLayout(prices)
            layout.addLayout(details, 1)
            self.produkty.dodaj(widget, description)

    def _motyw(self) -> None:
        if self._styl:
            return
        self._styl = True
        try:
            dark = QApplication.palette().color(QPalette.ColorRole.Text).lightness() > 128
            bg, panel, card, border, fg, muted, hover = (
                ("#07111F", "#101B2E", "#16253D", "#233247", "#F8FAFC", "#94A3B8", "#385779")
                if dark
                else ("#F5F8FC", "#FFFFFF", "#EFF4FB", "#D6E0ED", "#172235", "#526580", "#91B5E5")
            )
            style = f"""
QFrame#danePelnejKartyKlienta {{background:{bg};border:0;}}
QFrame#danePelnejKartyKlienta QLabel {{font-family:'Inter Variable','Inter';
color:{fg};font-size:12px;border:0;background:transparent;}}
QFrame#danePelnejKartyKlienta QLabel#tytulDanychKlienta {{font-size:14px;font-weight:600;}}
QFrame#danePelnejKartyKlienta QLabel#naglowekPelnegoZamowienia {{font-size:24px;font-weight:600;}}
QFrame#danePelnejKartyKlienta QLabel#kanalPelnegoZamowienia {{color:#FF7A18;font-weight:600;}}
QFrame#danePelnejKartyKlienta QLabel#etykietaDanychKlienta {{color:{muted};font-size:11px;}}
QFrame#danePelnejKartyKlienta QLabel#podpisDashboardu {{color:{muted};font-size:12px;}}
QFrame#danePelnejKartyKlienta QLabel#nazwaPozycjiZamowienia {{font-size:14px;font-weight:600;}}
QFrame#danePelnejKartyKlienta QLabel#miniaturaPozycjiZamowienia {{background:#FFFFFF;
border-radius:10px;}}
QFrame#danePelnejKartyKlienta QLabel#profilKupujacego {{font-size:14px;font-weight:600;}}
QFrame#danePelnejKartyKlienta QLabel#wartoscPodsumowania {{font-size:11px;}}
QFrame#danePelnejKartyKlienta QLabel#sumaPozycjiZamowienia {{font-size:13px;font-weight:600;}}
QFrame#danePelnejKartyKlienta QFrame#liniaHistoriiZamowienia {{background:#3B82F6;border:0;}}
QFrame#danePelnejKartyKlienta QLabel#wezelHistoriiZamowienia {{background:{card};
border:2px solid #3B82F6;border-radius:16px;}}
QFrame#danePelnejKartyKlienta QFrame#glownaKartaProduktow {{background:{panel};
border:1px solid {hover};border-radius:14px;}}
QFrame#danePelnejKartyKlienta QFrame#sekcjaDanychKlienta {{background:{panel};
border:1px solid {border};border-radius:14px;}}
QFrame#danePelnejKartyKlienta QFrame#sekcjaDanychKlienta:hover {{border-color:{hover};}}
QFrame#danePelnejKartyKlienta QFrame#stopkaZamowienia {{background:{panel};
border:1px solid {border};border-radius:12px;}}
QFrame#danePelnejKartyKlienta QFrame#dymekKlienta {{background:{card};border-radius:5px;}}
QFrame#danePelnejKartyKlienta QFrame#dymekSklepu {{background:{bg};border-radius:5px;}}
QFrame#danePelnejKartyKlienta QLabel#autorMiniCzatu {{color:{muted};font-size:10px;}}
QFrame#danePelnejKartyKlienta QScrollArea {{border:0;background:transparent;}}
QFrame#danePelnejKartyKlienta QScrollArea > QWidget > QWidget {{background:transparent;}}
QFrame#danePelnejKartyKlienta QListWidget {{background:transparent;color:{fg};border:0;}}
QFrame#danePelnejKartyKlienta QListWidget::item {{border-bottom:1px solid {border};}}
QFrame#danePelnejKartyKlienta QListWidget::item:hover {{background:{card};}}
QFrame#danePelnejKartyKlienta QPushButton,
QFrame#danePelnejKartyKlienta QToolButton {{font-family:'Inter Variable','Inter';
font-size:12px;color:{fg};background:{panel};border:1px solid {border};
border-radius:6px;padding:2px 6px;min-height:14px;}}
QFrame#danePelnejKartyKlienta QPushButton:hover,
QFrame#danePelnejKartyKlienta QToolButton:hover {{border-color:#3B82F6;background:{card};}}
QFrame#danePelnejKartyKlienta QPushButton:focus,
QFrame#danePelnejKartyKlienta QToolButton:focus {{border:2px solid #3B82F6;padding:1px 5px;}}
QFrame#danePelnejKartyKlienta QPushButton:disabled,
QFrame#danePelnejKartyKlienta QToolButton:disabled {{color:{muted};border-color:{border};}}
QFrame#danePelnejKartyKlienta QPushButton#primaryZamowienia {{background:#2563EB;
border-color:#3B82F6;color:#FFFFFF;font-weight:600;}}
QFrame#danePelnejKartyKlienta QPushButton#primaryZamowienia:hover {{background:#3B82F6;}}
QFrame#danePelnejKartyKlienta QPushButton#dangerZamowienia {{color:#EF4444;
border-color:#603041;background:transparent;}}
QFrame#danePelnejKartyKlienta QComboBox {{background:{panel};color:{fg};border:1px solid {border};
border-radius:8px;padding:4px 8px;font-family:'Inter Variable','Inter';font-size:11px;}}
QFrame#danePelnejKartyKlienta QComboBox:focus {{border-color:#3B82F6;}}
"""
            if self.styleSheet() != style:
                self.setStyleSheet(style)
        finally:
            self._styl = False

    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange and hasattr(self, "_pola"):
            QTimer.singleShot(0, self, self._motyw)


class UkladPelnejKartyKlienta:
    def __init__(self, panel: WidokCentrumWiadomosci, row: WatekAllegro) -> None:
        root = panel.layout()
        if not isinstance(root, QVBoxLayout):
            raise TypeError("Karta klienta wymaga układu pionowego.")
        self.ukryte: list[QLayoutItem] = []
        while root.count():
            item = root.takeAt(0)
            if item is not None:
                self._ukryj(item)
                self.ukryte.append(item)
        panel._pelna_karta_klienta = True
        root.setContentsMargins(6, 5, 6, 5)
        root.setSpacing(4)
        header = QHBoxLayout()
        self.powrot = QPushButton("← Wróć do listy")
        self.powrot.setFixedHeight(24)
        header.addWidget(self.powrot)
        title = TekstPodsumowania(
            "Zamówienia  ›  Szczegóły zamówienia · " + (row.login or "Rozmówca niedostępny")
        )
        title.setStyleSheet("font-size:12px;color:#94A3B8;")
        header.addWidget(title, 1)
        root.addLayout(header)
        self.zaplecze = QWidget(panel)
        self.zaplecze.hide()
        convo_layout = panel.konwersacja.layout()
        if convo_layout is not None:
            convo_layout.removeWidget(panel.klient.karta_zamowienia)
        panel.klient.karta_zamowienia.setParent(self.zaplecze)
        for button in panel.konwersacja.findChildren(QPushButton):
            if button.text() in {"Oznacz jako rozwiązane", "Dodaj tag", "Powiąż zamówienie"}:
                button.hide()
        panel.wroc.hide()
        panel.edytor_button.hide()
        panel.edytor.setMinimumHeight(200)
        panel.edytor.setMaximumHeight(300)
        panel.edytor.show()
        panel.tresc.setMinimumHeight(180)
        self.dane = DaneKartyKlienta(panel, row)
        self.split = self.dane.workspace
        self.rozmowa_dialog = QDialog(panel)
        self.rozmowa_dialog.setWindowTitle("Rozmowa i szkic · " + row.login)
        self.rozmowa_dialog.resize(980, 740)
        self.rozmowa_dialog.setMinimumSize(640, 560)
        chat_box = QVBoxLayout(self.rozmowa_dialog)
        chat_box.addWidget(panel.konwersacja, 1)
        self.dane.czat.clicked.connect(self.rozmowa_dialog.show)
        self.dane.czat.clicked.connect(self.rozmowa_dialog.raise_)

        def podglad_czatu() -> None:
            if panel.tresc.pozycje:
                self.dane.podglad_rozmowy.ustaw(panel.tresc.pozycje[:3])
            else:
                self.dane.podglad_rozmowy.clear()
                self.dane.podglad_rozmowy.setPlainText(panel.tresc.toPlainText())

        panel.tresc.textChanged.connect(podglad_czatu)
        root.addWidget(self.dane, 1)
        old_status = panel.stan
        panel.stan = TekstPodsumowania(old_status.text())
        panel.stan.setAccessibleName("Stan rozmowy i powiązań")
        old_status.hide()
        root.addWidget(panel.stan)
        panel.stan.setFixedHeight(14)
        panel.stan.show()
        card = panel.klient.karta_zamowienia
        card.dane_zmienione.connect(self.dane.ustaw)
        from vexlab.gui.wiadomosci_allegro import PanelWiadomosci
        from vexlab.gui.zdjecia_karty_klienta import ZdjeciaKartyKlienta

        self.zdjecia = ZdjeciaKartyKlienta(cast(PanelWiadomosci, panel), self.dane)
        card.dane_zmienione.connect(self.zdjecia.ustaw)
        card.komunikat_zmieniony.connect(self.dane.status.setText)

    @classmethod
    def _ukryj(cls, item: QLayoutItem) -> None:
        widget = item.widget()
        if widget is not None:
            widget.hide()
        layout = item.layout()
        if layout is not None:
            for i in range(layout.count()):
                child = layout.itemAt(i)
                if child is not None:
                    cls._ukryj(child)
