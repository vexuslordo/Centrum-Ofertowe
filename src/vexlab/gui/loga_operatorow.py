"""Lokalne oznaczenia wizualne; nie wpływają na dane ani wybór dostawy."""

import re
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtWidgets import QLabel

_ZASOBY = Path(__file__).parent / "zasoby"


def logo_platnosci(operator: str) -> str:
    value = operator.strip().upper().replace("_", " ")
    return {"PAYU": "payu", "AF": "finance", "ALLEGRO FINANCE": "finance"}.get(value, "")


def logo_dostawy(metoda: str, punkt: str) -> str:
    value = (metoda + " " + punkt).casefold()
    brands = [
        brand
        for brand in ("inpost", "foxpost", "dhl", "dpd", "ups", "fedex", "gls")
        if re.search(r"(?<!\w)" + brand + r"(?!\w)", value)
    ]
    if len(brands) == 1:
        return brands[0]
    if not brands and re.search(r"\ballegro one\b", value):
        return "one"
    return ""


class LogoOperatora(QLabel):
    def __init__(self) -> None:
        super().__init__()
        self.setFixedHeight(24)
        self.setStyleSheet("background: #FFFFFF; border-radius: 5px; padding: 2px 5px;")
        self.hide()

    def ustaw(self, brand: str) -> None:
        self.clear()
        self.setVisible(bool(brand))
        if not brand:
            self.setAccessibleName("")
            self.setToolTip("")
            return
        names = {
            "payu": "PayU",
            "finance": "Allegro Finance",
            "one": "Allegro One",
            "inpost": "InPost",
            "foxpost": "Foxpost",
            "gls": "GLS",
            "dhl": "DHL",
            "dpd": "DPD",
            "ups": "UPS",
            "fedex": "FedEx",
        }
        self.setAccessibleName(names[brand])
        self.setToolTip(names[brand])
        if brand in {"finance", "one"}:
            composite = QPixmap(116, 18)
            composite.fill(Qt.GlobalColor.transparent)
            painter = QPainter(composite)
            mark = QPixmap(str(_ZASOBY / "allegro-wordmark.svg")).scaled(
                57,
                18,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            painter.drawPixmap(0, (18 - mark.height()) // 2, mark)
            painter.setPen(QColor("#18263A"))
            painter.drawText(62, 13, "Finance" if brand == "finance" else "One")
            painter.end()
            self.setPixmap(composite)
            self.setFixedWidth(128)
        else:
            pixmap = QPixmap(str(_ZASOBY / "operatorzy" / (brand + ".svg")))
            fitted = pixmap.scaled(
                92,
                18,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self.setPixmap(fitted)
            self.setFixedWidth(fitted.width() + 12)
