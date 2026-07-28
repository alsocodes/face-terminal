from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
)


class FooterBar(QFrame):
    def __init__(self):
        super().__init__()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.statusLabel = QLabel("Menunggu QR")

        self.arrowLabel = QLabel("➜")

        self.arrowLabel.setStyleSheet("""
            font-size:32px;
            color:#00B8CC;
        """)

        layout.addWidget(self.statusLabel)
        layout.addStretch()
        layout.addWidget(self.arrowLabel)

    def setStatus(self, status: str):
        self.statusLabel.setText(status)
