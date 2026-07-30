from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from faceTerminal.config.theme import Theme
from faceTerminal.models.appState import AppState

# icon, default message -- per app state (color kept in the icon's glow only)
STATE_CONFIG = {
    AppState.WAITING_FACE: ("🙂", "Hadapkan wajah ke kamera"),
    AppState.READY: ("✅", "Wajah siap diverifikasi"),
}


class BottomInstructionBar(QWidget):
    """Transparent bottom strip, floating above the camera preview,
    showing the current instruction while the terminal waits for /
    validates a face (icon + big readable text)."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setFixedHeight(170)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 24, 32, 40)
        outer.setSpacing(0)
        outer.addStretch()

        row = QHBoxLayout()
        row.setSpacing(16)
        row.addStretch()

        self.iconLabel = QLabel("🙂")
        self.iconLabel.setStyleSheet("font-size:44px;")

        self.statusLabel = QLabel("Hadapkan wajah ke kamera")
        self.statusLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.statusLabel.setStyleSheet(
            f"font-size:{Theme.Font.status}px; font-weight:700; color:{Theme.Colors.text};"
        )

        row.addWidget(self.iconLabel)
        row.addWidget(self.statusLabel)
        row.addStretch()

        outer.addLayout(row)

    def setState(self, state: AppState, message: str | None = None):
        icon, defaultText = STATE_CONFIG.get(state, ("🙂", ""))
        self.iconLabel.setText(icon)
        self.statusLabel.setText(message or defaultText)

    def paintEvent(self, event):
        painter = QPainter(self)

        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0.0, QColor(6, 16, 28, 0))
        gradient.setColorAt(0.5, QColor(6, 16, 28, 160))
        gradient.setColorAt(1.0, QColor(6, 16, 28, 225))
        painter.fillRect(self.rect(), gradient)

        super().paintEvent(event)
