"""Zwijany kontekst zamówienia; bez nowych odczytów, historii i zapisów."""

from PySide6.QtCore import (
    Property,
    QEasingCurve,
    QEvent,
    QParallelAnimationGroup,
    QPointF,
    QPropertyAnimation,
    Qt,
    QTimer,
    QVariantAnimation,
    Signal,
)
from PySide6.QtGui import QPainter, QPalette, QResizeEvent, QTransform
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsEffect,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.prezentacja_wiadomosci import data_wiadomosci
from vexlab.gui.statusy_zamowien import PLATNOSC, REALIZACJA, ZAKUP, etykieta, stan_platnosci
from vexlab.gui.uklad_konfiguracji_sprzedazy import ikona_konfiguracji
from vexlab.przypadki_uzycia.zamowienia_allegro import ZamowienieAllegro


class EfektRozwiniecia(QGraphicsEffect):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self._poziom = 1.0

    def pobierz(self) -> float:
        return self._poziom

    def ustaw(self, value: float) -> None:
        self._poziom = value
        self.update()

    poziom = Property(float, pobierz, ustaw)

    def draw(self, painter: QPainter) -> None:
        painter.save()
        painter.setOpacity(self._poziom)
        painter.translate(0, -8 * (1 - self._poziom))
        self.drawSource(painter)
        painter.restore()


class ZamowienieRozmowy(QFrame):
    odswiezanie_zadane = Signal()
    pelny_podglad_zadany = Signal()
    odlaczenie_zadane = Signal()
    dane_zmienione = Signal(object)
    komunikat_zmieniony = Signal(str)

    def __init__(self, *, pelna_wysokosc: bool = False) -> None:
        super().__init__()
        self._pelna_wysokosc = pelna_wysokosc
        self.setObjectName("kartaZamowieniaRozmowy")
        self.setAccessibleName("Powiązane zamówienie — kontekst rozmowy")
        self.setMinimumWidth(0)
        self.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Expanding if pelna_wysokosc else QSizePolicy.Policy.Maximum,
        )
        self._kod = self._platnosc_kod = self._ident = ""
        self._motyw_w_trakcie = False
        self._uklad: tuple[int, int] | None = None
        self.style_hints = QApplication.styleHints()
        self.accessibility = self.style_hints.accessibility()
        self._box = QVBoxLayout(self)
        self._box.setContentsMargins(12, 10, 12, 10)
        self._box.setSpacing(8)
        self.rozwin = QPushButton()
        self.rozwin.setObjectName("naglowekZamowieniaRozmowy")
        self.rozwin.setCheckable(True)
        self.rozwin.setCursor(Qt.CursorShape.PointingHandCursor)
        self.rozwin.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.rozwin.setMinimumHeight(28)
        header = QHBoxLayout(self.rozwin)
        header.setContentsMargins(2, 0, 2, 0)
        icon = QLabel()
        icon.setPixmap(ikona_konfiguracji("package").pixmap(20, 20))
        icon.setFixedWidth(26)
        self.numer = self._napis("", True)
        self.numer.setObjectName("numerKontekstuZamowienia")
        self.numer.setWordWrap(False)
        self.chevron = QLabel()
        self.chevron.setFixedSize(20, 20)
        for label in (icon, self.numer, self.chevron):
            label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        header.addWidget(icon)
        header.addWidget(self.numer, 1)
        header.addWidget(self.chevron)
        self._box.addWidget(self.rozwin)
        self.komunikat = self._napis("")
        self.komunikat.setObjectName("opisKontekstuZamowienia")
        self._box.addWidget(self.komunikat)
        self.ponow = QPushButton("Ponów odczyt zamówienia")
        self.ponow.setAutoDefault(False)
        self.ponow.clicked.connect(self.odswiezanie_zadane.emit)
        self._box.addWidget(self.ponow)
        self.skrot = QWidget()
        self.skrot_box = QGridLayout(self.skrot)
        self.skrot_box.setContentsMargins(0, 0, 0, 0)
        self.skrot_box.setSpacing(8)
        self.platnosc = self._napis("")
        self.platnosc.setObjectName("platnoscKontekstuZamowienia")
        self.status = self._napis("")
        self.status.setObjectName("realizacjaKontekstuZamowienia")
        self.kwota = self._napis("", True)
        self.liczba = self._napis("")
        paid_badge, self.ikona_platnosci = self._odznaka(self.platnosc, "circle")
        status_badge, self.ikona_realizacji = self._odznaka(self.status, "truck")
        self._skroty = (paid_badge, status_badge, self.kwota, self.liczba)
        self._box.addWidget(self.skrot)
        self.dane = QFrame()
        self.dane.setMinimumHeight(0)
        self.dane.setMaximumHeight(0)
        self.dane.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Expanding if pelna_wysokosc else QSizePolicy.Policy.Maximum,
        )
        detail = QVBoxLayout(self.dane)
        detail.setContentsMargins(0, 4, 0, 0)
        self.obszar = QScrollArea()
        self.obszar.setMinimumHeight(0)
        self.obszar.setWidgetResizable(True)
        self.obszar.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.tresc = QWidget()
        self.tresc.setObjectName("trescKontekstuZamowienia")
        self.tresc.setMinimumWidth(0)
        body = QVBoxLayout(self.tresc)
        body.setContentsMargins(0, 0, 8, 0)
        body.setSpacing(10)
        self.klient = self._napis("")
        self.data = self._napis("")
        self.dostawa = self._napis("")
        self.zakup = self._napis("")
        meta_host = QWidget()
        self.metadata = QGridLayout(meta_host)
        self.metadata.setContentsMargins(0, 0, 0, 0)
        self.metadata.setSpacing(8)
        self._metadane = (self.klient, self.data, self.dostawa, self.zakup)
        for label in self._metadane:
            label.setObjectName("opisKontekstuZamowienia")
        body.addWidget(meta_host)
        self.etapy = QFrame()
        stages = QVBoxLayout(self.etapy)
        stages.setContentsMargins(0, 2, 0, 4)
        self.postep = QProgressBar()
        self.postep.setRange(0, 4)
        self.postep.setTextVisible(False)
        self.postep.setFixedHeight(5)
        stages.addWidget(self.postep)
        row = QHBoxLayout()
        self.kroki: list[QLabel] = []
        for name in ("Złożone", "Opłacone", "W realizacji", "Wysłane", "Odebrane"):
            label = self._napis(name)
            label.setObjectName("etapKontekstuZamowienia")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            row.addWidget(label, 1)
            self.kroki.append(label)
        stages.addLayout(row)
        body.addWidget(self.etapy)
        self.tytul_produktow = self._napis("Produkty", True)
        body.addWidget(self.tytul_produktow)
        self.lista_produktow = QVBoxLayout()
        self.lista_produktow.setSpacing(8)
        body.addLayout(self.lista_produktow)
        self.produkty = self._napis("")
        self.produkty.hide()  # Tekstowy opis dostępności/testów; widoczne są karty pozycji.
        self.produkty.setParent(self)
        self.pozostale = self._napis("")
        self.pozostale.setObjectName("opisKontekstuZamowienia")
        body.addWidget(self.pozostale)
        actions = QHBoxLayout()
        self.pelny = QPushButton("Pełny podgląd")
        self.odswiez = QPushButton("Odśwież")
        self.odlacz = QPushButton("Odłącz zamówienie")
        for button, callback in (
            (self.pelny, self.pelny_podglad_zadany.emit),
            (self.odswiez, self.odswiezanie_zadane.emit),
            (self.odlacz, self.odlaczenie_zadane.emit),
        ):
            button.setAutoDefault(False)
            button.clicked.connect(callback)
            actions.addWidget(button)
        self.obszar.setWidget(self.tresc)
        detail.addWidget(self.obszar, 1)
        detail.addLayout(actions)
        self._box.addWidget(self.dane, 1 if pelna_wysokosc else 0)
        self.efekt = EfektRozwiniecia(self.dane)
        self.dane.setGraphicsEffect(self.efekt)
        self.animacja = QParallelAnimationGroup(self)
        self.wysokosc = QPropertyAnimation(self.dane, b"maximumHeight", self.animacja)
        self.przezroczystosc = QPropertyAnimation(self.efekt, b"poziom", self.animacja)
        curve = QEasingCurve(QEasingCurve.Type.BezierSpline)
        curve.addCubicBezierSegment(QPointF(0.22, 1), QPointF(0.36, 1), QPointF(1, 1))
        for animation in (self.wysokosc, self.przezroczystosc):
            animation.setDuration(280)
            animation.setEasingCurve(curve)
        self.obrot = QVariantAnimation(self.animacja)
        self.obrot.setStartValue(0.0)
        self.obrot.setEndValue(0.0)
        self.obrot.setDuration(250)
        self.obrot.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.obrot.valueChanged.connect(lambda value: self._strzalka(float(str(value))))
        self.animacja.finished.connect(self._koniec_animacji)
        self.rozwin.toggled.connect(self._rozwin)
        self.wyczysc()
        self._motyw()

    @staticmethod
    def _odznaka(label: QLabel, symbol: str) -> tuple[QFrame, QLabel]:
        frame = QFrame()
        frame.setObjectName("odznakaKontekstuZamowienia")
        frame.setMinimumWidth(0)
        frame.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        box = QHBoxLayout(frame)
        box.setContentsMargins(6, 0, 0, 0)
        box.setSpacing(0)
        icon = QLabel()
        icon.setFixedWidth(20)
        icon.setPixmap(ikona_konfiguracji(symbol).pixmap(18, 18))
        box.addWidget(icon)
        box.addWidget(label, 1)
        return frame, icon

    @staticmethod
    def _napis(text: str, bold: bool = False) -> QLabel:
        label = QLabel(text)
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setWordWrap(True)
        label.setMinimumWidth(0)
        label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        if bold:
            font = label.font()
            font.setBold(True)
            label.setFont(font)
        return label

    def _strzalka(self, angle: float) -> None:
        self._kat = angle
        pixmap = ikona_konfiguracji("chevron-down").pixmap(18, 18)
        self.chevron.setPixmap(
            pixmap.transformed(
                QTransform().rotate(angle), Qt.TransformationMode.SmoothTransformation
            ).scaled(
                18,
                18,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )

    def _wysokosc_szczegolow(self) -> int:
        parent = self.parentWidget()
        available = parent.height() if parent is not None else 700
        return max(140, min(320, round(available * 0.38)))

    def _rozwin(self, expanded: bool) -> None:
        self.animacja.stop()
        if self._pelna_wysokosc:
            self.dane.setMaximumHeight(16777215 if expanded else 0)
            self.dane.setVisible(expanded)
            self.efekt.setEnabled(False)
            self.efekt.ustaw(1.0 if expanded else 0.0)
            self._strzalka(180 if expanded else 0)
            self.rozwin.setAccessibleName(("Zwiń " if expanded else "Rozwiń ") + self.numer.text())
            return
        target = self._wysokosc_szczegolow() if expanded else 0
        self.rozwin.setAccessibleName(("Zwiń " if expanded else "Rozwiń ") + self.numer.text())
        app = QApplication.instance()
        reduced = bool(app and app.property("ograniczAnimacje"))
        if not reduced:
            reduced = self.accessibility.motionPreference() == Qt.MotionPreference.ReducedMotion
        if reduced or not self.isVisible():
            self.dane.setMaximumHeight(target)
            self.dane.setVisible(expanded)
            self.efekt.setEnabled(False)
            self.efekt.ustaw(1.0 if expanded else 0.0)
            self._strzalka(180 if expanded else 0)
            return
        self.dane.show()
        self.efekt.setEnabled(True)
        self.wysokosc.setStartValue(self.dane.height())
        self.wysokosc.setEndValue(target)
        self.przezroczystosc.setStartValue(self.efekt.pobierz())
        self.przezroczystosc.setEndValue(1.0 if expanded else 0.0)
        self.obrot.setStartValue(float(self._kat))
        self.obrot.setEndValue(180.0 if expanded else 0.0)
        self.animacja.start()

    def _koniec_animacji(self) -> None:
        if not self.rozwin.isChecked():
            self.dane.hide()
        else:
            self.efekt.setEnabled(False)
        self.updateGeometry()

    def _wyczysc_produkty(self) -> None:
        while self.lista_produktow.count():
            item = self.lista_produktow.takeAt(0)
            widget = item.widget() if item is not None else None
            if widget is not None:
                widget.hide()
                widget.deleteLater()

    def wyczysc(self) -> None:
        self.animacja.stop()
        self.rozwin.blockSignals(True)
        self.rozwin.setChecked(False)
        self.rozwin.blockSignals(False)
        self._ident = self._kod = self._platnosc_kod = ""
        for label in (
            self.numer,
            self.komunikat,
            self.kwota,
            self.data,
            self.status,
            self.zakup,
            self.platnosc,
            self.produkty,
            self.dostawa,
            self.klient,
            self.liczba,
        ):
            label.clear()
        self.numer.setToolTip("")
        self._wyczysc_produkty()
        self.dane.setMaximumHeight(0)
        self.dane.hide()
        self.skrot.hide()
        self.efekt.ustaw(0.0)
        self.efekt.setEnabled(False)
        self.rozwin.setEnabled(False)
        self.ponow.hide()
        self.pelny.setEnabled(False)
        self.odlacz.setEnabled(False)
        self._strzalka(0)
        self.hide()
        self.dane_zmienione.emit(None)
        self.komunikat_zmieniony.emit("")

    def wczytywanie(self, ident: str) -> None:
        self.wyczysc()
        self._ident = ident
        self.numer.setText("Zamówienie #…" + ident[-12:])
        self.numer.setToolTip(ident)
        self.komunikat.setText("Wczytywanie danych zamówienia…")
        self.komunikat_zmieniony.emit(self.komunikat.text())
        self.komunikat.show()
        self.odswiez.setEnabled(False)
        self.odlacz.setEnabled(True)
        self.show()

    def blad(self, ident: str, text: str) -> None:
        self.wczytywanie(ident)
        self.komunikat.setText(text + "\nPowiązanie pozostaje zapamiętane.")
        self.komunikat_zmieniony.emit(self.komunikat.text())
        self.odswiez.setEnabled(True)
        self.ponow.show()

    def ustaw(self, row: ZamowienieAllegro) -> None:
        self.wczytywanie(row.id)
        self.komunikat.clear()
        self.komunikat.hide()
        self.kwota.setText(row.kwota or "Brak kwoty")
        self.liczba.setText(f"{len(row.pozycje)} poz. · {sum(p.ilosc for p in row.pozycje)} szt.")
        self.data.setText("Zakup: " + data_wiadomosci(row.kupiono or row.kiedy))
        self.klient.setText("Klient: " + (row.klient or row.kupujacy or "Brak danych"))
        self._kod, self._platnosc_kod = row.realizacja, stan_platnosci(row)
        self.status.setText(etykieta(row.realizacja, REALIZACJA))
        self.platnosc.setText(etykieta(self._platnosc_kod, PLATNOSC))
        self.zakup.setText("Status zakupu: " + etykieta(row.status, ZAKUP))
        self.dostawa.setText(
            "Dostawa: "
            + (row.dostawa or "Brak danych")
            + (" · " + row.punkt_odbioru if row.punkt_odbioru else "")
        )
        self.tytul_produktow.setText(f"Produkty ({len(row.pozycje)})")
        lines = []
        for p in row.pozycje[:3]:
            lines.append(f"{p.ilosc} × {p.nazwa}\n{p.cena} / szt.")
            frame = QFrame()
            frame.setObjectName("produktKontekstuZamowienia")
            layout = QHBoxLayout(frame)
            layout.setContentsMargins(10, 8, 10, 8)
            icon = QLabel()
            icon.setFixedSize(38, 38)
            icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
            icon.setPixmap(ikona_konfiguracji("package").pixmap(24, 24))
            icon.setAccessibleName("Brak miniatury w danych zamówienia")
            layout.addWidget(icon)
            layout.addWidget(self._napis(p.nazwa), 3)
            price = self._napis(f"{p.cena}\n{p.ilosc} szt.")
            price.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            layout.addWidget(price, 1)
            self.lista_produktow.addWidget(frame)
        extra = len(row.pozycje) - 3
        self.pozostale.setText(
            f"Pozostałe pozycje: {extra}. Zobacz pełny podgląd."
            if extra > 0
            else "Brak pozycji w odczycie."
            if not row.pozycje
            else ""
        )
        if extra > 0:
            lines.append(self.pozostale.text())
        self.produkty.setText("\n\n".join(lines) or "Brak pozycji w odczycie.")
        current = {
            "NEW": 0,
            "PROCESSING": 2,
            "READY_FOR_SHIPMENT": 2,
            "READY_FOR_PICKUP": 2,
            "SENT": 3,
            "PICKED_UP": 4,
        }.get(row.realizacja)
        self.etapy.setVisible(current is not None)
        self.postep.setValue(current or 0)
        for i, label in enumerate(self.kroki):
            known = (i == 0 and bool(row.kupiono)) or (i == 1 and self._platnosc_kod == "oplacone")
            label.setProperty(
                "etap", "biezacy" if i == current else "potwierdzony" if known else "brak"
            )
            label.style().unpolish(label)
            label.style().polish(label)
        self.postep.setToolTip("Bieżący status realizacji, bez historii dat poszczególnych etapów.")
        self.skrot.show()
        self.rozwin.setEnabled(True)
        self.rozwin.setAccessibleName("Rozwiń " + self.numer.text())
        self.pelny.setEnabled(True)
        self.odswiez.setEnabled(True)
        self._motyw()
        self._uloz_skrot()
        self.show()
        self.dane_zmienione.emit(row)
        self.komunikat_zmieniony.emit("Dane zamówienia z Allegro")

    def _uloz_skrot(self) -> None:
        cols = 4 if self.width() >= 650 else 2
        meta_cols = 2 if self.width() >= 480 else 1
        key = (cols, meta_cols)
        if self._uklad == key:
            return
        self._uklad = key
        for i, label in enumerate(self._metadane):
            self.metadata.addWidget(label, i // meta_cols, i % meta_cols)
        self.metadata.setColumnStretch(0, 1)
        self.metadata.setColumnStretch(1, 1 if meta_cols == 2 else 0)
        for i, widget in enumerate(self._skroty):
            self.skrot_box.addWidget(widget, i // cols, i % cols)
        for i in range(4):
            self.skrot_box.setColumnStretch(i, 1 if i < cols else 0)

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        if hasattr(self, "skrot"):
            QTimer.singleShot(0, self, self._uloz_skrot)

    def _motyw(self) -> None:
        if self._motyw_w_trakcie:
            return
        self._motyw_w_trakcie = True
        try:
            dark = QApplication.palette().color(QPalette.ColorRole.Text).lightness() > 128
            bg, card, border, text, muted, blue = (
                ("#101B2E", "#16253D", "#263B58", "#F8FAFC", "#94A3B8", "#60A5FA")
                if dark
                else ("#F6F9FD", "#FFFFFF", "#CFDAE8", "#172235", "#526580", "#1764BB")
            )
            style = f"""
QFrame#kartaZamowieniaRozmowy {{background:{bg};border:1px solid {border};border-radius:12px;}}
QFrame#kartaZamowieniaRozmowy QWidget {{font-family:'Inter Variable','Inter','Geist';}}
QFrame#kartaZamowieniaRozmowy QLabel {{
background:transparent;border:0;color:{text};font-size:13px;}}
QFrame#kartaZamowieniaRozmowy QLabel#numerKontekstuZamowienia {{font-size:15px;font-weight:600;}}
QFrame#kartaZamowieniaRozmowy QLabel#opisKontekstuZamowienia {{color:{muted};font-size:12px;}}
QFrame#kartaZamowieniaRozmowy QPushButton {{
background:{card};color:{text};border:1px solid {border};
border-radius:8px;padding:7px 10px;}}
QFrame#kartaZamowieniaRozmowy QPushButton:hover {{border-color:{blue};}}
QFrame#kartaZamowieniaRozmowy QPushButton:focus {{border:2px solid #3B82F6;}}
QFrame#kartaZamowieniaRozmowy QPushButton#naglowekZamowieniaRozmowy {{background:transparent;
border:0;padding:0;text-align:left;}}
QFrame#kartaZamowieniaRozmowy QPushButton#naglowekZamowieniaRozmowy:focus {{
border:1px solid {blue};}}
QFrame#kartaZamowieniaRozmowy QScrollArea {{border:0;background:transparent;}}
QFrame#kartaZamowieniaRozmowy QWidget#trescKontekstuZamowienia {{background:{bg};}}
QFrame#kartaZamowieniaRozmowy QFrame#produktKontekstuZamowienia {{background:{card};
border:1px solid {border};border-radius:10px;}}
QFrame#kartaZamowieniaRozmowy QLabel#platnoscKontekstuZamowienia,
QFrame#kartaZamowieniaRozmowy QLabel#realizacjaKontekstuZamowienia {{padding:5px 8px;
background:{card};border-radius:12px;}}
QFrame#kartaZamowieniaRozmowy QLabel#etapKontekstuZamowienia {{font-size:11px;color:{muted};}}
QFrame#kartaZamowieniaRozmowy QLabel#etapKontekstuZamowienia[etap="biezacy"] {{color:{blue};}}
QFrame#kartaZamowieniaRozmowy QLabel#etapKontekstuZamowienia[etap="potwierdzony"] {{color:#22C55E;}}
QFrame#kartaZamowieniaRozmowy QFrame#odznakaKontekstuZamowienia {{
background:{card};border:0;border-radius:12px;
}}

"""
            if self.styleSheet() != style:
                self.setStyleSheet(style)
            paid = "#22C55E" if dark else "#247047"
            warning = "#F59E0B" if dark else "#8B5C09"
            color = (
                paid
                if self._platnosc_kod == "oplacone"
                else blue
                if self._platnosc_kod == "pobranie"
                else warning
                if self._platnosc_kod in {"czesciowo", "oczekuje"}
                else muted
            )
            self.platnosc.setStyleSheet(f"color:{color};")
            symbol = "circle-check" if self._platnosc_kod == "oplacone" else "circle"
            self.ikona_platnosci.setPixmap(ikona_konfiguracji(symbol, color).pixmap(18, 18))
            fulfillment = "#EF4444" if self._kod in {"CANCELLED", "RETURNED"} else blue
            self.status.setStyleSheet(f"color:{fulfillment};")
            self.ikona_realizacji.setPixmap(ikona_konfiguracji("truck", fulfillment).pixmap(18, 18))
        finally:
            self._motyw_w_trakcie = False

    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange and hasattr(self, "status"):
            QTimer.singleShot(0, self, self._motyw)
