import math
from datetime import datetime

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontMetrics,
    QLinearGradient,
    QPainter,
    QPen,
    QRadialGradient,
)
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from faceTerminal.config.theme import Theme


class StatusDot(QFrame):
    """Small solid circle used as an online/offline indicator."""

    def __init__(self, color: str, size: int = 14):
        super().__init__()

        self._size = size
        self.setFixedSize(size, size)
        self.setColor(color)

    def setColor(self, color: str):
        self.setStyleSheet(
            f"background-color:{color}; border-radius:{self._size // 2}px;"
        )


class BouncingArrow(QWidget):
    """Down chevron that gently bounces to point at the QR scanner
    mounted below the screen."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setFixedHeight(64)
        self.setMinimumWidth(60)

        self.arrowLabel = QLabel("⌄", self)
        self.arrowLabel.setStyleSheet(
            f"font-size:52px; font-weight:900; background:transparent;"
            f"color:{Theme.Colors.waitingFace};"
        )
        self.arrowLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.arrowLabel.adjustSize()

        self._t = 0.0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(30)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._reposition()

    def _tick(self):
        self._t += 0.15
        self._reposition()

    def _reposition(self):
        offset = int(8 * math.sin(self._t))
        x = (self.width() - self.arrowLabel.width()) // 2
        y = (self.height() - self.arrowLabel.height()) // 2 + offset
        self.arrowLabel.move(x, y)


class IdleScreen(QWidget):
    """Standby screen shown before a QR code is scanned.

    Draws a procedural "futuristic" wallpaper (gradient + glow + tech
    grid, no external assets needed) with the device identity / clock
    centered in the upper-middle area and the QR scan instruction
    (with a bouncing down-arrow, since the scanner sits below the
    screen) centered lower down.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(40, 40, 40, 40)
        outer.setSpacing(0)

        outer.addStretch(3)

        # -- Group 1: identity + connection + clock ---------------------
        group1 = QVBoxLayout()
        group1.setSpacing(6)
        group1.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        self.deviceLabel = QLabel("Terminal-01")
        self.deviceLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.deviceLabel.setStyleSheet(
            f"font-size:{Theme.Font.normal}px; font-weight:600; letter-spacing:3px;"
            f"color:{Theme.Colors.textMuted};"
        )

        statusRow = QHBoxLayout()
        statusRow.setSpacing(10)
        statusRowWrap = QWidget()
        statusRowWrap.setLayout(statusRow)

        self.statusDot = StatusDot(Theme.Colors.online, 14)
        self.statusLabel = QLabel("Online")
        self.statusLabel.setStyleSheet(
            f"font-size:{Theme.Font.small}px; font-weight:600; color:{Theme.Colors.text};"
        )
        statusRow.addWidget(self.statusDot)
        statusRow.addWidget(self.statusLabel)

        self.timeLabel = QLabel()
        self.timeLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.timeLabel.setStyleSheet(
            f"font-size:{Theme.Font.huge}px; font-weight:800; color:{Theme.Colors.text};"
            f' font-family:"DejaVu Sans Mono","Consolas",monospace;'
        )

        # Fixed width (based on the widest possible value) so the layout
        # doesn't shift left/right every time a digit changes.
        clockFont = QFont("DejaVu Sans Mono")
        clockFont.setPixelSize(Theme.Font.huge)
        clockFont.setWeight(QFont.Weight.ExtraBold)
        self.timeLabel.setFixedWidth(
            QFontMetrics(clockFont).horizontalAdvance("00:00:00") + 8
        )

        # self.timeLabel = QLabel()
        # self.timeLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # self.timeLabel.setStyleSheet(
        #     f"font-size:{Theme.Font.huge}px; font-weight:800; color:{Theme.Colors.text};"
        # )

        self.dateLabel = QLabel()
        self.dateLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.dateLabel.setStyleSheet(
            f"font-size:{Theme.Font.normal}px; color:{Theme.Colors.textMuted};"
        )

        group1.addWidget(self.deviceLabel, 0, Qt.AlignmentFlag.AlignHCenter)
        group1.addWidget(statusRowWrap, 0, Qt.AlignmentFlag.AlignHCenter)
        group1.addSpacing(14)
        group1.addWidget(self.timeLabel)
        # group1.addWidget(self.timeLabelSec)
        group1.addWidget(self.dateLabel)

        outer.addLayout(group1)

        outer.addSpacing(70)  # jeda antara kelompok identitas & instruksi QR

        # -- Group 2: QR instruction + bouncing arrow --------------------
        group2 = QVBoxLayout()
        group2.setSpacing(14)
        group2.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        self.qrIcon = QLabel("▤")
        self.qrIcon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qrIcon.setStyleSheet(f"font-size:64px; color:{Theme.Colors.waitingFace};")

        self.instructionLabel = QLabel("Pindai QR Code Anda")
        self.instructionLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.instructionLabel.setStyleSheet(
            f"font-size:{Theme.Font.status}px; font-weight:700; color:{Theme.Colors.text};"
        )

        self.instructionSubLabel = QLabel("Arahkan QR Code ke scanner di bawah layar")
        self.instructionSubLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.instructionSubLabel.setStyleSheet(
            f"font-size:{Theme.Font.normal}px; color:{Theme.Colors.textMuted};"
        )

        self.arrow = BouncingArrow()

        group2.addWidget(self.qrIcon, 0, Qt.AlignmentFlag.AlignHCenter)
        group2.addWidget(self.instructionLabel, 0, Qt.AlignmentFlag.AlignHCenter)
        group2.addWidget(self.instructionSubLabel, 0, Qt.AlignmentFlag.AlignHCenter)
        group2.addSpacing(4)
        group2.addWidget(self.arrow, 0, Qt.AlignmentFlag.AlignHCenter)

        outer.addLayout(group2)

        outer.addStretch(4)  # instruksi QR condong ke bawah, dekat posisi scanner fisik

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
        # self.timeLabelSec.setText(now.strftime("%S"))
        self.dateLabel.setText(now.strftime("%A, %d %B %Y"))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect()

        # Base gradient -- deep navy, futuristic
        gradient = QLinearGradient(0, 0, rect.width(), rect.height())
        gradient.setColorAt(0.0, QColor("#0A1B2E"))
        gradient.setColorAt(0.55, QColor(Theme.Colors.surface))
        gradient.setColorAt(1.0, QColor("#081422"))
        painter.fillRect(rect, gradient)

        # Soft glow accents
        glow1 = QRadialGradient(
            rect.width() * 0.12, rect.height() * 0.1, rect.width() * 0.65
        )
        glow1.setColorAt(0.0, QColor(41, 182, 246, 55))
        glow1.setColorAt(1.0, QColor(41, 182, 246, 0))
        painter.fillRect(rect, glow1)

        glow2 = QRadialGradient(
            rect.width() * 0.88, rect.height() * 0.95, rect.width() * 0.7
        )
        glow2.setColorAt(0.0, QColor(41, 182, 246, 35))
        glow2.setColorAt(1.0, QColor(41, 182, 246, 0))
        painter.fillRect(rect, glow2)

        # Faint tech grid
        pen = QPen(QColor(255, 255, 255, 12))
        pen.setWidth(1)
        painter.setPen(pen)

        step = 56
        for x in range(0, rect.width(), step):
            painter.drawLine(x, 0, x, rect.height())
        for y in range(0, rect.height(), step):
            painter.drawLine(0, y, rect.width(), y)

        super().paintEvent(event)
