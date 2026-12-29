"""Prezentacja istniejącego wyboru kategorii; bez dostępu do API i danych."""

from pathlib import Path

from PySide6.QtCore import QEvent, QObject, Qt, QTimer
from PySide6.QtGui import QAction, QFontDatabase, QIcon, QMouseEvent, QPalette
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.uklad_konfiguracji_sprzedazy import ikona_konfiguracji, napis


def odznaka(symbol: str, title: str, detail: str) -> QFrame:
    frame = QFrame()
    frame.setObjectName("odznakaKategorii")
    frame.setMinimumWidth(180)
    layout = QHBoxLayout(frame)
    layout.setContentsMargins(12, 10, 12, 10)
    layout.setSpacing(12)
    icon = QLabel()
    icon.setPixmap(ikona_konfiguracji(symbol).pixmap(28, 28))
    icon.setFixedWidth(32)
    layout.addWidget(icon)
    copy = QVBoxLayout()
    copy.setSpacing(4)
    copy.addWidget(napis(title, "opisKategorii"))
    copy.addWidget(napis(detail, "naglowekInformacjiKategorii"))
    layout.addLayout(copy, 1)
    return frame


class KartaKategorii(QFrame):
    def __init__(self, symbol: str, title: str, opis: str, field: QWidget) -> None:
        super().__init__()
        self.setObjectName("kartaKategorii")
        self.setMinimumWidth(0)
        self.setMinimumHeight(0)
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(14, 10, 14, 10)
        self.grid.setHorizontalSpacing(18)
        self.grid.setVerticalSpacing(12)
        self.opis = QWidget()
        layout = QHBoxLayout(self.opis)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        icon = QLabel()
        icon.setObjectName("ikonaKategorii")
        icon.setFixedSize(40, 40)
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setPixmap(ikona_konfiguracji(symbol, "#BAD7FF").pixmap(28, 28))
        layout.addWidget(icon)
        text = QVBoxLayout()
        text.setSpacing(6)
        text.addWidget(napis(title, "naglowekKartyKategorii"))
        self.pomoc = napis(opis, "opisKategorii")
        text.addWidget(self.pomoc)
        layout.addLayout(text, 1)
        self.field = field
        self.grid.addWidget(self.opis, 0, 0)
        self.grid.addWidget(self.field, 0, 1)
        self.grid.setColumnStretch(0, 3)
        self.grid.setColumnStretch(1, 7)

    def ustaw_zwarty(self, zwarty: bool) -> None:
        self.pomoc.setVisible(not zwarty)
        self.grid.setContentsMargins(12, 6 if zwarty else 10, 12, 6 if zwarty else 10)


class WyborKategoriiAllegro(QDialog):
    def __init__(self, parent: QWidget, tytul: str, liczba: int) -> None:
        super().__init__(parent)
        self.setObjectName("wyborKategoriiPremium")
        self.setWindowTitle("Nowy produkt • wybierz kategorię Allegro")
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, False)
        self.setSizeGripEnabled(False)
        self._styl_w_trakcie = False
        zasoby = Path(__file__).with_name("zasoby")
        if "Inter Variable" not in QFontDatabase.families():
            QFontDatabase.addApplicationFont(str(zasoby / "fonty/inter/InterVariable.ttf"))
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(10)
        header = QHBoxLayout()
        header.setSpacing(16)
        logo = QLabel()
        logo.setPixmap(QIcon(str(zasoby / "allegro-wordmark.svg")).pixmap(90, 34))
        logo.setFixedWidth(96)
        header.addWidget(logo)
        copy = QVBoxLayout()
        copy.setSpacing(8)
        copy.addWidget(napis("Nowy produkt – wybierz kategorię Allegro", "tytulKategorii"))
        copy.addWidget(
            napis(
                "To przygotuje zgłoszenie do Katalogu Allegro. "
                "Wysłanie wymaga późniejszego potwierdzenia.",
                "opisKategorii",
            )
        )
        header.addLayout(copy, 1)
        step = odznaka("package", "Krok 1 z 1", "Wybór kategorii")
        header.addWidget(step)
        root.addLayout(header)
        host = QWidget()
        host.setObjectName("trescKategorii")
        host.setMinimumWidth(0)
        self.obszar = host
        cards = QVBoxLayout(host)
        cards.setContentsMargins(0, 0, 0, 0)
        cards.setSpacing(8)
        self.fraza = QLineEdit(tytul)
        self.fraza.setClearButtonEnabled(True)
        for action in self.fraza.findChildren(QAction):
            action.setIcon(ikona_konfiguracji("x"))
        self.fraza.setAccessibleName("Nazwa produktu lub kategorii")
        self.fraza.setPlaceholderText("Wpisz nazwę produktu lub kategorii…")
        self.fraza.setMinimumWidth(0)
        self.szukaj = QPushButton("Znajdź kategorię")
        self.szukaj.setObjectName("primaryKategorii")
        self.szukaj.setIcon(ikona_konfiguracji("search", "#FFFFFF"))
        self.szukaj.setMinimumWidth(250)
        szukanie = QWidget()
        search_layout = QHBoxLayout(szukanie)
        search_layout.setContentsMargins(0, 0, 0, 0)
        search_layout.addWidget(self.szukaj)
        search_layout.addStretch(1)
        self.wybor = QComboBox()
        self.wybor.setAccessibleName("Kategoria nowego produktu Allegro")
        self.wybor.setMinimumWidth(0)
        self.wybor.setMinimumContentsLength(8)
        self.wybor.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.wybor.addItem("Wybierz kategorię z wyników…", "")
        self.karty = [
            KartaKategorii(
                "package",
                "Produkt",
                "Nazwa produktu, na podstawie której znajdziemy odpowiednie kategorie.",
                self.fraza,
            ),
            KartaKategorii(
                "search",
                "Znajdź kategorię",
                "Wyszukaj i wybierz odpowiednią kategorię Allegro dla tego produktu.",
                szukanie,
            ),
            KartaKategorii(
                "tags",
                "Wybierz kategorię",
                "Z listy wybierz najbardziej odpowiednią kategorię.",
                self.wybor,
            ),
        ]
        for card in self.karty:
            cards.addWidget(card)
        bulk = QFrame()
        bulk.setObjectName("kartaKategorii")
        bulk_layout = QHBoxLayout(bulk)
        bulk_layout.setContentsMargins(14, 10, 14, 10)
        bulk_layout.setSpacing(16)
        self.razem = QCheckBox()
        self.razem.setAccessibleName(
            "Zastosuj kategorię do wszystkich pozycji bez produktu Allegro"
        )
        bulk_layout.addWidget(self.razem)
        bulk_copy = QVBoxLayout()
        bulk_copy.addWidget(
            napis(
                "Zastosuj kategorię do wszystkich pozycji bez produktu Allegro",
                "naglowekOpcjiKategorii",
            )
        )
        pomoc_zakresu = napis(
            "Obejmie także pozostałe pozycje paczki bez produktu Allegro, które można edytować.",
            "opisKategorii",
        )
        bulk_copy.addWidget(pomoc_zakresu)
        bulk_layout.addLayout(bulk_copy, 1)
        self.zakres = odznaka("layers", "Zaznaczenie", f"{liczba} pozycji")
        bulk_layout.addWidget(self.zakres)
        for label in bulk.findChildren(QLabel):
            label.setProperty("przelaczZakresKategorii", True)
            label.setCursor(Qt.CursorShape.PointingHandCursor)
            label.installEventFilter(self)
        cards.addWidget(bulk)
        alert = QFrame()
        alert.setObjectName("informacjaKategorii")
        alert_layout = QHBoxLayout(alert)
        alert_layout.setContentsMargins(14, 10, 14, 10)
        alert_layout.setSpacing(16)
        icon = QLabel()
        icon.setPixmap(ikona_konfiguracji("info").pixmap(28, 28))
        icon.setFixedWidth(36)
        alert_layout.addWidget(icon)
        alert_copy = QVBoxLayout()
        alert_copy.addWidget(napis("Informacja", "naglowekInformacjiKategorii"))
        self.info = napis(
            "Bez opcji zbiorczej wybór dotyczy jednej pozycji. "
            "Przy włączonym automacie przygotowanie dobierze kategorie Allegro "
            "osobno dla każdego produktu.",
            "opisKategorii",
        )
        self.info.setAccessibleName("Wynik wyszukiwania kategorii")
        alert_copy.addWidget(self.info)
        alert_layout.addLayout(alert_copy, 1)
        cards.addWidget(alert)
        root.addWidget(host)
        self.buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.ok = self.buttons.button(QDialogButtonBox.StandardButton.Ok)
        self.ok.setText("Wybierz kategorię")
        self.ok.setObjectName("primaryKategorii")
        self.ok.setIcon(ikona_konfiguracji("check", "#FFFFFF"))
        self.ok.setEnabled(False)
        self.anuluj = self.buttons.button(QDialogButtonBox.StandardButton.Cancel)
        self.anuluj.setText("Anuluj")
        self.anuluj.setIcon(ikona_konfiguracji("x"))
        # Zachowane sygnały QDialogButtonBox, ale akcje na przeciwnych końcach stopki.
        self.buttons.removeButton(self.anuluj)
        footer = QHBoxLayout()
        footer.addWidget(self.anuluj)
        footer.addStretch()
        footer.addWidget(self.buttons)
        root.addLayout(footer)
        self.anuluj.clicked.connect(self.reject)
        self.fraza.returnPressed.connect(self.szukaj.click)
        for button in (self.szukaj, self.ok, self.anuluj):
            button.setAutoDefault(False)
            button.setMinimumHeight(38)
        self._motyw()
        area = self.screen().availableGeometry()
        szerokosc = max(1, min(1260, area.width() - 48))
        dostepna_wysokosc = max(1, area.height() - 80)
        zwarty = szerokosc < 1000 or dostepna_wysokosc < 680
        step.setVisible(not zwarty)
        pomoc_zakresu.setVisible(not zwarty)
        for card in self.karty:
            card.ustaw_zwarty(zwarty)
        self.ensurePolished()
        self.setFixedWidth(szerokosc)
        root.activate()
        wysokosc = root.totalHeightForWidth(szerokosc)
        if wysokosc < 0:
            wysokosc = root.sizeHint().height()
        self.setFixedHeight(min(dostepna_wysokosc, max(wysokosc, 520)))
        self.fraza.setFocus()

    def _motyw(self) -> None:
        if self._styl_w_trakcie:
            return
        self._styl_w_trakcie = True
        try:
            dark = QApplication.palette().color(QPalette.ColorRole.Text).lightness() > 128
            bg, panel, card, line, text, muted, blue = (
                ("#07111F", "#101B2E", "#0F1B2D", "#223850", "#F8FAFC", "#94A3B8", "#60A5FA")
                if dark
                else ("#F2F6FC", "#FFFFFF", "#F7FAFF", "#D3DFED", "#172235", "#526580", "#1764BB")
            )
            style = f"""
QDialog#wyborKategoriiPremium,
QDialog#wyborKategoriiPremium QWidget#trescKategorii {{background:{bg};}}
QDialog#wyborKategoriiPremium QWidget {{font-family:'Inter Variable','Inter','Geist';}}
QDialog#wyborKategoriiPremium QLabel {{color:{text};font-size:14px;background:transparent;}}
QDialog#wyborKategoriiPremium QLabel#tytulKategorii {{font-size:20px;font-weight:600;}}
QDialog#wyborKategoriiPremium QLabel#opisKategorii {{color:{muted};font-size:12px;}}
QDialog#wyborKategoriiPremium QLabel#naglowekKartyKategorii,
QDialog#wyborKategoriiPremium QLabel#naglowekOpcjiKategorii {{font-size:14px;font-weight:600;}}
QDialog#wyborKategoriiPremium QFrame#odznakaKategorii {{
background:{card};border:1px solid {line};border-radius:12px;}}
QDialog#wyborKategoriiPremium QFrame#kartaKategorii {{
background:{panel};border:1px solid {line};border-radius:14px;}}
QDialog#wyborKategoriiPremium QLabel#ikonaKategorii {{
background:{card};border:1px solid {line};border-radius:12px;}}
QDialog#wyborKategoriiPremium QFrame#informacjaKategorii {{
background:{panel};border:1px solid #285FA3;border-radius:12px;}}
QDialog#wyborKategoriiPremium QLabel#naglowekInformacjiKategorii {{
color:{blue};font-size:14px;font-weight:600;}}
QDialog#wyborKategoriiPremium QScrollArea {{border:0;background:transparent;}}
QDialog#wyborKategoriiPremium QLineEdit,
QDialog#wyborKategoriiPremium QComboBox {{background:{card};border:1px solid {line};
border-radius:10px;padding:8px 10px;color:{text};font-size:14px;min-height:20px;}}
QDialog#wyborKategoriiPremium QLineEdit:focus,
QDialog#wyborKategoriiPremium QComboBox:focus {{border:2px solid #3B82F6;}}
QDialog#wyborKategoriiPremium QPushButton {{min-height:18px;padding:8px 18px;
background:{panel};color:{text};border:1px solid {line};border-radius:10px;font-size:14px;}}
QDialog#wyborKategoriiPremium QPushButton:hover {{border-color:{blue};}}
QDialog#wyborKategoriiPremium QPushButton:focus {{border:2px solid {blue};}}
QDialog#wyborKategoriiPremium QPushButton#primaryKategorii {{
background:#3B82F6;border:1px solid #60A5FA;color:white;font-weight:600;}}
QDialog#wyborKategoriiPremium QPushButton#primaryKategorii:hover {{background:#4F8EF7;}}
QDialog#wyborKategoriiPremium QPushButton#primaryKategorii:pressed {{background:#2563EB;}}
QDialog#wyborKategoriiPremium QPushButton:disabled {{background:{card};color:{muted};
border-color:{line};}}
QDialog#wyborKategoriiPremium QCheckBox {{spacing:0;background:transparent;}}
QDialog#wyborKategoriiPremium QCheckBox::indicator {{width:22px;height:22px;}}
"""
            if self.styleSheet() != style:
                self.setStyleSheet(style)
        finally:
            self._styl_w_trakcie = False

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        if (
            obj.property("przelaczZakresKategorii")
            and isinstance(event, QMouseEvent)
            and event.type() == QEvent.Type.MouseButtonRelease
            and event.button() == Qt.MouseButton.LeftButton
        ):
            self.razem.toggle()
            self.razem.setFocus()
            return True
        return super().eventFilter(obj, event)

    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange and hasattr(self, "_styl_w_trakcie"):
            QTimer.singleShot(0, self, self._motyw)
