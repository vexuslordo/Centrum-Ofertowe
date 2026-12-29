"""Wspólny wygląd kreatora GPSR; wyłącznie prezentacja i nawigacja."""

from pathlib import Path

from PySide6.QtCore import QByteArray, QEvent, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QFontDatabase, QIcon, QPainter, QPalette, QPixmap, QResizeEvent
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QApplication,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.design_system import logo_aplikacji
from vexlab.gui.tekst_podgladu import etykieta


def ikona_konfiguracji(nazwa: str, kolor: str = "#60A5FA") -> QIcon:
    source = Path(__file__).with_name("zasoby") / "lucide" / (nazwa + ".svg")
    svg = source.read_text(encoding="utf-8").replace('stroke="currentColor"', f'stroke="{kolor}"')
    renderer = QSvgRenderer(QByteArray(svg.encode()))
    pixmap = QPixmap(40, 40)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    pixmap.setDevicePixelRatio(2)
    return QIcon(pixmap)


def napis(text: str, name: str = "") -> QLabel:
    label = etykieta(text)
    label.setObjectName(name)
    label.setMinimumWidth(0)
    label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
    return label


def karta(title: str = "") -> tuple[QFrame, QVBoxLayout]:
    frame = QFrame()
    frame.setObjectName("kartaKonfiguracji")
    frame.setMinimumWidth(0)
    box = QVBoxLayout(frame)
    box.setContentsMargins(20, 20, 20, 20)
    box.setSpacing(12)
    if title:
        box.addWidget(napis(title, "tytulKartyKonfiguracji"))
    return frame, box


class ParaPolGPSR(QWidget):
    def __init__(self, producent: QWidget, osoba: QWidget) -> None:
        super().__init__()
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(12)
        self.karty = []
        for title, field, icon in (
            ("Producent GPSR *", producent, "producent"),
            ("Osoba odpowiedzialna w UE *", osoba, "uzytkownik"),
        ):
            frame, box = karta()
            box.addWidget(napis(title, "etykietaPolaKonfiguracji"))
            box.addWidget(field)
            hint = napis(
                "Brak na liście? Dodaj wpis w ustawieniach Allegro i pobierz dane ponownie.",
                "opisKonfiguracji",
            )
            box.addWidget(hint)
            frame.setProperty("rolaGPSR", icon)
            self.karty.append(frame)
        self._kolumny = 0
        self._uloz()

    def _uloz(self) -> None:
        cols = 2 if self.width() >= 660 else 1
        if cols != self._kolumny:
            self._kolumny = cols
            for i, frame in enumerate(self.karty):
                self.grid.addWidget(frame, i // cols, i % cols)
            self.grid.setColumnStretch(0, 1)
            self.grid.setColumnStretch(1, 1 if cols == 2 else 0)
            self.grid.activate()
            self.updateGeometry()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._uloz()


class PolaGPSR(QWidget):
    """Rozkłada istniejące pola konta i bezpieczeństwa obok siebie na szerokim ekranie."""

    def __init__(self, podmioty: QWidget, bezpieczenstwo: QWidget) -> None:
        super().__init__()
        self.podmioty, self.bezpieczenstwo = podmioty, bezpieczenstwo
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(12)
        self._cols = 0
        self._uloz()

    def _uloz(self) -> None:
        cols = 2 if self.width() >= 900 else 1
        if cols != self._cols:
            self._cols = cols
            self.grid.addWidget(self.podmioty, 0, 0, Qt.AlignmentFlag.AlignTop)
            self.grid.addWidget(self.bezpieczenstwo, 0 if cols == 2 else 1, 1 if cols == 2 else 0)
            self.grid.setColumnStretch(0, 3 if cols == 2 else 1)
            self.grid.setColumnStretch(1, 7 if cols == 2 else 0)

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._uloz()


class SkrotyBezpieczenstwa(QWidget):
    wstaw = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(6)
        self.przyciski: dict[str, QPushButton] = {}
        for title in ("Ostrzeżenie", "Instrukcja", "Dzieci", "Bateria", "Chemikalia"):
            button = QPushButton(title)
            button.setObjectName("fragmentBezpieczenstwa")
            button.setToolTip("Wstaw przykładowy fragment i dostosuj go do dokumentacji produktu.")
            button.clicked.connect(lambda checked=False, t=title: self.wstaw.emit(t))
            self.przyciski[title] = button
        self._cols = 0
        self._uloz()

    def _uloz(self) -> None:
        cols = 5 if self.width() >= 650 else 3
        if cols != self._cols:
            self._cols = cols
            for i, button in enumerate(self.przyciski.values()):
                self.grid.addWidget(button, i // cols, i % cols)

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._uloz()


class PozycjaPanelu(QPushButton):
    def __init__(self, title: str, opis: str) -> None:
        super().__init__()
        self.setObjectName("pozycjaPostepuKonfiguracji")
        self.setAccessibleName(title)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        row = QHBoxLayout(self)
        row.setContentsMargins(8, 10, 8, 10)
        row.setSpacing(12)
        self.symbol = QLabel()
        self.symbol.setObjectName("symbolPaneluKonfiguracji")
        self.symbol.setFixedSize(44, 44)
        self.symbol.setAlignment(Qt.AlignmentFlag.AlignCenter)
        row.addWidget(self.symbol)
        copy = QVBoxLayout()
        copy.setSpacing(5)
        self.nazwa = napis(title, "nazwaPolaPanelu")
        self.opis = napis(opis, "opisKonfiguracji")
        copy.addWidget(self.nazwa)
        copy.addWidget(self.opis)
        row.addLayout(copy, 1)
        for label in (self.symbol, self.nazwa, self.opis):
            label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)


class KrokKonfiguracji(QPushButton):
    def __init__(self, numer: int, title: str, opis: str) -> None:
        super().__init__()
        self.setObjectName("krokKonfiguracji")
        self.setFixedHeight(78)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.setAccessibleName(f"Krok {numer}: {title}")
        row = QHBoxLayout(self)
        row.setContentsMargins(4, 8, 8, 8)
        row.setSpacing(14)
        self.kolo = QLabel(str(numer))
        self.kolo.setObjectName("numerKrokuKonfiguracji")
        self.kolo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.kolo.setFixedSize(44, 44)
        row.addWidget(self.kolo)
        copy = QVBoxLayout()
        copy.setSpacing(5)
        top = QHBoxLayout()
        self.nazwa = napis(title, "nazwaKrokuKonfiguracji")
        top.addWidget(self.nazwa, 1)
        line = QFrame()
        line.setObjectName("lacznikKrokow")
        line.setFixedHeight(1)
        top.addWidget(line, 1)
        copy.addLayout(top)
        self.opis = napis(opis, "opisKonfiguracji")
        copy.addWidget(self.opis)
        row.addLayout(copy, 1)
        for label in (self.kolo, self.nazwa, self.opis, line):
            label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)


class WidokKonfiguracjiSprzedazy(QWidget):
    krok_wybrany = Signal(int)
    pole_wybrane = Signal(str)

    def __init__(self, parent: QWidget, liczba: int) -> None:
        super().__init__(parent)
        self.setObjectName("konfiguracjaOfertPremium")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._styl_w_trakcie = False
        self._zwarty: bool | None = None
        if "Inter Variable" not in QFontDatabase.families():
            QFontDatabase.addApplicationFont(
                str(Path(__file__).with_name("zasoby") / "fonty/inter/InterVariable.ttf")
            )
        self.glowny = QVBoxLayout(self)
        self.glowny.setContentsMargins(16, 16, 16, 16)
        self.glowny.setSpacing(18)
        brand = QHBoxLayout()
        logo = QLabel()
        logo.setPixmap(logo_aplikacji(False).pixmap(70, 28))
        brand.addWidget(logo)
        brand.addWidget(napis("VexLab · Konfiguracja ofert", "opisKonfiguracji"), 1)
        self.odswiez = QPushButton("Pobierz dane ponownie")
        self.odswiez.setIcon(ikona_konfiguracji("refresh-cw"))
        brand.addWidget(self.odswiez)
        self.glowny.addLayout(brand)
        heading = QHBoxLayout()
        headings = QVBoxLayout()
        headings.setSpacing(4)
        headings.addWidget(napis("GPSR, dostawa i warunki", "tytulKonfiguracji"))
        headings.addWidget(
            napis(
                f"Skonfiguruj ustawienia dla {liczba} ofert. "
                "SKU, EAN, ceny i ilości pozostają osobne.",
                "opisKonfiguracji",
            )
        )
        heading.addLayout(headings, 1)
        self.zakres = napis(f"{liczba} ofert", "zakresKonfiguracji")
        self.zakres.setMinimumWidth(96)
        self.zakres.setFixedHeight(40)
        self.zakres.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        self.zakres.setWordWrap(False)
        heading.addWidget(self.zakres)
        notice = napis(
            "Zmiany dotyczą tylko ustawień wspólnych dla wybranych ofert.",
            "zakresInformacjaKonfiguracji",
        )
        notice.setMinimumWidth(240)
        notice.setMaximumWidth(260)
        notice.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        heading.addWidget(notice)
        self.glowny.addLayout(heading)
        divider = QFrame()
        divider.setObjectName("lacznikKrokow")
        divider.setFixedHeight(1)
        self.glowny.addWidget(divider)
        self.kroki: list[KrokKonfiguracji] = []
        self.nawigacja_krokow = QGridLayout()
        self.nawigacja_krokow.setSpacing(12)
        for i, (title, opis) in enumerate(
            (
                ("GPSR", "Informacje o producencie i bezpieczeństwie"),
                ("Dostawa", "Metody i koszty dostawy"),
                ("Warunki sprzedaży", "Zwroty, reklamacje, regulamin"),
            )
        ):
            button = KrokKonfiguracji(i + 1, title, opis)
            button.clicked.connect(lambda checked=False, n=i: self.krok_wybrany.emit(n))
            self.kroki.append(button)
            self.nawigacja_krokow.addWidget(button, 0, i)
            self.nawigacja_krokow.setColumnStretch(i, 1)
        self.panel_postepu = QWidget()
        progress = QVBoxLayout(self.panel_postepu)
        progress.setContentsMargins(8, 8, 0, 8)
        progress.setSpacing(8)
        progress.addWidget(napis("Postęp konfiguracji", "opisKonfiguracji"))
        values = QHBoxLayout()
        self.pasek = QProgressBar()
        self.pasek.setRange(0, 100)
        self.pasek.setValue(0)
        self.pasek.setTextVisible(False)
        self.pasek.setFixedHeight(10)
        values.addWidget(self.pasek, 1)
        self.postep = napis("", "opisKonfiguracji")
        self.postep.setWordWrap(False)
        self.postep.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        values.addWidget(self.postep)
        progress.addLayout(values)
        self.nawigacja_krokow.addWidget(self.panel_postepu, 0, 3)
        self.nawigacja_krokow.setColumnStretch(3, 1)
        self.glowny.addLayout(self.nawigacja_krokow)
        self.workspace = QHBoxLayout()
        self.workspace.setSpacing(14)
        self.sidebar = QFrame()
        self.sidebar.setObjectName("panelPostepuKonfiguracji")
        self.sidebar.setMinimumWidth(0)
        side = QVBoxLayout(self.sidebar)
        side.setContentsMargins(14, 14, 14, 14)
        side.setSpacing(10)
        side.addWidget(napis("W tej sekcji uzupełnisz:", "opisKonfiguracji"))
        self.lista = QVBoxLayout()
        side.addLayout(self.lista)
        side.addStretch(1)
        alert, ab = karta()
        ab.setContentsMargins(12, 12, 12, 12)
        ab.setSpacing(10)
        alert_title = QHBoxLayout()
        alert_icon = QLabel()
        alert_icon.setPixmap(ikona_konfiguracji("info").pixmap(18, 18))
        alert_icon.setFixedSize(20, 20)
        alert_title.addWidget(alert_icon)
        alert_title.addWidget(napis("Dane z Allegro", "tytulAlertuKonfiguracji"), 1)
        ab.addLayout(alert_title)
        alert.setObjectName("alertAllegroKonfiguracji")
        ab.addWidget(
            napis(
                "Listy producentów i osób odpowiedzialnych pochodzą z Twojego konta Allegro. "
                "Brakujące wpisy dodaj w ustawieniach Allegro, a następnie pobierz dane ponownie.",
                "opisKonfiguracji",
            )
        )
        self.status = napis("Ustawienia konta Allegro", "statusKonfiguracji")
        ab.addWidget(self.status)
        self.odswiez_panel = QPushButton("Pobierz listy ponownie")
        self.odswiez_panel.setObjectName("pobierzPanelKonfiguracji")
        self.odswiez_panel.setIcon(ikona_konfiguracji("refresh-cw"))
        self.odswiez_panel.clicked.connect(self.odswiez.click)
        ab.addWidget(self.odswiez_panel, 0, Qt.AlignmentFlag.AlignLeft)
        side.addWidget(alert)
        self.sidebar_scroll = QScrollArea()
        self.sidebar_scroll.setWidgetResizable(True)
        self.sidebar_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.sidebar_scroll.setWidget(self.sidebar)
        self.sidebar_scroll.setMinimumWidth(0)
        self.tabs = QTabWidget()
        self.tabs.setObjectName("obszarKonfiguracji")
        self.tabs.tabBar().hide()
        self.tabs.setMinimumWidth(0)
        self.sidebar_scroll.setMinimumWidth(200)
        self.workspace.addWidget(self.sidebar_scroll, 3)
        self.workspace.addWidget(self.tabs, 10)
        self.glowny.addLayout(self.workspace, 1)
        self.stopka = QVBoxLayout()
        self.glowny.addLayout(self.stopka)
        self.pola: dict[str, PozycjaPanelu] = {}
        self._opisy_pol: dict[str, tuple[str, bool]] = {}
        self._motyw()

    def ustaw_pola(self, fields: tuple[tuple[str, str, bool], ...], ready: bool) -> None:
        values = (*fields, ("gotowe", "Gotowe do zastosowania", ready))
        if tuple(self.pola) != tuple(key for key, _, _ in values):
            for button in self.pola.values():
                self.lista.removeWidget(button)
                button.hide()
                button.deleteLater()
            self.pola.clear()
            descriptions = {
                "producent": "Wybierz producenta z listy pobranej z Allegro.",
                "osoba": "Wskaż osobę odpowiedzialną za zgodność produktu w UE.",
                "bezpieczenstwo": "Dodaj ostrzeżenia i instrukcje dla użytkowników.",
                "gotowe": "Zatwierdź wspólne ustawienia wybranych ofert.",
                "dostawa": "Wybierz metody i koszty dostawy.",
                "czas": "Określ czas przygotowania przesyłki.",
            }
            for key, title, _complete in values:
                button = PozycjaPanelu(title, descriptions.get(key, "Uzupełnij ustawienia oferty."))
                button.clicked.connect(lambda checked=False, name=key: self.pole_wybrane.emit(name))
                self.lista.addWidget(button)
                self.pola[key] = button
                button.setVisible(key != "gotowe")
        self._opisy_pol = {key: (title, complete) for key, title, complete in values}
        for key, title, complete in values:
            button = self.pola[key]
            button.setProperty("ukonczona", complete)
            symbol = {
                "producent": "factory",
                "osoba": "user-round",
                "bezpieczenstwo": "shield-check",
                "dostawa": "truck",
            }.get(key, "file-text")
            button.setIcon(ikona_konfiguracji(symbol))
            button.setIconSize(QSize(0, 0))
            button.symbol.setPixmap(ikona_konfiguracji(symbol).pixmap(24, 24))
            button.setToolTip(title + (" — uzupełnione" if complete else " — do uzupełnienia"))
            button.style().unpolish(button)
            button.style().polish(button)
        self._dopasuj_pola()
        QTimer.singleShot(0, self, self._dopasuj_pola)

    def _dopasuj_pola(self) -> None:
        for button in self.pola.values():
            available = max(60, button.width() - 88)
            height = button.nazwa.heightForWidth(available)
            if not self._zwarty:
                height += button.opis.heightForWidth(available)
            button.setFixedHeight(
                max(64 if self._zwarty else 76, height + (20 if self._zwarty else 32))
            )
        side = self.sidebar.layout()
        if side is not None:
            side.invalidate()
            self.sidebar.setMinimumHeight(
                max(side.minimumSize().height(), side.totalHeightForWidth(self.sidebar.width()))
            )
            side.activate()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        if hasattr(self, "panel_postepu"):
            if self.width() >= 1100:
                self.nawigacja_krokow.addWidget(self.panel_postepu, 0, 3)
                self.nawigacja_krokow.setColumnStretch(3, 1)
            else:
                self.nawigacja_krokow.addWidget(self.panel_postepu, 1, 0, 1, 3)
                self.nawigacja_krokow.setColumnStretch(3, 0)
        if hasattr(self, "pola"):
            compact = self.height() < 850
            if compact != self._zwarty:
                self._zwarty = compact
                self.glowny.setContentsMargins(
                    12 if compact else 16,
                    10 if compact else 16,
                    12 if compact else 16,
                    10 if compact else 16,
                )
                self.glowny.setSpacing(8 if compact else 18)
                side = self.sidebar.layout()
                if side is not None:
                    side.setContentsMargins(
                        10 if compact else 14,
                        10 if compact else 14,
                        10 if compact else 14,
                        10 if compact else 14,
                    )
                    side.setSpacing(6 if compact else 10)
                for button in self.pola.values():
                    button.opis.setVisible(not compact)
                    button.setToolTip(button.opis.text())
                for frame in self.findChildren(QFrame, "kartaKonfiguracji"):
                    layout = frame.layout()
                    if layout is not None:
                        layout.setContentsMargins(
                            8 if compact else 20,
                            8 if compact else 20,
                            8 if compact else 20,
                            8 if compact else 20,
                        )
                        layout.setSpacing(6 if compact else 12)
                for form in self.findChildren(QFormLayout):
                    form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
                for editor in self.findChildren(QPlainTextEdit):
                    editor.setMinimumHeight(70 if compact else 220)
                    editor.setMaximumHeight(100 if compact else 260)
                self._motyw()
            QTimer.singleShot(0, self, self._dopasuj_pola)

    def oznacz_pole(self, key: str) -> None:
        for name, button in self.pola.items():
            button.setProperty("aktywnePole", name == key)
            button.style().unpolish(button)
            button.style().polish(button)

    def postep_krokow(self, ready: tuple[bool, ...], current: int) -> None:
        self.pasek.setValue(round(sum(ready) / len(ready) * 100))
        for i, button in enumerate(self.kroki):
            button.kolo.setText("" if ready[i] else str(i + 1))
            button.kolo.setPixmap(
                ikona_konfiguracji("circle-check").pixmap(24, 24) if ready[i] else QPixmap()
            )
            if not ready[i]:
                button.kolo.setText(str(i + 1))
            button.setProperty("biezacyKrok", current == i)
            button.setProperty(
                "stanKroku", "gotowy" if ready[i] else "aktywny" if current == i else "brak"
            )
            button.style().unpolish(button)
            button.style().polish(button)
            for label in (button.kolo, button.nazwa, button.opis):
                label.style().unpolish(label)
                label.style().polish(label)

    def _motyw(self) -> None:
        if self._styl_w_trakcie:
            return
        self._styl_w_trakcie = True
        try:
            dark = QApplication.palette().color(QPalette.ColorRole.Text).lightness() > 128
            bg, panel, card_bg, line, text, muted, blue, akcent_ukonczonych = (
                (
                    "#07111F",
                    "#101B2E",
                    "#16253D",
                    "rgba(255,255,255,0.08)",
                    "#F8FAFC",
                    "#94A3B8",
                    "#60A5FA",
                    "#60A5FA",
                )
                if dark
                else (
                    "#F2F6FC",
                    "#FFFFFF",
                    "#F7FAFF",
                    "#D3DFED",
                    "#172235",
                    "#526580",
                    "#1764BB",
                    "#1764BB",
                )
            )
            aktywny = "#102C4E" if dark else "#E6F0FF"
            padding = 6 if self._zwarty else 10
            stylesheet = f"""
QWidget#konfiguracjaOfertPremium {{background:{bg};
color:{text};
font-family:"Inter Variable", "Inter", "Geist";
font-size:14px;
}}
QWidget#konfiguracjaOfertPremium QWidget {{font-family:"Inter Variable", "Inter", "Geist";}}
QWidget#konfiguracjaOfertPremium QLabel {{font-size:14px;
background:transparent;
border:0;
color:{text};
}}
QWidget#konfiguracjaOfertPremium QLabel#tytulKonfiguracji {{font-size:28px;
font-weight:600;
}}
QWidget#konfiguracjaOfertPremium QLabel#tytulKartyKonfiguracji {{font-size:18px;
font-weight:600;
}}
QWidget#konfiguracjaOfertPremium QLabel#etykietaPolaKonfiguracji {{font-size:13px;font-weight:500;}}
QWidget#konfiguracjaOfertPremium QLabel#opisKonfiguracji {{color:{muted};
font-size:12px;
}}
QWidget#konfiguracjaOfertPremium QLabel#zakresKonfiguracji {{padding:10px 16px;
border:1px solid {line};
border-radius:10px;
color:{blue};
}}
QFrame#kartaKonfiguracji,
QFrame#panelPostepuKonfiguracji {{background:{card_bg};
border:1px solid {line};
border-radius:12px;
}}
QFrame#alertAllegroKonfiguracji {{background:{panel};
border:1px solid {blue};
border-radius:12px;
}}
QScrollArea,
QTabWidget#obszarKonfiguracji::pane {{border:0;
background:transparent;
}}
QWidget#konfiguracjaOfertPremium QPushButton#krokKonfiguracji {{background:{panel};
border:1px solid {line};
border-radius:12px;
text-align:left;
padding:8px 14px;
color:{muted};
}}
QWidget#konfiguracjaOfertPremium QPushButton#krokKonfiguracji[stanKroku="aktywny"] {{
border-color:#3B82F6;
color:{blue};
background:{card_bg};
}}
QWidget#konfiguracjaOfertPremium QPushButton#krokKonfiguracji[stanKroku="gotowy"] {{
border-color:{akcent_ukonczonych};
color:{akcent_ukonczonych};
}}
QWidget#konfiguracjaOfertPremium QPushButton#pozycjaPostepuKonfiguracji {{text-align:left;
font-size:13px;
padding:8px;
border:1px solid {line};
border-radius:10px;
color:{muted};
background:transparent;
}}
QWidget#konfiguracjaOfertPremium QPushButton#pozycjaPostepuKonfiguracji[ukonczona="true"] {{
color:{akcent_ukonczonych};
}}
QWidget#konfiguracjaOfertPremium QPushButton#pozycjaPostepuKonfiguracji:hover,
QWidget#konfiguracjaOfertPremium QPushButton#pozycjaPostepuKonfiguracji:focus {{border-color:{blue};
}}
QWidget#konfiguracjaOfertPremium QPushButton {{min-height:22px;
padding:10px 12px;border-radius:12px;font-size:13px;}}
QWidget#konfiguracjaOfertPremium QPushButton:hover {{border-color:{blue};}}
QWidget#konfiguracjaOfertPremium QPushButton:disabled {{color:{muted};}}
QWidget#konfiguracjaOfertPremium QComboBox,
QWidget#konfiguracjaOfertPremium QLineEdit,
QWidget#konfiguracjaOfertPremium QPlainTextEdit {{background:{panel};
border:1px solid {line};
border-radius:12px;
padding:{padding}px;
min-height:22px;
font-size:14px;
color:{text};
}}
QWidget#konfiguracjaOfertPremium QPlainTextEdit:focus,
QWidget#konfiguracjaOfertPremium QComboBox:focus {{border-color:#3B82F6;
}}
QWidget#konfiguracjaOfertPremium QPushButton#primary {{background:#3B82F6;
border:1px solid #348BFF;
border-radius:10px;
color:white;
font-weight:600;
padding:12px 20px;
}}
QWidget#konfiguracjaOfertPremium QPushButton#fragmentBezpieczenstwa {{min-height:18px;
border:1px solid {line};
border-radius:8px;
padding:6px;
color:{blue};
background:{panel};
}}
QWidget#konfiguracjaOfertPremium QLabel[sekcjaUstawien="gotowa"] {{color:{akcent_ukonczonych};
}}

QWidget#konfiguracjaOfertPremium QLabel[bladLimitu="true"] {{color:#EF4444;}}
QWidget#konfiguracjaOfertPremium QPushButton#krokKonfiguracji[biezacyKrok="true"] {{
background:{aktywny};
border:2px solid #3B82F6;font-weight:600;}}
QWidget#konfiguracjaOfertPremium QPushButton#pozycjaPostepuKonfiguracji[aktywnePole="true"] {{
border-color:{blue};}}
QWidget#konfiguracjaOfertPremium QPushButton#krokKonfiguracji,
QWidget#konfiguracjaOfertPremium QPushButton#krokKonfiguracji[biezacyKrok="true"] {{
background:transparent;border:0;padding:0;
}}
QWidget#konfiguracjaOfertPremium QPushButton#krokKonfiguracji:focus {{
border:0;
}}
QWidget#konfiguracjaOfertPremium QLabel#numerKrokuKonfiguracji {{
background:{card_bg};border:1px solid {line};border-radius:22px;
color:{muted};font-size:18px;
}}
QWidget#konfiguracjaOfertPremium QPushButton[biezacyKrok="true"] QLabel#numerKrokuKonfiguracji {{
background:#1671F5;border-color:#60A5FA;color:white;
}}
QWidget#konfiguracjaOfertPremium QLabel#nazwaKrokuKonfiguracji {{
font-size:14px;font-weight:600;
}}
QWidget#konfiguracjaOfertPremium QPushButton#pozycjaPostepuKonfiguracji {{
background:transparent;border:0;padding:0;
}}
QWidget#konfiguracjaOfertPremium QPushButton#pozycjaPostepuKonfiguracji:hover,
QWidget#konfiguracjaOfertPremium QPushButton#pozycjaPostepuKonfiguracji:focus {{
background:{aktywny};border:1px solid {line};
}}
QWidget#konfiguracjaOfertPremium QLabel#symbolPaneluKonfiguracji {{
background:{aktywny};border:1px solid {line};border-radius:10px;
}}
QWidget#konfiguracjaOfertPremium QLabel#nazwaPolaPanelu {{
font-size:13px;font-weight:600;
}}
QWidget#konfiguracjaOfertPremium QFrame#lacznikKrokow {{
background:{line};border:0;
}}
QWidget#konfiguracjaOfertPremium QLabel#zakresInformacjaKonfiguracji {{
background:{panel};border:1px solid {line};border-radius:10px;
padding:10px 12px;color:{muted};font-size:12px;
}}

QWidget#konfiguracjaOfertPremium QFrame#panelPostepuKonfiguracji {{
background:{panel};
}}
QWidget#konfiguracjaOfertPremium QFrame#alertAllegroKonfiguracji {{
background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 {aktywny},stop:1 {panel});
border:1px solid rgba(59,130,246,0.35);border-radius:8px;
}}
QWidget#konfiguracjaOfertPremium QLabel#tytulAlertuKonfiguracji {{
font-size:13px;font-weight:600;color:{blue};
}}
QWidget#konfiguracjaOfertPremium QPushButton#pobierzPanelKonfiguracji {{
min-height:16px;padding:8px 12px;font-size:12px;
background:{aktywny};color:{text};border:1px solid {blue};border-radius:6px;
}}

"""
            if self.styleSheet() != stylesheet:
                self.setStyleSheet(stylesheet)
        finally:
            self._styl_w_trakcie = False

    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange and hasattr(self, "pola"):
            QTimer.singleShot(0, self, self._motyw)
