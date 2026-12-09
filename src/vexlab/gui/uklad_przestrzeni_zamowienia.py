"""Rozmowa wykorzystuje wolny środek na dużym ekranie; małe okno zachowuje kolumny."""

from PySide6.QtCore import QEvent, QObject, Qt, QTimer
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLayout,
    QSizePolicy,
    QSplitter,
    QVBoxLayout,
    QWidget,
)


class PrzestrzenZamowienia(QObject):
    def __init__(
        self,
        workspace: QSplitter,
        middle: QVBoxLayout,
        right: QVBoxLayout,
        conversation: QWidget,
        auxiliary: QWidget,
    ) -> None:
        super().__init__(workspace)
        self.workspace, self.middle, self.right = workspace, middle, right
        self.conversation, self.auxiliary = conversation, auxiliary
        self.lower = QWidget()
        self.lower.setMinimumSize(0, 0)
        self.lower.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.lower_box = QHBoxLayout(self.lower)
        self.lower_box.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
        self.lower_box.setContentsMargins(0, 0, 0, 0)
        self.lower_box.setSpacing(10)
        self.lower_box.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.large: bool | None = None
        self.pending = False
        workspace.installEventFilter(self)
        self.schedule()

    def eventFilter(self, obj: QObject, event: QEvent) -> bool:
        if event.type() in (QEvent.Type.Resize, QEvent.Type.Show):
            self.schedule()
        return False

    def schedule(self) -> None:
        if not self.pending:
            self.pending = True
            QTimer.singleShot(0, self, self.arrange)

    def arrange(self) -> None:
        self.pending = False
        large = self.workspace.height() >= 430 and self.workspace.width() >= 1050
        if large == self.large:
            return
        self.large = large
        for frame in self.workspace.findChildren(QFrame):
            layout = frame.layout()
            if frame.objectName() == "sekcjaDanychKlienta" and layout is not None:
                layout.setContentsMargins(*((10, 7, 10, 7) if large else (6, 3, 6, 3)))
        self.conversation.hide()
        self.auxiliary.hide()
        if large:
            self.lower_box.addWidget(self.conversation, 3, Qt.AlignmentFlag.AlignTop)
            self.lower_box.addWidget(self.auxiliary, 1, Qt.AlignmentFlag.AlignTop)
            self.middle.addWidget(self.lower, 1)
            self.lower.show()
            self.middle.setAlignment(Qt.AlignmentFlag(0))
            self.workspace.setSizes([320, 1000])
        else:
            self.lower.hide()
            self.workspace.addWidget(self.auxiliary)
            self.right.insertWidget(1, self.conversation, 1)
            self.middle.setAlignment(Qt.AlignmentFlag.AlignTop)
            self.workspace.setSizes([280, 620, 340])
        self.conversation.show()
        self.auxiliary.show()
