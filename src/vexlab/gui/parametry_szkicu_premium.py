"""Karty dynamicznych parametrów; prezentacja bez reguł Allegro i odczytów API."""

from PySide6.QtCore import QEvent, Qt, QTimer
from PySide6.QtGui import QMouseEvent, QPalette, QPixmap, QResizeEvent
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.uklad_konfiguracji_sprzedazy import ikona_konfiguracji, napis


def grupa_parametru(nazwa: str) -> str:
    """Wyłącznie etykiety prezentacji; nie zmienia właściciela ani źródła pola."""
    name = nazwa.casefold()
    if any(v in name for v in ("taryf", "celn")):
        return "Handel międzynarodowy"
    if any(v in name for v in ("waga", "wymiar", "długo", "szeroko", "wysoko", "masa")):
        return "Dane logistyczne"
    if any(v in name for v in ("producent", "katalog")):
        return "Dane producenta"
    if any(v in name for v in ("stan", "opakowan")):
        return "Stan produktu"
    return "Dodatkowe parametry"


class NazwaParametru(QLabel):
    def __init__(self, nazwa: str, check: QCheckBox | None) -> None:
        super().__init__(nazwa)
        self.check = check
        self.setObjectName("nazwaParametruPremium")
        self.setWordWrap(True)
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        if check is not None:
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.setBuddy(check)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if self.check is not None and event.button() == Qt.MouseButton.LeftButton:
            self.check.toggle()
            self.check.setFocus()
            event.accept()
            return
        super().mouseReleaseEvent(event)


class KartaParametru(QFrame):
    def __init__(
        self,
        nazwa: str,
        wymagany: bool,
        pole: QComboBox | QLineEdit,
        check: QCheckBox | None,
    ) -> None:
        super().__init__()
        self.setObjectName("kartaParametruPremium")
        self.setMinimumWidth(0)
        self.pole, self.wymagany = pole, wymagany
        self.zrodlo: QComboBox | None = None
        self.glowny = QVBoxLayout(self)
        self.glowny.setContentsMargins(16, 14, 16, 14)
        self.glowny.setSpacing(10)
        self.main = QGridLayout()
        self.main.setContentsMargins(0, 0, 0, 0)
        self.main.setHorizontalSpacing(18)
        self.main.setVerticalSpacing(10)
        self.opis = QWidget()
        labels = QHBoxLayout(self.opis)
        labels.setContentsMargins(0, 0, 0, 0)
        labels.setSpacing(12)
        if check is not None:
            check.setObjectName("wyborPolaPremium")
            check.setFixedWidth(26)
            labels.addWidget(check)
        copy = QVBoxLayout()
        copy.setSpacing(4)
        self.nazwa = NazwaParametru(nazwa + (" *" if wymagany else ""), check)
        copy.addWidget(self.nazwa)
        self.stan = napis("", "stanParametruPremium")
        copy.addWidget(self.stan)
        labels.addLayout(copy, 1)
        self.glowny.addLayout(self.main)
        self.form = QFormLayout()
        self.form.setContentsMargins(0, 0, 0, 0)
        self.form.setSpacing(8)
        self.form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        self.form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        self.glowny.addLayout(self.form)
        pole.setMinimumWidth(0)
        pole.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        if isinstance(pole, QComboBox):
            pole.setMinimumContentsLength(8)
            pole.currentIndexChanged.connect(self.odswiez)
        else:
            pole.textChanged.connect(self.odswiez)
        self._cols = 0
        self._uloz()
        self.odswiez()

    def _uloz(self) -> None:
        cols = 2 if self.width() >= 500 else 1
        if cols != self._cols:
            self._cols = cols
            self.main.addWidget(self.opis, 0, 0)
            self.main.addWidget(self.pole, 0 if cols == 2 else 1, 1 if cols == 2 else 0)
            self.main.setColumnStretch(0, 3 if cols == 2 else 1)
            self.main.setColumnStretch(1, 7 if cols == 2 else 0)
            self.main.activate()
            self.updateGeometry()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        QTimer.singleShot(0, self, self._uloz)

    def ustaw_zrodlo(self, source: QComboBox) -> None:
        self.zrodlo = source
        source.currentIndexChanged.connect(self.odswiez)
        self.odswiez()

    def odswiez(self) -> None:
        inherited = bool(self.zrodlo and self.zrodlo.currentData())
        value = self.pole.currentData() if isinstance(self.pole, QComboBox) else self.pole.text()
        text = (
            "Wartość z każdej pozycji paczki"
            if inherited
            else "Wartość w formularzu"
            if value
            else "Parametr wymagany przez Allegro"
            if self.wymagany
            else "Parametr dodatkowy"
        )
        self.stan.setText(text)
        self.stan.setProperty("stanPola", "paczka" if inherited else "wartosc" if value else "brak")
        self.stan.style().unpolish(self.stan)
        self.stan.style().polish(self.stan)


class GrupaParametrow(QFrame):
    def __init__(self, title: str) -> None:
        super().__init__()
        self.setObjectName("grupaParametrowPremium")
        self.setMinimumWidth(0)
        box = QVBoxLayout(self)
        box.setContentsMargins(12, 12, 12, 12)
        box.setSpacing(10)
        self.title = title
        self.przycisk = QPushButton(title)
        self.przycisk.setObjectName("naglowekGrupyParametrow")
        self.przycisk.setCheckable(True)
        self.przycisk.setChecked(True)
        self.przycisk.setIcon(ikona_konfiguracji("chevron-up"))
        box.addWidget(self.przycisk)
        self.host = QWidget()
        self.pola = QVBoxLayout(self.host)
        self.pola.setContentsMargins(0, 0, 0, 0)
        self.pola.setSpacing(8)
        box.addWidget(self.host)
        self.przycisk.toggled.connect(self.host.setVisible)
        self.przycisk.toggled.connect(
            lambda expanded: self.przycisk.setIcon(
                ikona_konfiguracji("chevron-up" if expanded else "chevron-down")
            )
        )
        self.liczba = 0

    def dodaj(self, karta: KartaParametru) -> None:
        self.pola.addWidget(karta)
        self.liczba += 1
        self.przycisk.setText(f"{self.title} · {self.liczba}")
        self.przycisk.setAccessibleName(f"Zwiń lub rozwiń: {self.title}, pól: {self.liczba}")


class WidokParametrowSzkicu(QWidget):
    def __init__(
        self, dialog: QDialog, nazwa: str, kategoria: str, liczba: int, obraz: bytes = b""
    ) -> None:
        super().__init__(dialog)
        self.setObjectName("parametrySzkicuPremium")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._styl_w_trakcie = False
        self.glowny = QVBoxLayout(self)
        self.glowny.setContentsMargins(20, 18, 20, 18)
        self.glowny.setSpacing(12)
        header = QHBoxLayout()
        header.setSpacing(18)
        image = QLabel()
        self.zdjecie = image
        image.setObjectName("zdjecieParametrow")
        image.setFixedSize(88, 88)
        image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pixmap = QPixmap()
        if obraz:
            pixmap.loadFromData(obraz)
        image.setPixmap(
            pixmap.scaled(
                80,
                80,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            if not pixmap.isNull()
            else ikona_konfiguracji("package").pixmap(38, 38)
        )
        image.setAccessibleName(
            "Zdjęcie produktu" if not pixmap.isNull() else "Brak wczytanego zdjęcia"
        )
        header.addWidget(image)
        copy = QVBoxLayout()
        copy.setSpacing(7)
        copy.addWidget(napis(nazwa, "tytulParametrowPremium"))
        copy.addWidget(napis("Kategoria Allegro: " + kategoria, "opisParametrowPremium"))
        header.addLayout(copy, 3)
        info = napis(
            "Wartości z paczki są pobierane osobno dla każdego produktu. "
            "Uzupełnij wymagane pola; pozostałe są w Dodatkowe.",
            "informacjaParametrowPremium",
        )
        info_panel = QFrame()
        info_panel.setObjectName("informacjaNaglowkaParametrow")
        info_box = QHBoxLayout(info_panel)
        info_box.setContentsMargins(14, 12, 14, 12)
        info_icon = QLabel()
        info_icon.setFixedWidth(30)
        info_icon.setPixmap(ikona_konfiguracji("info").pixmap(26, 26))
        info_box.addWidget(info_icon)
        info_box.addWidget(info, 1)
        self.info_panel = info_panel
        self.setToolTip(info.text())
        header.addWidget(info_panel, 2)
        self.glowny.addLayout(header)
        self.globalne = QVBoxLayout()
        self.globalne.setContentsMargins(0, 0, 0, 0)
        self.glowny.addLayout(self.globalne)
        self.tabs = QTabWidget()
        self.tabs.setObjectName("zakladkiParametrowPremium")
        self.tabs.setMinimumWidth(0)
        self.required_host = QWidget()
        self.required_host.setObjectName("trescParametrowPremium")
        self.required = QGridLayout(self.required_host)
        self.required.setContentsMargins(0, 4, 0, 4)
        self.required.setSpacing(10)
        self.required.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.wymagane_karty: list[KartaParametru] = []
        self._uklad_wymaganych: tuple[int, int] | None = None
        self.optional_host = QWidget()
        self.optional_host.setObjectName("trescParametrowPremium")
        self.optional_host.setMinimumWidth(0)
        self.optional = QGridLayout(self.optional_host)
        self.optional.setContentsMargins(0, 4, 0, 4)
        self.optional.setSpacing(12)
        for host, title in ((self.required_host, "Wymagane"), (self.optional_host, "Dodatkowe")):
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            scroll.setWidget(host)
            self.tabs.addTab(scroll, title)
        self.glowny.addWidget(self.tabs, 1)
        self.grupy: dict[str, GrupaParametrow] = {}
        self.karty: list[KartaParametru] = []
        self.liczniki = [0, 0]
        self._uklad_grup: tuple[int, int] | None = None
        self._zwarty: bool | None = None
        panel = QFrame()
        panel.setObjectName("zakresParametrowPremium")
        panel_box = QHBoxLayout(panel)
        panel_box.setContentsMargins(14, 12, 14, 12)
        panel_box.setSpacing(18)
        icon = QLabel()
        icon.setPixmap(ikona_konfiguracji("info").pixmap(26, 26))
        icon.setFixedWidth(30)
        panel_box.addWidget(icon)
        self.wskazowka = napis(
            f"Zakres: {liczba} ofert. Uzupełnij pola, a następnie zastosuj zmiany.",
            "opisParametrowPremium",
        )
        panel_box.addWidget(self.wskazowka, 1)
        self.advanced_layout = QVBoxLayout()
        panel_box.addLayout(self.advanced_layout)
        self.glowny.addWidget(panel)
        self.glowny.addWidget(
            napis(
                "Parametry wymagane i wymagania warunkowe sprawdza Allegro. "
                "GPSR i dostawę ustawisz przez „GPSR, dostawa i warunki…” w głównym oknie.",
                "opisParametrowPremium",
            )
        )
        self.opcje = QVBoxLayout()
        self.glowny.addLayout(self.opcje)
        self.footer = QHBoxLayout()
        self.podsumowanie = napis("", "opisParametrowPremium")
        self.podsumowanie.setObjectName("podsumowanie_parametrow")
        self.footer.addWidget(self.podsumowanie, 1)
        self.glowny.addLayout(self.footer)
        self._motyw()

    def ustaw_ean(self, check: QCheckBox) -> None:
        frame = QFrame()
        frame.setObjectName("opcjaEanParametrow")
        box = QVBoxLayout(frame)
        box.setContentsMargins(12, 8, 12, 8)
        box.setSpacing(4)
        box.addWidget(check)
        box.addWidget(
            napis("EAN pozostanie w paczce. Ustawienie dotyczy Allegro.", "opisParametrowPremium")
        )
        self.globalne.addWidget(frame)

    def dodaj_parametr(
        self,
        nazwa: str,
        wymagany: bool,
        pole: QComboBox | QLineEdit,
        check: QCheckBox | None = None,
        *,
        licz: bool = True,
    ) -> QFormLayout:
        karta = KartaParametru(nazwa, wymagany, pole, check)
        self.karty.append(karta)
        if wymagany or not licz:
            self.wymagane_karty.append(karta)
            self._uloz_wymagane()
        else:
            group = grupa_parametru(nazwa)
            if group not in self.grupy:
                self.grupy[group] = GrupaParametrow(group)
            self.grupy[group].dodaj(karta)
            self._uloz_grupy()
        if licz:
            self.liczniki[0 if wymagany else 1] += 1
        for i, title in enumerate(("Wymagane", "Dodatkowe")):
            self.tabs.setTabText(i, f"{title}  {self.liczniki[i]}")
        return karta.form

    def _kolumny(self) -> int:
        width = self.tabs.contentsRect().width() - 32
        return 3 if width >= 1700 else 2 if width >= 1080 else 1

    def _uloz_wymagane(self) -> None:
        cols = self._kolumny()
        key = (cols, len(self.wymagane_karty))
        if self._uklad_wymaganych == key:
            return
        self._uklad_wymaganych = key
        for i, card in enumerate(self.wymagane_karty):
            self.required.addWidget(card, i // cols, i % cols, Qt.AlignmentFlag.AlignTop)
        for col in range(3):
            self.required.setColumnStretch(col, 1 if col < cols else 0)

    def _dopasuj(self) -> None:
        self._uloz_wymagane()
        self._uloz_grupy()
        compact = self.height() < 850
        self.info_panel.setVisible(self.width() >= 1050 and not compact)
        self.zdjecie.setFixedSize(60 if compact else 88, 60 if compact else 88)
        if compact != self._zwarty:
            self._zwarty = compact
            self.glowny.setContentsMargins(
                12 if compact else 20,
                10 if compact else 18,
                12 if compact else 20,
                10 if compact else 18,
            )
            self.glowny.setSpacing(6 if compact else 12)
            for card in self.karty:
                card.glowny.setContentsMargins(12, 8 if compact else 14, 12, 8 if compact else 14)
                card.glowny.setSpacing(6 if compact else 10)
            self._motyw()

    def _uloz_grupy(self) -> None:
        cols = self._kolumny()
        key = (cols, len(self.grupy))
        if self._uklad_grup == key:
            return
        self._uklad_grup = key
        for row in range(self.optional.rowCount()):
            self.optional.setRowStretch(row, 0)
        order = (
            "Dane producenta",
            "Dane logistyczne",
            "Handel międzynarodowy",
            "Stan produktu",
            "Dodatkowe parametry",
        )
        groups = sorted(self.grupy.values(), key=lambda g: order.index(g.title))
        for i, group in enumerate(groups):
            self.optional.addWidget(group, i // cols, i % cols, Qt.AlignmentFlag.AlignTop)
        for col in range(3):
            self.optional.setColumnStretch(col, 1 if col < cols else 0)
        self.optional.setRowStretch((len(self.grupy) + cols - 1) // cols, 1)

    def zrodlo(self, pole: QComboBox | QLineEdit, source: QComboBox) -> None:
        for karta in self.karty:
            if karta.pole is pole:
                karta.ustaw_zrodlo(source)
                return

    def przyciski(self, buttons: QDialogButtonBox) -> None:
        buttons.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        buttons.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.footer.addWidget(buttons)
        for button in buttons.buttons():
            button.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            primary = buttons.buttonRole(button) == QDialogButtonBox.ButtonRole.AcceptRole
            button.setIcon(
                ikona_konfiguracji("check", "#FFFFFF") if primary else ikona_konfiguracji("x")
            )
            button.setObjectName(
                "zastosujParametryPremium" if primary else "anulujParametryPremium"
            )

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        if hasattr(self, "grupy"):
            QTimer.singleShot(0, self, self._dopasuj)

    def _motyw(self) -> None:
        if self._styl_w_trakcie:
            return
        self._styl_w_trakcie = True
        try:
            dark = QApplication.palette().color(QPalette.ColorRole.Text).lightness() > 128
            bg, panel, card, line, text, muted, blue = (
                ("#07111F", "#101B2E", "#0F1B2D", "#243952", "#F8FAFC", "#94A3B8", "#60A5FA")
                if dark
                else ("#F2F6FC", "#FFFFFF", "#F7FAFF", "#D3DFED", "#172235", "#526580", "#1764BB")
            )
            padding = 6 if self._zwarty else 9
            style = f"""
QWidget#parametrySzkicuPremium,
QWidget#parametrySzkicuPremium QWidget#trescParametrowPremium {{background:{bg};}}
QWidget#parametrySzkicuPremium QWidget {{font-family:'Inter Variable','Inter','Geist';}}
QWidget#parametrySzkicuPremium QLabel {{background:transparent;color:{text};font-size:13px;}}
QWidget#parametrySzkicuPremium QLabel#tytulParametrowPremium {{font-size:18px;font-weight:600;}}
QWidget#parametrySzkicuPremium QLabel#nazwaParametruPremium {{font-size:14px;font-weight:500;}}
QWidget#parametrySzkicuPremium QLabel#informacjaParametrowPremium,
QWidget#parametrySzkicuPremium QLabel#opisParametrowPremium,
QWidget#parametrySzkicuPremium QLabel#stanParametruPremium {{font-size:12px;color:{muted};}}
QWidget#parametrySzkicuPremium QLabel#stanParametruPremium[stanPola="paczka"],
QWidget#parametrySzkicuPremium QLabel#stanParametruPremium[stanPola="wartosc"] {{color:{blue};}}
QWidget#parametrySzkicuPremium QFrame#kartaParametruPremium,
QWidget#parametrySzkicuPremium QFrame#grupaParametrowPremium {{
background:{panel};border:1px solid {line};border-radius:12px;}}
QWidget#parametrySzkicuPremium QFrame#informacjaNaglowkaParametrow,
QWidget#parametrySzkicuPremium QFrame#zakresParametrowPremium {{
background:{panel};border:1px solid #285B99;border-radius:12px;padding:12px;color:{muted};}}
QWidget#parametrySzkicuPremium QLabel#zdjecieParametrow {{
background:{card};border:1px solid {line};border-radius:12px;}}
QWidget#parametrySzkicuPremium QScrollArea,
QWidget#parametrySzkicuPremium QTabWidget::pane {{background:transparent;border:0;}}
QWidget#parametrySzkicuPremium QTabBar::tab {{background:{panel};color:{muted};
border:1px solid {line};padding:12px 22px;margin-right:8px;border-radius:8px;}}
QWidget#parametrySzkicuPremium QTabBar::tab:selected {{color:{blue};
background:{card};border-bottom:3px solid #3B82F6;}}
QWidget#parametrySzkicuPremium QLineEdit,
QWidget#parametrySzkicuPremium QComboBox {{background:{card};color:{text};
border:1px solid {line};border-radius:9px;padding:{padding}px;min-height:20px;}}
QWidget#parametrySzkicuPremium QLineEdit:focus,
QWidget#parametrySzkicuPremium QComboBox:focus {{border:2px solid #3B82F6;}}
QWidget#parametrySzkicuPremium QPushButton {{background:{card};color:{text};
border:1px solid {line};border-radius:9px;padding:10px 14px;}}
QWidget#parametrySzkicuPremium QPushButton:hover {{border-color:{blue};}}
QWidget#parametrySzkicuPremium QPushButton#naglowekGrupyParametrow {{
text-align:left;color:{blue};border:0;font-size:15px;font-weight:600;}}
QWidget#parametrySzkicuPremium QPushButton#zastosujParametryPremium {{
background:#3B82F6;border:1px solid #60A5FA;color:white;font-size:14px;}}
QWidget#parametrySzkicuPremium QPushButton:disabled {{color:{muted};background:{panel};}}
QWidget#parametrySzkicuPremium QCheckBox {{background:transparent;color:{text};spacing:10px;}}
QWidget#parametrySzkicuPremium QCheckBox#wyborPolaPremium {{font-size:1px;color:transparent;}}
QWidget#parametrySzkicuPremium QCheckBox::indicator {{width:22px;height:22px;}}
QWidget#parametrySzkicuPremium QFrame#grupaParametrowPremium QFrame#kartaParametruPremium {{
background:transparent;border:0;
}}

QWidget#parametrySzkicuPremium QFrame#opcjaEanParametrow {{
background:{panel};border:1px solid {line};border-radius:10px;
}}

QWidget#parametrySzkicuPremium QPushButton#zastosujParametryPremium:disabled {{
background:{panel};color:{muted};border-color:{line};
}}

"""
            if self.styleSheet() != style:
                self.setStyleSheet(style)
        finally:
            self._styl_w_trakcie = False

    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange and hasattr(self, "grupy"):
            QTimer.singleShot(0, self, self._motyw)
