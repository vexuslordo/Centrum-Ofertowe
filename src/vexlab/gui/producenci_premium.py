"""Karty rejestru i inspector; wyłącznie prezentacja istniejących danych."""

from collections.abc import Callable
from datetime import datetime

from PySide6.QtCore import QModelIndex, QPersistentModelIndex, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPaintEvent, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.design_system import ikona
from vexlab.gui.pola_zamowienia import flaga_kraju
from vexlab.gui.premium import font_danych
from vexlab.przypadki_uzycia.producenci import ProducentDTO

NAZWY_KRAJOW = {
    "PL": "Polska",
    "GB": "Wielka Brytania",
    "FR": "Francja",
    "DE": "Niemcy",
    "US": "Stany Zjednoczone",
    "IT": "Włochy",
    "ES": "Hiszpania",
    "CZ": "Czechy",
    "SK": "Słowacja",
    "NL": "Holandia",
    "BE": "Belgia",
    "AT": "Austria",
    "CH": "Szwajcaria",
    "SE": "Szwecja",
    "NO": "Norwegia",
    "DK": "Dania",
    "FI": "Finlandia",
    "IE": "Irlandia",
    "JP": "Japonia",
    "CN": "Chiny",
    "TW": "Tajwan",
    "AU": "Australia",
    "CA": "Kanada",
    "PT": "Portugalia",
}


def nazwa_kraju(code: str) -> str:
    return NAZWY_KRAJOW.get(code, code) or "—"


def data_producenta(value: str) -> str:
    return datetime.fromisoformat(value).astimezone().strftime("%d.%m.%Y, %H:%M") if value else "—"


class KartaProducenta(QStyledItemDelegate):
    def __init__(self, parent: QWidget, dane: Callable[[int], tuple[ProducentDTO, int | None]]):
        super().__init__(parent)
        self.dane = dane
        self._loga: dict[tuple[str, int], QPixmap] = {}

    def sizeHint(
        self, option: QStyleOptionViewItem, index: QModelIndex | QPersistentModelIndex
    ) -> QSize:
        return QSize(400, 126)

    def paint(
        self,
        painter: QPainter,
        option: QStyleOptionViewItem,
        index: QModelIndex | QPersistentModelIndex,
    ) -> None:
        p, liczba = self.dane(index.row())
        dark = QApplication.palette().color(option.palette.ColorRole.Window).lightness() < 128
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        hover = bool(option.state & QStyle.StateFlag.State_MouseOver)
        r = QRectF(option.rect).adjusted(2, 4, -4, -6)
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(option.rect)
        gradient = QLinearGradient(r.topLeft(), r.bottomRight())
        gradient.setColorAt(0, QColor("#16253D" if dark else "#FFFFFF"))
        gradient.setColorAt(
            1, QColor("#192F50" if selected and dark else "#101B2E" if dark else "#EDF4FF")
        )
        painter.setBrush(gradient)
        painter.setPen(
            QPen(
                QColor(
                    "#3B82F6"
                    if selected
                    else "#365478"
                    if hover and dark
                    else "#24334B"
                    if dark
                    else "#CDDBEE"
                ),
                1.5 if selected else 0.8,
            )
        )
        painter.drawRoundedRect(r, 16, 16)
        tile = QRectF(r.left() + 16, r.top() + 23, 64, 64)
        painter.setBrush(QColor("#0B1526" if dark else "#DFEAFE"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(tile, 14, 14)
        font = QFont(option.font)
        font.setPixelSize(22)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor("#78AAFF" if dark else "#2563EB"))
        key = (str(p.id), p.wersja)
        if p.logo and key not in self._loga:
            if len(self._loga) >= 64:
                self._loga.clear()
            loaded = QPixmap()
            loaded.loadFromData(p.logo, "PNG")
            self._loga[key] = loaded
        obraz = self._loga.get(key)
        if obraz is not None and not obraz.isNull():
            pix = obraz.scaled(
                112,
                112,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            painter.drawPixmap(
                QRectF(
                    tile.center().x() - pix.width() / 4,
                    tile.center().y() - pix.height() / 4,
                    pix.width() / 2,
                    pix.height() / 2,
                ),
                pix,
                QRectF(pix.rect()),
            )
        else:
            painter.drawText(tile, Qt.AlignmentFlag.AlignCenter, p.nazwa[:2].upper())
        x = r.left() + 98
        font.setPixelSize(17)
        painter.setFont(font)
        painter.setPen(option.palette.color(option.palette.ColorRole.Text))
        name_rect = QRectF(x, r.top() + 20, max(40, r.width() - 230), 27)
        name = painter.fontMetrics().elidedText(
            p.nazwa, Qt.TextElideMode.ElideRight, int(name_rect.width())
        )
        painter.drawText(name_rect, Qt.AlignmentFlag.AlignVCenter, name)
        font.setPixelSize(12)
        font.setBold(False)
        painter.setFont(font)
        painter.setPen(QColor("#94A3B8" if dark else "#52677D"))
        painter.drawText(
            QRectF(x, r.top() + 52, r.width() - 110, 22),
            "Powiązane produkty: " + (str(liczba) if liczba is not None else "—"),
        )
        painter.drawText(
            QRectF(x, r.top() + 77, r.width() - 110, 20),
            painter.fontMetrics().elidedText(
                nazwa_kraju(p.kraj) + " · " + data_producenta(p.aktualizacja_utc)
                if p.kraj or p.aktualizacja_utc
                else "Lokalny rejestr · wersja " + str(p.wersja),
                Qt.TextElideMode.ElideRight,
                int(r.width() - 110),
            ),
        )
        badge = QRectF(r.right() - 122, r.top() + 22, 104, 28)
        painter.setBrush(
            QColor(
                "#12382D"
                if dark and p.aktywny
                else "#E0F5E9"
                if p.aktywny
                else "#263248"
                if dark
                else "#E9EDF4"
            )
        )
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(badge, 14, 14)
        painter.setPen(
            QColor(
                "#22C55E"
                if p.aktywny and dark
                else "#15803D"
                if p.aktywny
                else "#94A3B8"
                if dark
                else "#52677D"
            )
        )
        painter.drawText(
            badge, Qt.AlignmentFlag.AlignCenter, "● Aktywny" if p.aktywny else "Nieaktywny"
        )
        painter.restore()


class RamkaInspectora(QFrame):
    def paintEvent(self, event: QPaintEvent) -> None:
        super().paintEvent(event)
        dark = QApplication.palette().color(self.palette().ColorRole.Window).lightness() < 128
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        gradient = QLinearGradient(rect.topLeft(), rect.bottomRight())
        gradient.setColorAt(0, QColor("#16263D" if dark else "#FFFFFF"))
        gradient.setColorAt(1, QColor("#0C1625" if dark else "#EEF4FD"))
        painter.setBrush(gradient)
        painter.setPen(QPen(QColor("#23354D" if dark else "#D3DFEE"), 1))
        painter.drawRoundedRect(rect, 12, 12)
        painter.end()


class InspectorProducenta(QFrame):
    produkty = Signal(str)
    edycja = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("trescInspectoraProducenta")
        self.producent: ProducentDTO | None = None
        box = QVBoxLayout(self)
        box.setContentsMargins(14, 6, 14, 8)
        box.setSpacing(10)
        self.naglowek = QWidget()
        top = QHBoxLayout(self.naglowek)
        top.setContentsMargins(14, 12, 14, 0)
        title = QLabel("Szczegóły producenta")
        title.setObjectName("tytul")
        top.addWidget(title, 1)
        self.edytuj = QPushButton("Edytuj")
        self.edytuj.setIcon(ikona("edytuj"))
        self.edytuj.clicked.connect(self.edycja.emit)
        self.edytuj.setFixedHeight(28)
        top.addWidget(self.edytuj)
        box.addWidget(self.naglowek)
        head = QHBoxLayout()
        head.setSpacing(12)
        self.logo = QLabel("—")
        self.logo.setTextFormat(Qt.TextFormat.PlainText)
        self.logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.logo.setObjectName("logoInspectoraProducenta")
        self.logo.setFixedSize(72, 54)
        head.addWidget(self.logo)
        names = QVBoxLayout()
        names.setSpacing(4)
        line = QHBoxLayout()
        line.setSpacing(8)
        self.nazwa = QLabel("Wybierz producenta")
        self.nazwa.setTextFormat(Qt.TextFormat.PlainText)
        self.nazwa.setObjectName("nazwaInspectoraProducenta")
        self.nazwa.setMinimumWidth(0)
        self.nazwa.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        self.nazwa.setMaximumWidth(130)
        self.aktywny = QLabel()
        self.aktywny.setObjectName("statusInspectoraProducenta")
        line.addWidget(self.nazwa)
        line.addWidget(self.aktywny)
        line.addStretch(1)
        names.addLayout(line)
        subtitle = QLabel("Lokalny rejestr producentów")
        subtitle.setObjectName("opis")
        names.addWidget(subtitle)
        head.addLayout(names, 1)
        box.addLayout(head)
        grid = QGridLayout()
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(4)
        grid.setColumnStretch(2, 1)
        self.pola: dict[str, QLabel] = {}
        for row, (key, name, symbol) in enumerate(
            (
                ("Kraj", "Kraj", "globus"),
                ("Powiązane produkty", "Produkty", "produkt"),
                ("Dokumenty GPSR", "Dokumenty GPSR", "plik"),
                ("Ostatnia aktualizacja", "Ostatnia aktualizacja", "kalendarz"),
                ("Identyfikator", "Identyfikator", "oferta"),
            )
        ):
            icon = QLabel()
            icon.setPixmap(ikona(symbol, "#8DA9CC").pixmap(14, 14))
            icon.setFixedWidth(18)
            grid.addWidget(icon, row, 0)
            label = QLabel(name)
            label.setObjectName("opis")
            grid.addWidget(label, row, 1)
            value = QLabel("—")
            value.setTextFormat(Qt.TextFormat.PlainText)
            value.setMinimumWidth(0)
            value.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
            value.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            value.setToolTip("Dane nie są przechowywane w obecnym rejestrze.")
            if key in {"Powiązane produkty", "Dokumenty GPSR", "Identyfikator"}:
                value.setFont(font_danych(value.font()))
            self.pola[key] = value
            if key == "Kraj":
                country = QWidget()
                country_row = QHBoxLayout(country)
                country_row.setContentsMargins(0, 0, 0, 0)
                country_row.setSpacing(6)
                self.flaga = QLabel()
                self.flaga.setFixedSize(24, 16)
                self.flaga.setAlignment(Qt.AlignmentFlag.AlignCenter)
                country_row.addWidget(self.flaga)
                country_row.addWidget(value, 1)
                grid.addWidget(country, row, 2)
            else:
                grid.addWidget(value, row, 2)
        self.kopiuj = QToolButton()
        self.kopiuj.setIcon(ikona("kopiuj", "#8DA9CC"))
        self.kopiuj.setAccessibleName("Kopiuj identyfikator producenta")
        self.kopiuj.setToolTip("Kopiuj pełny identyfikator")
        self.kopiuj.setFixedSize(24, 24)
        self.kopiuj.setIconSize(QSize(14, 14))
        self.kopiuj.setStyleSheet(
            "QToolButton{padding:0;border:1px solid transparent;background:transparent;}"
            "QToolButton:focus{border-color:#3B82F6;border-radius:4px;}"
        )
        self.kopiuj.clicked.connect(self._kopiuj)
        grid.addWidget(self.kopiuj, 4, 3)
        box.addLayout(grid)
        self._separator(box)
        contact = QVBoxLayout()
        contact.setSpacing(6)
        title = QLabel("Dane kontaktowe")
        title.setObjectName("tytul")
        contact_title = QHBoxLayout()
        contact_icon = QLabel()
        contact_icon.setPixmap(ikona("poczta", "#8DA9CC").pixmap(14, 14))
        contact_title.addWidget(contact_icon)
        contact_title.addWidget(title, 1)
        contact.addLayout(contact_title)
        self.kontakty: dict[str, QWidget] = {}
        contacts_grid = QGridLayout()
        contacts_grid.setHorizontalSpacing(12)
        contacts_grid.setVerticalSpacing(4)
        contacts_grid.setColumnStretch(0, 1)
        contacts_grid.setColumnStretch(1, 1)
        for key, symbol in (("E-mail", "poczta"), ("Telefon", "telefon"), ("Strona WWW", "globus")):
            container = QWidget()
            contact_row = QHBoxLayout(container)
            contact_row.setContentsMargins(0, 0, 0, 0)
            icon = QLabel()
            icon.setPixmap(ikona(symbol, "#8DA9CC").pixmap(14, 14))
            icon.setFixedWidth(18)
            contact_row.addWidget(icon)
            value = QLabel()
            value.setObjectName("opis")
            value.setTextFormat(Qt.TextFormat.PlainText)
            value.setMinimumWidth(0)
            value.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
            value.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            self.pola[key] = value
            contact_row.addWidget(value, 1)
            self.kontakty[key] = container
            if key == "Strona WWW":
                contacts_grid.addWidget(container, 1, 0, 1, 2)
            else:
                contacts_grid.addWidget(container, 0, 0 if key == "E-mail" else 1)
        contact.addLayout(contacts_grid)
        self.brak_kontaktu = QLabel("Nie podano danych kontaktowych")
        self.brak_kontaktu.setObjectName("opis")
        contact.addWidget(self.brak_kontaktu)
        box.addLayout(contact)
        self._separator(box)
        gpsr = QHBoxLayout()
        icon = QLabel()
        icon.setPixmap(ikona("plik", "#8DA9CC").pixmap(16, 16))
        gpsr.addWidget(icon)
        gpsr.addWidget(QLabel("GPSR"))
        badge = QLabel("Nie oceniono")
        self.status_gpsr = badge
        badge.setObjectName("statusGPSRProducenta")
        badge.setToolTip("Pliki producenta nie stanowią automatycznej oceny zgodności GPSR.")
        gpsr.addWidget(badge)
        gpsr.addStretch(1)
        box.addLayout(gpsr)
        box.addStretch(1)
        self.pokaz = QPushButton("Pokaż produkty →")
        self.pokaz.setObjectName("primary")
        self.pokaz.clicked.connect(self._produkty)
        self.dokumenty = QPushButton("Dokumenty GPSR")
        self.dokumenty.setIcon(ikona("plik"))
        self.dokumenty.setEnabled(False)
        self.dokumenty.setToolTip("Dokumenty GPSR nie są jeszcze obsługiwane przez rejestr.")
        self.usun = QPushButton("Usuń")
        self.usun.setIcon(ikona("usun", "#EF4444"))
        self.usun.setObjectName("usunProducenta")
        self.usun.setEnabled(False)
        self.usun.setToolTip("Usuwanie producentów nie jest obsługiwane. Dezaktywuj w Edytuj.")
        box.addWidget(self.pokaz)
        box.addWidget(self.dokumenty)
        box.addWidget(self.usun)
        self.ustaw(None, None)

    @staticmethod
    def _separator(box: QVBoxLayout) -> None:
        line = QFrame()
        line.setObjectName("separatorInspectoraProducenta")
        line.setFixedHeight(1)
        box.addWidget(line)

    def ustaw_dokumenty(self, liczba: int | None, dostepne: bool) -> None:
        self.dokumenty.setEnabled(dostepne and self.producent is not None)
        self.dokumenty.setToolTip(
            "Lokalna biblioteka plików. Nie potwierdza zgodności GPSR."
            if dostepne
            else "Biblioteka dokumentów nie jest podłączona."
        )
        self.pola["Dokumenty GPSR"].setText(str(liczba) if dostepne and liczba is not None else "—")
        self.pola["Dokumenty GPSR"].setToolTip(
            "Liczba zapisanych aktywnych plików, bez oceny kompletności."
        )
        self.status_gpsr.setText(
            "Biblioteka niedostępna"
            if dostepne and liczba is None
            else "Pliki zapisane · nie oceniono"
            if dostepne and liczba
            else "Nie oceniono"
        )

    def _produkty(self) -> None:
        if self.producent:
            self.produkty.emit(str(self.producent.id))

    def _kopiuj(self) -> None:
        if self.producent:
            QApplication.clipboard().setText(str(self.producent.id))

    def ustaw(self, p: ProducentDTO | None, liczba: int | None) -> None:
        self.producent = p
        name = p.nazwa if p else "Wybierz producenta"
        self.nazwa.setText(name)
        self.nazwa.setToolTip(name)
        font = QFont(self.logo.font())
        font.setPixelSize(10)
        font.setBold(True)
        self.logo.setFont(font)
        self.logo.setText(
            self.logo.fontMetrics().elidedText(name.upper(), Qt.TextElideMode.ElideRight, 62)
            if p
            else "—"
        )
        self.logo.setToolTip(name)
        self.logo.setAccessibleName("Logo producenta: " + name)
        self.aktywny.setText(("● Aktywny" if p.aktywny else "○ Nieaktywny") if p else "—")
        self.aktywny.setStyleSheet(
            "background:#12382D;color:#42D990;border-radius:9px;padding:3px 7px;font-size:10px;"
            if p and p.aktywny
            else "background:#263248;color:#BDC9DA;border-radius:9px;"
            "padding:3px 7px;font-size:10px;"
        )
        self.pola["Powiązane produkty"].setText(str(liczba) if p and liczba is not None else "—")
        self.pola["Powiązane produkty"].setToolTip("Rzeczywiste przypisania w lokalnym katalogu.")
        self.pola["Kraj"].setText(nazwa_kraju(p.kraj) if p else "—")
        self.pola["Kraj"].setToolTip(p.kraj if p and p.kraj else "Nie podano kraju.")
        self.flaga.setVisible(bool(p and p.kraj))
        self.flaga.setPixmap(flaga_kraju(p.kraj, 24, 16) if p and p.kraj else QPixmap())
        self.flaga.setAccessibleName("Flaga: " + nazwa_kraju(p.kraj) if p and p.kraj else "")
        self.flaga.setToolTip(nazwa_kraju(p.kraj) if p and p.kraj else "")
        self.pola["Ostatnia aktualizacja"].setText(
            data_producenta(p.aktualizacja_utc) if p else "—"
        )
        self.pola["Ostatnia aktualizacja"].setToolTip(
            p.aktualizacja_utc + " · wyświetlono czas lokalny"
            if p and p.aktualizacja_utc
            else "Brak zarejestrowanej daty. Pojawi się po zapisaniu producenta."
        )
        values = {
            "E-mail": p.email if p else "",
            "Telefon": p.telefon if p else "",
            "Strona WWW": p.strona_www if p else "",
        }
        for key, value in values.items():
            self.pola[key].setText(value)
            self.pola[key].setToolTip(value)
            self.kontakty[key].setVisible(bool(value))
        self.brak_kontaktu.setVisible(not any(values.values()))
        if p and p.logo:
            pix = QPixmap()
            if pix.loadFromData(p.logo, "PNG"):
                self.logo.clear()
                pix = pix.scaled(
                    128,
                    92,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                pix.setDevicePixelRatio(2)
                self.logo.setPixmap(pix)
        ident = str(p.id) if p else "—"
        self.pola["Identyfikator"].setText(ident[:22] + "…" if p else "—")
        self.pola["Identyfikator"].setToolTip(ident + (f" · wersja {p.wersja}" if p else ""))
        self.pola["Identyfikator"].setAccessibleDescription(ident)
        self.ustaw_dokumenty(0, False)
        for button in (self.edytuj, self.pokaz, self.kopiuj):
            button.setEnabled(p is not None)
