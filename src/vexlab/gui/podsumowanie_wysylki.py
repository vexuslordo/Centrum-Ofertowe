"""Klikalne grupy wyników i jawna akcja kontynuacji, bez inicjowania zapisu."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QResizeEvent
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from vexlab.gui.prezentacja_wysylki import STANY_POTWIERDZONE
from vexlab.gui.wynik_wysylki_ui import StanWysylkiUI, stan_wysylki
from vexlab.przypadki_uzycia.nowe_szkice_allegro import WynikTworzenia

GRUPY = (
    ("zapisane", "Szkic zapisany"),
    ("istniejace", "Już na Allegro"),
    ("popraw", "Do poprawy"),
    ("bledy", "Błąd wysyłki"),
    ("sprawdz", "Sprawdź wynik"),
    ("wstrzymane", "Wstrzymane"),
    ("gotowe", "Gotowe"),
    ("niewyslane", "Nie wysłano"),
)


class PodsumowanieWysylki(QFrame):
    grupa_wybrana = Signal(str)
    kontynuuj = Signal()

    def __init__(self) -> None:
        super().__init__()
        self._tekst = ""
        self._ma_wyniki = False
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 6, 8, 6)
        root.setSpacing(5)
        self.tytul = QLabel()
        self.tytul.setTextFormat(Qt.TextFormat.PlainText)
        self.tytul.setWordWrap(False)
        self.tytul.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.tytul.setObjectName("tytulSekcjiAllegro")
        header = QHBoxLayout()
        header.addWidget(self.tytul, 1)
        self.rozwin = QPushButton("Rozwiń wyniki ▾")
        self.rozwin.setCheckable(True)
        self.rozwin.setAccessibleName("Rozwiń lub zwiń szczegóły wyników paczki")
        header.addWidget(self.rozwin)
        root.addLayout(header)
        self.szczegoly = QWidget()
        detail = QVBoxLayout(self.szczegoly)
        detail.setContentsMargins(0, 0, 0, 0)
        detail.setSpacing(4)
        self.szczegoly.hide()
        root.addWidget(self.szczegoly)
        self.rozwin.toggled.connect(self._rozwin)
        self.kanaly = QLabel()
        self.kanaly.setTextFormat(Qt.TextFormat.PlainText)
        self.kanaly.setWordWrap(True)
        self.kanaly.hide()
        detail.addWidget(self.kanaly)
        grid = QGridLayout()
        self._grid = grid
        self.grupy: dict[str, QPushButton] = {}
        for i, (key, name) in enumerate(GRUPY):
            b = QPushButton(name)
            b.clicked.connect(lambda _checked=False, key=key: self.grupa_wybrana.emit(key))
            b.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
            grid.addWidget(b, i // 2, i % 2)
            self.grupy[key] = b
        detail.addLayout(grid)
        self.ponow = QPushButton("Sprawdź poprawione i wyślij pozostałe…")
        self.ponow.setObjectName("primary")
        self.ponow.setToolTip(
            "Sprawdzi dane. Zapis wymaga osobnego potwierdzenia. "
            "Zapisane i niepewne wyniki nie będą wysyłane ponownie."
        )
        self.ponow.clicked.connect(lambda: self.kontynuuj.emit())
        detail.addWidget(self.ponow)

    def _rozwin(self, value: bool) -> None:
        self.szczegoly.setVisible(value)
        self.rozwin.setText("Zwiń wyniki ▴" if value else "Rozwiń wyniki ▾")
        self._rozmiesc()

    def _rozmiesc(self) -> None:
        columns = 4 if self.width() >= 900 else 2
        buttons = [button for button in self.grupy.values() if not button.isHidden()]
        for i, button in enumerate(buttons):
            self._grid.addWidget(button, i // columns, i % columns)

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._rozmiesc()

    def setText(self, text: str) -> None:
        self._tekst = text
        self.setToolTip(text)
        self.kanaly.hide()
        if not self._ma_wyniki:
            self.tytul.setText(text)

    def ustaw_kanaly(self, text: str) -> None:
        self.setText(text)
        if not self._ma_wyniki:
            self.tytul.setText("Wyniki kanałów")
        self.kanaly.setText(text)
        self.kanaly.show()

    def text(self) -> str:
        return self._tekst

    def ustaw(
        self,
        wyniki: tuple[WynikTworzenia, ...],
        enabled: bool,
        stany: tuple[StanWysylkiUI, ...] | None = None,
    ) -> None:
        self._ma_wyniki = bool(wyniki)
        self.ponow.setVisible(self._ma_wyniki)
        states = stany if stany is not None else tuple(stan_wysylki(w) for w in wyniki)
        count = {key: sum(s.grupa == key for s in states) for key, _ in GRUPY}
        zapisane = sum(
            bool(w.ident) and (w.stan in STANY_POTWIERDZONE or w.odczytany_szkic) for w in wyniki
        )
        self.tytul.setText(
            f"Zapisano {zapisane} z {len(wyniki)} szkiców · "
            f"{count['popraw']} do poprawy · {count['bledy']} błędów wysyłki · "
            f"{count['sprawdz']} wymaga sprawdzenia"
        )
        if not self._ma_wyniki:
            self.tytul.setText("Wyniki kanałów" if not self.kanaly.isHidden() else self._tekst)
        for key, name in GRUPY:
            self.grupy[key].setText(f"{name} · {count[key]}")
            self.grupy[key].setVisible(count[key] > 0)
            self.grupy[key].setEnabled(enabled)
            self.grupy[key].setToolTip("Zaznacz pozycje tej grupy i pokaż szczegóły.")
        self.tytul.setToolTip(self.tytul.text())
        self._rozmiesc()
        self.ponow.setEnabled(
            enabled
            and any(count[k] for k in ("popraw", "bledy", "gotowe", "niewyslane", "wstrzymane"))
        )
