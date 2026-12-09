"""Prezentacja zamówienia: wspólne kafelki KPI z kompaktową typografią Inter."""

from PySide6.QtCore import QRect, QRectF
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPaintEvent
from PySide6.QtWidgets import QVBoxLayout

from vexlab.gui.kafelek_kpi import KafelekKPI, LiczbaKPI, maluj_panel_operacyjny
from vexlab.gui.uklad_konfiguracji_sprzedazy import ikona_konfiguracji


class WartoscZamowienia(LiczbaKPI):
    def _font(self) -> QFont:
        font = QFont("Inter Variable")
        font.setWeight(QFont.Weight.DemiBold)
        size = 18
        font.setPixelSize(size)
        while size > 11 and QFontMetrics(font).horizontalAdvance(self.text()) > self.width():
            size -= 1
            font.setPixelSize(size)
        return font


class KafelekZamowienia(KafelekKPI):
    def __init__(self, title: str, symbol: str, accent: str, icon: str) -> None:
        super().__init__(title, "niebieski", "", symbol=symbol, akcent=accent)
        self._icon = icon
        layout = self.layout()
        if isinstance(layout, QVBoxLayout):
            old = self.liczba
            layout.removeWidget(old)
            old.hide()
            old.deleteLater()
            self.liczba = WartoscZamowienia("—")
            self.liczba.setAccessibleName(title)
            self.liczba.setObjectName("wartoscKpiZamowienia")
            layout.insertWidget(0, self.liczba)
            layout.setContentsMargins(50, 3, 8, 3)
            layout.setSpacing(1)
        self.setMinimumWidth(160)
        self.setFixedHeight(62)

    def paintEvent(self, event: QPaintEvent) -> None:
        accent = self.akcent or "#3B82F6"
        maluj_panel_operacyjny(self, accent)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = QColor(accent)
        color.setAlpha(32)
        painter.setPen(color)
        painter.setBrush(color)
        painter.drawRoundedRect(QRectF(10, 15, 32, 32), 12, 12)
        ikona_konfiguracji(self._icon, accent).paint(painter, QRect(16, 21, 20, 20))
        painter.end()
