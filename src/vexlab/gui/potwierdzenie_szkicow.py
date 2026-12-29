"""Prezentacja potwierdzenia zapisu; decyzja o wysyłce pozostaje u wywołującego."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QMessageBox, QWidget

from vexlab.gui.uklad_konfiguracji_sprzedazy import napis
from vexlab.gui.ustawienia_ofert_premium import WidokUstawienOfert


def potwierdz_szkice(
    parent: QWidget,
    title: str,
    text: str,
    buttons: QMessageBox.StandardButton,
    default: QMessageBox.StandardButton,
) -> QMessageBox.StandardButton:
    return _potwierdz(parent, title, text, "Utwórz szkice")


def potwierdz_aktualizacje(
    parent: QWidget,
    title: str,
    text: str,
    buttons: QMessageBox.StandardButton,
    default: QMessageBox.StandardButton,
) -> QMessageBox.StandardButton:
    return _potwierdz(parent, title, text, "Aktualizuj oferty")


def _potwierdz(parent: QWidget, title: str, text: str, etykieta: str) -> QMessageBox.StandardButton:
    dialog = QDialog(parent)
    dialog.setWindowTitle(title)
    view = WidokUstawienOfert(
        dialog,
        title,
        "Sprawdź zakres i skutki operacji przed wysłaniem.",
        "Allegro",
        wysokosc=720,
        panel_boczny=False,
    )
    view.panel.hide()
    box = view.sekcja("Podsumowanie wysyłki", "layers")
    label = napis(text, "opisUstawien")
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    box.addWidget(label)
    actions = QDialogButtonBox(
        QDialogButtonBox.StandardButton.Cancel | QDialogButtonBox.StandardButton.Ok
    )
    send = actions.button(QDialogButtonBox.StandardButton.Ok)
    cancel = actions.button(QDialogButtonBox.StandardButton.Cancel)
    send.setText(etykieta)
    cancel.setText("Anuluj")
    actions.accepted.connect(dialog.accept)
    actions.rejected.connect(dialog.reject)
    view.stopka(actions)
    cancel.setDefault(True)
    cancel.setFocus()
    screen = dialog.screen().availableGeometry()
    dialog.resize(min(820, screen.width() - 40), min(720, screen.height() - 48))
    return (
        QMessageBox.StandardButton.Yes
        if dialog.exec() == QDialog.DialogCode.Accepted
        else QMessageBox.StandardButton.No
    )
