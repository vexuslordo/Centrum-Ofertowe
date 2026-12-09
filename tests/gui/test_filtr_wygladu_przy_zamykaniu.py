import pytest
from PySide6.QtCore import QEvent
from PySide6.QtWidgets import QApplication, QPushButton
from shiboken6 import delete

from vexlab.gui.premium import WygladPremium


def test_filtr_nie_dotyka_usunietego_natywnego_przycisku(qapp):
    filtr = WygladPremium(qapp)
    button = QPushButton("Test")
    delete(button)
    assert filtr.eventFilter(button, QEvent(QEvent.Type.Enter)) is False
    filtr.deleteLater()


def test_filtr_nie_uruchamia_animacji_podczas_zamykania(qapp, qtbot, monkeypatch):
    filtr = WygladPremium(qapp)
    button = QPushButton("Test")
    qtbot.addWidget(button)
    monkeypatch.setattr(QApplication, "closingDown", staticmethod(lambda: True))

    def bez_animacji():
        pytest.fail("Nie uruchamiaj animacji podczas zamykania Qt.")

    monkeypatch.setattr(filtr, "_animacje", bez_animacji)
    assert filtr.eventFilter(button, QEvent(QEvent.Type.Enter)) is False
    filtr.deleteLater()
