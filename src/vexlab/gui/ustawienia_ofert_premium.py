"""Wspólna prezentacja ustawień paczki; bez reguł i wywołań integracji."""

from pathlib import Path

from PySide6.QtCore import QEvent, Qt, QTimer
from PySide6.QtGui import QFontDatabase, QResizeEvent
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.design_system import ciemny_motyw_aplikacji
from vexlab.gui.uklad_konfiguracji_sprzedazy import ikona_konfiguracji, karta, napis


class WidokUstawienOfert(QWidget):
    """Nagłówek, nawigacja do kart i stała stopka wspólne z kreatorem GPSR."""

    def __init__(
        self,
        dialog: QDialog,
        tytul: str,
        opis: str,
        zakres: str,
        *,
        wysokosc: int = 860,
        panel_boczny: bool = True,
        proporcje: tuple[int, int] = (1, 1),
    ) -> None:
        super().__init__(dialog)
        self.setObjectName("ustawieniaOfertPremium")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._styl_w_trakcie = False
        self._panel_boczny, self._proporcje = panel_boczny, proporcje
        self._sekcje: list[QWidget] = []
        if "Inter Variable" not in QFontDatabase.families():
            QFontDatabase.addApplicationFont(
                str(Path(__file__).with_name("zasoby") / "fonty/inter/InterVariable.ttf")
            )
        root = QVBoxLayout(dialog)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(self)
        self.glowny = QVBoxLayout(self)
        self.glowny.setContentsMargins(20, 18, 20, 18)
        self.glowny.setSpacing(14)
        self.glowny.addWidget(napis("VexLab · Konfiguracja ofert", "opisUstawien"))
        header = QHBoxLayout()
        copy = QVBoxLayout()
        copy.setSpacing(6)
        copy.addWidget(napis(tytul, "tytulUstawien"))
        copy.addWidget(napis(opis, "opisUstawien"))
        header.addLayout(copy, 1)
        badge = napis(zakres, "zakresUstawien")
        badge.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        header.addWidget(badge)
        self.glowny.addLayout(header)
        workspace = QHBoxLayout()
        workspace.setSpacing(14)
        self.panel, self.nawigacja = karta()
        self.panel.setObjectName("panelUstawien")
        self.panel.setFixedWidth(220)
        self.nawigacja.addWidget(napis("W tej sekcji uzupełnisz:", "opisUstawien"))
        self.nawigacja.addStretch(1)
        workspace.addWidget(self.panel)
        self.obszar = QScrollArea()
        self.obszar.setWidgetResizable(True)
        self.obszar.setFrameShape(QFrame.Shape.NoFrame)
        self.obszar.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        host = QWidget()
        host.setMinimumWidth(0)
        self.tresc = QGridLayout(host)
        self.tresc.setContentsMargins(0, 0, 4, 0)
        self.tresc.setSpacing(12)
        self.tresc.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.obszar.setWidget(host)
        workspace.addWidget(self.obszar, 1)
        self.glowny.addLayout(workspace, 1)
        dialog.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        screen = dialog.screen().availableGeometry()
        dialog.resize(min(1380, screen.width() - 40), min(wysokosc, screen.height() - 48))
        self._motyw()
        app = QApplication.instance()
        if isinstance(app, QApplication):
            app.paletteChanged.connect(self._motyw)

    def sekcja(self, tytul: str, symbol: str = "layers") -> QVBoxLayout:
        frame, box = karta(tytul)
        box.setAlignment(Qt.AlignmentFlag.AlignTop)
        self._sekcje.append(frame)
        self._uloz()
        button = QPushButton(tytul)
        button.setObjectName("nawigacjaUstawien")
        button.setIcon(ikona_konfiguracji(symbol))
        button.setAccessibleName("Przejdź do sekcji: " + tytul)
        button.clicked.connect(lambda: self.obszar.ensureWidgetVisible(frame, 0, 8))
        self.nawigacja.insertWidget(self.nawigacja.count() - 1, button)
        return box

    def stopka(self, buttons: QDialogButtonBox) -> None:
        buttons.setObjectName("stopkaUstawien")
        for role in (
            QDialogButtonBox.StandardButton.Apply,
            QDialogButtonBox.StandardButton.Save,
            QDialogButtonBox.StandardButton.Ok,
        ):
            button = buttons.button(role)
            if button is not None:
                button.setObjectName("primaryUstawien")
        for action in buttons.buttons():
            if isinstance(action, QPushButton):
                action.setAutoDefault(False)
        self.glowny.addWidget(buttons)

    @staticmethod
    def formularz(form: QFormLayout) -> None:
        form.setSpacing(12)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._uloz()

    def _uloz(self) -> None:
        self.panel.setVisible(self._panel_boczny and self.width() >= 1180 and self.height() >= 740)
        cols = 2 if self.width() >= 1000 else 1
        for i, frame in enumerate(self._sekcje):
            self.tresc.addWidget(frame, i // cols, i % cols)
        self.tresc.setColumnStretch(0, self._proporcje[0])
        self.tresc.setColumnStretch(1, self._proporcje[1] if cols == 2 else 0)
        for frame in self._sekcje:
            layout = frame.layout()
            if layout is not None:
                compact = self.height() < 740
                layout.setContentsMargins(14, 12 if compact else 18, 14, 12 if compact else 18)
                layout.setSpacing(8 if compact else 12)
        compact = self.height() < 740
        self.glowny.setContentsMargins(
            16 if compact else 20,
            12 if compact else 18,
            16 if compact else 20,
            12 if compact else 18,
        )
        self.glowny.setSpacing(10 if compact else 14)
        for form in self.findChildren(QFormLayout):
            form.setSpacing(6 if compact else 12)
        if self.property("compact") != compact:
            self.setProperty("compact", compact)
            self._motyw()
        self.tresc.activate()

    def _motyw(self) -> None:
        if self._styl_w_trakcie:
            return
        self._styl_w_trakcie = True
        try:
            dark = ciemny_motyw_aplikacji()
            bg, card, field, text, muted, line = (
                ("#07111F", "#101B2E", "#0C1728", "#F8FAFC", "#94A3B8", "#26364D")
                if dark
                else ("#F3F6FB", "#FFFFFF", "#F8FAFC", "#14243A", "#52657C", "#D5DFEC")
            )
            padding = 6 if self.property("compact") else 9
            css = f"""
QWidget#ustawieniaOfertPremium {{background:{bg};color:{text};font-family:'Inter Variable';}}
QWidget#ustawieniaOfertPremium QLabel {{color:{text};background:transparent;font-size:13px;}}
QWidget#ustawieniaOfertPremium QLabel#tytulUstawien {{font-size:24px;font-weight:600;}}
QWidget#ustawieniaOfertPremium QLabel#opisUstawien {{color:{muted};font-size:12px;}}
QWidget#ustawieniaOfertPremium QLabel#zakresUstawien {{
color:#60A5FA;border:1px solid {line};border-radius:10px;padding:12px 18px;}}
QWidget#ustawieniaOfertPremium QLabel#tytulKartyKonfiguracji {{font-size:16px;font-weight:600;}}
QWidget#ustawieniaOfertPremium QFrame#kartaKonfiguracji,
QWidget#ustawieniaOfertPremium QFrame#panelUstawien {{
background:{card};border:1px solid {line};border-radius:14px;}}
QWidget#ustawieniaOfertPremium QScrollArea,
QWidget#ustawieniaOfertPremium QScrollArea > QWidget > QWidget {{background:{bg};}}
QWidget#ustawieniaOfertPremium QLineEdit,
QWidget#ustawieniaOfertPremium QComboBox,
QWidget#ustawieniaOfertPremium QAbstractSpinBox {{
background:{field};color:{text};border:1px solid {line};border-radius:10px;
font-family:'Inter Variable';
min-height:20px;padding:{padding}px 12px;selection-background-color:#2563EB;}}
QWidget#ustawieniaOfertPremium QLineEdit:focus,
QWidget#ustawieniaOfertPremium QComboBox:focus,
QWidget#ustawieniaOfertPremium QAbstractSpinBox:focus {{border-color:#3B82F6;}}
QWidget#ustawieniaOfertPremium QPushButton {{
background:{field};color:{text};border:1px solid {line};border-radius:10px;
font-family:'Inter Variable';
min-height:20px;padding:10px 14px;}}
QWidget#ustawieniaOfertPremium QPushButton:hover,
QWidget#ustawieniaOfertPremium QPushButton:focus {{border-color:#3B82F6;}}
QWidget#ustawieniaOfertPremium QPushButton#nawigacjaUstawien {{text-align:left;}}
QWidget#ustawieniaOfertPremium QPushButton#primaryUstawien {{
background:#2563EB;border-color:#3B82F6;color:white;font-weight:600;padding:12px 22px;}}
QWidget#ustawieniaOfertPremium QPushButton#primaryUstawien:hover {{background:#347CF2;}}
QWidget#ustawieniaOfertPremium QPushButton:disabled {{color:{muted};background:{card};}}
QWidget#ustawieniaOfertPremium QPushButton#primaryUstawien:disabled {{
 color:{muted};background:{card};border:1px solid {line};}}
QWidget#ustawieniaOfertPremium QCheckBox {{color:{text};spacing:10px;padding:4px 0;}}
QWidget#ustawieniaOfertPremium QTableWidget {{
background:{field};color:{text};border:0;gridline-color:{line};selection-background-color:#183760;}}
QWidget#ustawieniaOfertPremium QTableWidget QComboBox {{padding:5px 10px;min-height:18px;}}
QWidget#ustawieniaOfertPremium QHeaderView::section {{
background:{card};color:{muted};border:0;padding:10px;text-align:left;}}
"""
            if css != self.styleSheet():
                self.setStyleSheet(css)
        finally:
            self._styl_w_trakcie = False

    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange and hasattr(self, "panel"):
            QTimer.singleShot(0, self, self._motyw)
