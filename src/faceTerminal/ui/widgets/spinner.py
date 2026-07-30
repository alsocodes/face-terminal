from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from faceTerminal.config.theme import Theme


class Spinner(QWidget):
    """A minimal rotating-arc spinner, drawn with QPainter (no assets)."""

    def __init__(self, size: int = 72, color: str | None = None, parent=None):
        super().__init__(parent)

        self.setFixedSize(size, size)
        self._angle = 0
        self._color = color or Theme.Colors.verifying

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)

    def setColor(self, color: str):
        self._color = color
        self.update()

    def start(self):
        self._timer.start(16)

    def stop(self):
        self._timer.stop()

    def _tick(self):
        self._angle = (self._angle + 7) % 360
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # faint track
        track = QPen(QColor(255, 255, 255, 35))
        track.setWidth(6)
        painter.setPen(track)
        rect = self.rect().adjusted(6, 6, -6, -6)
        painter.drawEllipse(rect)

        # moving arc
        pen = QPen(QColor(self._color))
        pen.setWidth(6)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawArc(rect, self._angle * 16, 110 * 16)
