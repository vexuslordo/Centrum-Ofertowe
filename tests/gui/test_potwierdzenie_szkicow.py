"""Potwierdzenie zachowuje bezpieczne anulowanie i pełną treść."""

import pytest
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QDialog, QDialogButtonBox, QLabel, QMessageBox

from vexlab.gui.potwierdzenie_szkicow import potwierdz_aktualizacje, potwierdz_szkice


@pytest.mark.parametrize("accept", [False, True])
@pytest.mark.parametrize("confirm", [potwierdz_szkice, potwierdz_aktualizacje])
def test_potwierdzenie_wymaga_jawnego_wyboru(qtbot, accept, confirm):
    text = "Konto: testowe\nZakres: 211\nNOWYCH PRODUKTÓW\nOferty INACTIVE"
    checked = []

    def choose():
        dialog = QApplication.activeModalWidget()
        assert isinstance(dialog, QDialog)
        actions = dialog.findChild(QDialogButtonBox)
        cancel = actions.button(QDialogButtonBox.StandardButton.Cancel)
        assert cancel.isDefault()
        assert text in [label.text() for label in dialog.findChildren(QLabel)]
        checked.append(True)
        if accept:
            actions.button(QDialogButtonBox.StandardButton.Ok).click()
        else:
            dialog.reject()

    QTimer.singleShot(0, choose)
    result = confirm(
        None,
        "Utwórz szkice",
        text,
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No,
    )
    assert checked
    assert result == (QMessageBox.StandardButton.Yes if accept else QMessageBox.StandardButton.No)
