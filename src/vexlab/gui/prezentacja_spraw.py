"""Karty spraw i bezpieczna historia w stylu centrum Wiadomości."""

from html import escape

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QPainter, QPalette
from PySide6.QtWidgets import QStyle, QStyledItemDelegate, QStyleOptionViewItem

from vexlab.gui.prezentacja_wiadomosci import data_wiadomosci, tekst_wiadomosci
from vexlab.gui.tekst_podgladu import TekstPodgladu
from vexlab.przypadki_uzycia.sprawy_allegro import SprawaAllegro, WpisSprawy


class KartySpraw(QStyledItemDelegate):
    def sizeHint(self, option: QStyleOptionViewItem, index: object) -> QSize:
        return QSize(260, 132)

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index: object) -> None:
        from PySide6.QtCore import QModelIndex

        if not isinstance(index, QModelIndex):
            return
        row = index.data(Qt.ItemDataRole.UserRole)
        if not isinstance(row, SprawaAllegro):
            return
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(option.rect).adjusted(3, 4, -4, -4)
        dark = option.palette.color(QPalette.ColorRole.Text).lightness() > 128
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        painter.setPen(QColor("#3B82F6" if selected else "#26364D" if dark else "#D6E0ED"))
        painter.setBrush(
            QColor(
                "#102C55"
                if selected and dark
                else "#101B2E"
                if dark
                else "#EAF2FF"
                if selected
                else "#FFFFFF"
            )
        )
        painter.drawRoundedRect(rect, 12, 12)
        if selected:
            painter.fillRect(
                QRectF(rect.left(), rect.top() + 12, 3, rect.height() - 24), QColor("#3B82F6")
            )
        painter.setBrush(QColor("#314875" if dark else "#C9DAF5"))
        painter.setPen(Qt.PenStyle.NoPen)
        avatar = QRectF(rect.left() + 12, rect.top() + 10, 28, 28)
        painter.drawEllipse(avatar)
        painter.setPen(option.palette.color(QPalette.ColorRole.Text))
        painter.drawText(avatar, Qt.AlignmentFlag.AlignCenter, (row.login[:1] or "?").upper())
        painter.setPen(option.palette.color(QPalette.ColorRole.Text))
        font = option.font
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(
            rect.adjusted(52, 12, -14, -90),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            option.fontMetrics.elidedText(
                row.login or "Kupujący", Qt.TextElideMode.ElideRight, int(rect.width() - 66)
            ),
        )
        font.setBold(False)
        painter.setFont(font)
        lines = str(index.data(Qt.ItemDataRole.DisplayRole)).splitlines()
        painter.setPen(QColor("#94A3B8" if dark else "#435674"))
        for n, line in enumerate(lines[1:4]):
            painter.drawText(
                rect.adjusted(14, 40 + n * 22, -14, 0),
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
                option.fontMetrics.elidedText(
                    line, Qt.TextElideMode.ElideRight, int(rect.width() - 28)
                ),
            )
        painter.restore()


class HistoriaSprawy(TekstPodgladu):
    def __init__(self) -> None:
        super().__init__("")
        self.setObjectName("trescWiadomosci")
        self._rows: tuple[WpisSprawy, ...] = ()
        self._role: dict[str, str] = {}

    def clear(self) -> None:
        self._rows = ()
        super().clear()

    def ustaw(self, rows: tuple[WpisSprawy, ...], role: dict[str, str]) -> None:
        bar = self.verticalScrollBar()
        value = bar.value()
        self._rows, self._role = rows, role
        dark = self.palette().color(QPalette.ColorRole.Base).lightness() < 128
        blocks = []
        for entry in rows:
            own = entry.rola == "SELLER"
            bg = (
                "#0E3A7B"
                if own and dark
                else "#172235"
                if dark
                else "#DDEBFF"
                if own
                else "#F1F5F9"
            )
            fg = "#E2E8F0" if dark else "#172235"
            title = escape(
                entry.autor
                + " · "
                + role.get(entry.rola, entry.rola)
                + " · "
                + data_wiadomosci(entry.kiedy)
            )
            body = escape(tekst_wiadomosci(entry.tekst)).replace("\n", "<br>")
            if entry.zalaczniki:
                body += "<br><br>Załączniki (bez pobierania): " + escape(
                    ", ".join(entry.zalaczniki)
                )
            bubble = (
                f'<td width="86%" bgcolor="{bg}" style="color:{fg};padding:14px">'
                f"<b>{title}</b><br><br>{body}</td>"
            )
            spacer = '<td width="14%"></td>'
            blocks.append(
                '<table width="100%" cellspacing="0" cellpadding="12"><tr>'
                + (spacer + bubble if own else bubble + spacer)
                + "</tr></table><br>"
            )
        self.setHtml("".join(blocks) or "Brak wpisów w historii tej sprawy.")
        bar.setValue(value)

    def changeEvent(self, event: object) -> None:
        from PySide6.QtCore import QEvent

        if isinstance(event, QEvent):
            super().changeEvent(event)
            if event.type() == QEvent.Type.PaletteChange and hasattr(self, "_rows"):
                self.ustaw(self._rows, self._role)
