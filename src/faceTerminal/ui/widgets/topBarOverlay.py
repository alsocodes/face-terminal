from datetime import datetime

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QLinearGradient, QPainter
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from faceTerminal.config.theme import Theme
from faceTerminal.ui.widgets.idleScreen import StatusDot


class TopBarOverlay(QWidget):
    """Transparent top strip shown once the camera is full-screen
    (device id + connection on the left, clock on the right), floating
    over the video feed with a subtle dark gradient for legibility."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setFixedHeight(100)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(28, 18, 28, 18)
        layout.setSpacing(12)

        identityBox = QVBoxLayout()
        identityBox.setSpacing(4)

        self.deviceLabel = QLabel("Terminal-01")
        self.deviceLabel.setStyleSheet(
            f"font-size:{Theme.Font.normal}px; font-weight:700; color:{Theme.Colors.text};"
        )

        statusRow = QHBoxLayout()
        statusRow.setSpacing(8)
        statusRowWrap = QWidget()
        statusRowWrap.setLayout(statusRow)

        self.statusDot = StatusDot(Theme.Colors.online, 12)
        self.statusLabel = QLabel("Online")
        self.statusLabel.setStyleSheet(
            f"font-size:{Theme.Font.small}px; color:{Theme.Colors.textMuted};"
        )
        statusRow.addWidget(self.statusDot)
        statusRow.addWidget(self.statusLabel)

        identityBox.addWidget(self.deviceLabel)
        identityBox.addWidget(statusRowWrap)

        clockBox = QVBoxLayout()
        clockBox.setSpacing(0)

        self.timeLabel = QLabel()
        self.timeLabel.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.timeLabel.setStyleSheet(
            f"font-size:{Theme.Font.normal}px; font-weight:700; color:{Theme.Colors.text};"
        )

        self.dateLabel = QLabel()
        self.dateLabel.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.dateLabel.setStyleSheet(
            f"font-size:{Theme.Font.small}px; color:{Theme.Colors.textMuted};"
        )

        clockBox.addWidget(self.timeLabel)
        clockBox.addWidget(self.dateLabel)

        layout.addLayout(identityBox)
        layout.addStretch()
        layout.addLayout(clockBox)

        self.clockTimer = QTimer(self)
        self.clockTimer.timeout.connect(self.updateDateTime)
        self.clockTimer.start(1000)
        self.updateDateTime()

    def setDeviceId(self, deviceId: str):
        self.deviceLabel.setText(deviceId)

    def setOnline(self, online: bool):
        self.statusDot.setColor(Theme.Colors.online if online else Theme.Colors.offline)
        self.statusLabel.setText("Online" if online else "Offline")

    def updateDateTime(self):
        now = datetime.now()  # noqa: DTZ005
        self.timeLabel.setText(now.strftime("%H:%M:%S"))
        self.dateLabel.setText(now.strftime("%d/%m/%Y"))

    def paintEvent(self, event):
        painter = QPainter(self)

        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0.0, QColor(6, 16, 28, 200))
        gradient.setColorAt(1.0, QColor(6, 16, 28, 0))
        painter.fillRect(self.rect(), gradient)

        super().paintEvent(event)
