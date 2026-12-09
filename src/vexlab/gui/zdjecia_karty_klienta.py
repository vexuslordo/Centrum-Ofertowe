"""Miniatury rzeczywistych ofert, pobierane w tle tylko dla widocznych pozycji."""

from collections import OrderedDict
from typing import TYPE_CHECKING, cast

from PySide6.QtCore import QEvent, QObject, QSize, Qt, QTimer
from PySide6.QtGui import QPixmap
from shiboken6 import isValid

from vexlab.przypadki_uzycia.zamowienia_allegro import ZamowienieAllegro
from vexlab.rdzen.kontrakty import BladTechniczny

if TYPE_CHECKING:
    from vexlab.gui.pelna_karta_klienta import DaneKartyKlienta
    from vexlab.gui.wiadomosci_allegro import PanelWiadomosci


class ZdjeciaKartyKlienta(QObject):
    def __init__(self, panel: "PanelWiadomosci", dane: "DaneKartyKlienta") -> None:
        super().__init__(panel)
        self.panel, self.dane = panel, dane
        self.row: ZamowienieAllegro | None = None
        self.cache: OrderedDict[str, bytes] = OrderedDict()
        self.session = panel.sesja()
        self.trwa = False
        self._bledy: set[str] = set()
        self._nr = 0
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(80)
        self.timer.timeout.connect(self.pobierz)
        dane.produkty.viewport().installEventFilter(self)
        dane.produkty.verticalScrollBar().valueChanged.connect(self.zaplanuj)

    def ustaw(self, value: object) -> None:
        self._nr += 1
        self._bledy.clear()
        self.row = value if isinstance(value, ZamowienieAllegro) else None
        if self.session is not self.panel.sesja():
            self.cache.clear()
            self.session = self.panel.sesja()
        self.zaplanuj()

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        if event.type() in (QEvent.Type.Show, QEvent.Type.Resize, QEvent.Type.Paint):
            self.zaplanuj()
        return False

    def zaplanuj(self) -> None:
        if not self.timer.isActive():
            self.timer.start()

    def _pokaz(self, ident: str, data: bytes) -> None:
        targets = []
        for label in self.dane.fotografie.get(ident, []):
            dpr = label.devicePixelRatioF()
            key = f"{ident}:{label.width()}:{label.height()}:{dpr}"
            if label.property("kluczMiniatury") != key:
                targets.append((label, key, dpr))
        if not targets:
            return
        pix = QPixmap()
        if not data or len(data) > 512 * 1024 or not pix.loadFromData(data):
            return
        for label, key, dpr in targets:
            scaled = pix.scaled(
                QSize(round(label.width() * dpr), round(label.height() * dpr)),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            scaled.setDevicePixelRatio(dpr)
            label.setPixmap(scaled)
            label.setProperty("kluczMiniatury", key)
            label.setProperty("ofertaZdjecie", ident)
            label.setAccessibleName("Zdjęcie produktu z oferty Allegro")

    def pobierz(self) -> None:
        p, row = self.panel, self.row
        if self.trwa or not isValid(p) or not p.isVisible() or row is None:
            return
        session = p.sesja()
        uc = p.powiazania.miniatury if p.powiazania is not None else None
        if session is not self.session or session is None or uc is None or not p._aktualne():
            return
        view = self.dane.produkty
        ids = []
        for i, product in enumerate(row.pozycje):
            if not view.visualItemRect(view.item(i)).intersects(view.viewport().rect()):
                continue
            ident = product.oferta_id
            if not ident:
                continue
            if ident in self.cache:
                self._pokaz(ident, self.cache[ident])
            elif ident not in ids and ident not in self._bledy:
                ids.append(ident)
        ids = ids[:4]
        if not ids:
            return
        self.trwa = True
        nr = self._nr

        def read() -> dict[str, bytes | None]:
            images: dict[str, bytes | None] = {}
            for ident in ids:
                if p.sesja() is not session or not p._aktualne() or nr != self._nr:
                    break
                try:
                    images[ident] = uc.miniatura(session, ident)
                except BladTechniczny:
                    images[ident] = None
            return images

        def done(value: object) -> None:
            self.trwa = False
            if not isValid(p) or p.sesja() is not session or not p._aktualne():
                return
            if nr != self._nr:
                self.zaplanuj()
                return
            for ident, data in cast(dict[str, bytes | None], value).items():
                if data is None:
                    self._bledy.add(ident)
                    continue
                self.cache[ident] = data if len(data) <= 512 * 1024 else b""
                self.cache.move_to_end(ident)
                if self.row is row:
                    self._pokaz(ident, self.cache[ident])
            while len(self.cache) > 128:
                self.cache.popitem(last=False)
            self.zaplanuj()

        p.uruchom(read, done, lambda *_: done(dict.fromkeys(ids, None)))
