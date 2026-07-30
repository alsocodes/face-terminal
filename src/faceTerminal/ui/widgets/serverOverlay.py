from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from faceTerminal.config.theme import Theme
from faceTerminal.ui.widgets.spinner import Spinner


class ServerOverlay(QWidget):
    """Overlay shown on top of the previous screen while the capture is
    sent to the server, and re-used to reveal the verification result:
    a big status icon/title + message, and -- on success -- the
    matched passport number (large) and name (smaller) underneath.
    """

    CARD_HEIGHT = 200

    def __init__(self, parent=None):
        super().__init__(parent)

        self.hide()

        # Card docked to the bottom, full width (absolute child, not a layout)
        self.card = QFrame(self)
        self.card.setObjectName("serverCard")

        cardLayout = QVBoxLayout(self.card)
        cardLayout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cardLayout.setContentsMargins(26, 16, 26, 16)
        cardLayout.setSpacing(14)

        # -- sending state ------------------------------------------------

        self.spinner = Spinner(72)

        self.sendingLabel = QLabel("Mengirim ke server...")
        self.sendingLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sendingLabel.setStyleSheet(
            f"font-size:{Theme.Font.status}px; font-weight:700; color:{Theme.Colors.text};"
        )

        self.sendingSubLabel = QLabel("Mohon tunggu sebentar")
        self.sendingSubLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sendingSubLabel.setStyleSheet(
            f"font-size:{Theme.Font.normal}px; color:{Theme.Colors.textMuted};"
        )

        # -- result state: status row (icon + title) + message ------------

        self.statusBox = QFrame()
        self.statusBox.setObjectName("statusBox")

        self.statusBox.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        statusLayout = QVBoxLayout(self.statusBox)
        statusLayout.setContentsMargins(0, 0, 0, 0)
        statusLayout.setSpacing(6)
        statusLayout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        titleRow = QHBoxLayout()
        titleRow.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titleRow.setContentsMargins(0, 0, 0, 0)
        titleRow.setSpacing(14)

        self.resultIconLabel = QLabel("✔")
        self.resultIconLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.resultTitleLabel = QLabel("SUCCESS")
        self.resultTitleLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)

        titleRow.addWidget(self.resultIconLabel)
        titleRow.addWidget(self.resultTitleLabel)

        self.resultMessageLabel = QLabel("")
        self.resultMessageLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.resultMessageLabel.setWordWrap(True)
        self.resultMessageLabel.setStyleSheet(
            f"font-size:{Theme.Font.small}px; color:{Theme.Colors.textMuted}; "
        )
        self.resultMessageLabel.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        statusLayout.addLayout(titleRow)
        statusLayout.addWidget(self.resultMessageLabel)

        # -- result state: matched user card (passport no + name) --------

        self.userBox = QFrame()
        self.userBox.setObjectName("userBox")

        userLayout = QVBoxLayout(self.userBox)
        userLayout.setContentsMargins(28, 14, 28, 14)
        userLayout.setSpacing(2)
        userLayout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.userNoLabel = QLabel("")
        self.userNoLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.userNoLabel.setStyleSheet(
            f"font-size:{Theme.Font.title}px; font-weight:800;"
            f"color:{Theme.Colors.text};"
        )

        self.userNameLabel = QLabel("")
        self.userNameLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.userNameLabel.setStyleSheet(
            f"font-size:{Theme.Font.normal}px; font-weight:700; color:{Theme.Colors.text};"
        )

        userLayout.addWidget(self.userNoLabel)
        userLayout.addWidget(self.userNameLabel)

        # -- assemble -------------------------------------------------------

        cardLayout.addWidget(self.spinner, 0, Qt.AlignmentFlag.AlignCenter)
        cardLayout.addWidget(self.sendingLabel)
        cardLayout.addWidget(self.sendingSubLabel)

        cardLayout.addWidget(self.statusBox)
        cardLayout.addWidget(self.userBox)

        self._applyCardStyle(Theme.Colors.verifying)
        self._setResultWidgetsVisible(False)

    # -----------------------------------------------------------------

    def resizeEvent(self, event):
        super().resizeEvent(event)

        self.card.setGeometry(
            0,
            self.height() - self.CARD_HEIGHT,
            self.width(),
            self.CARD_HEIGHT,
        )

    # -----------------------------------------------------------------

    def _setResultWidgetsVisible(self, visible: bool):
        self.statusBox.setVisible(visible)
        self.userBox.setVisible(visible)

        self.spinner.setVisible(not visible)
        self.sendingLabel.setVisible(not visible)
        self.sendingSubLabel.setVisible(not visible)

    def showSending(self):
        self._setResultWidgetsVisible(False)
        self._applyCardStyle(Theme.Colors.verifying)
        self.spinner.start()
        self.raise_()
        self.show()

    def showResult(
        self,
        success: bool,
        imageBytes: bytes | None,
        message: str,
        passportNo: str | None = None,
        name: str | None = None,
    ):
        self.spinner.stop()
        self._setResultWidgetsVisible(True)

        color = Theme.Colors.success if success else Theme.Colors.failed
        self._applyCardStyle(color)

        self.resultIconLabel.setText("✔" if success else "✖")
        self.resultIconLabel.setStyleSheet(f"font-size:46px; color:{color};")

        self.resultTitleLabel.setText("SUCCESS" if success else "FAILED")
        self.resultTitleLabel.setStyleSheet(
            f"font-size:{Theme.Font.status}px; font-weight:800; color:{color};"
        )

        self.resultMessageLabel.setText(message)

        # Matched-user card only makes sense on a successful match
        self.userBox.setVisible(success)
        self.userNoLabel.setText(passportNo or "")
        self.userNameLabel.setText(name or "")

        # self._applyUserBoxStyle(color)

        self.raise_()
        self.show()

    def hideOverlay(self):
        self.spinner.stop()
        self.hide()

    def _applyCardStyle(self, color: str):
        self.card.setStyleSheet(
            f"""
            QFrame#serverCard {{
                background-color: rgba(8, 20, 34, 245);
                border-top: 2px solid {color};
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }}
            """
        )

    # def _applyUserBoxStyle(self, color: str):
    #     self.userBox.setStyleSheet(
    #         f"""
    #         QFrame#userBox {{
    #             background-color: rgba(255, 255, 255, 22);
    #             border: 0px solid {color};
    #             border-radius: 2px;
    #         }}
    #         """
    #     )

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(4, 12, 22, 0))
        super().paintEvent(event)
