from datetime import datetime

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
)


class TopBar(QFrame):
    def __init__(self):
        super().__init__()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.deviceLabel = QLabel("Terminal-01")
        self.statusLabel = QLabel("🟢 Online")
        self.dateTimeLabel = QLabel()

        layout.addWidget(self.deviceLabel)
        layout.addStretch()
        layout.addWidget(self.statusLabel)
        layout.addSpacing(20)
        layout.addWidget(self.dateTimeLabel)

        self.clockTimer = QTimer(self)
        self.clockTimer.timeout.connect(self.updateDateTime)
        self.clockTimer.start(1000)

        self.updateDateTime()

    def setDeviceId(self, deviceId: str):
        self.deviceLabel.setText(deviceId)

    def setOnline(self, online: bool):
        self.statusLabel.setText("🟢 Online" if online else "🔴 Offline")

    def updateDateTime(self):
        self.dateTimeLabel.setText(datetime.now().strftime("%d/%m/%Y %H:%M:%S"))  # noqa: DTZ005
