import cv2
from PySide6.QtCore import Qt
from PySide6.QtGui import (
    QColor,
    QImage,
    QPainter,
    QPen,
    QPixmap,
)
from PySide6.QtWidgets import QFrame


class CameraView(QFrame):
    def __init__(self):
        super().__init__()

        self.setObjectName("cameraView")

        self.pixmap = QPixmap()

        self.faces = []

    def setFrame(self, frame):

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB,
        )

        h, w, c = rgb.shape

        image = QImage(
            rgb.data,
            w,
            h,
            c * w,
            QImage.Format.Format_RGB888,
        ).copy()

        self.pixmap = QPixmap.fromImage(image)

        self.update()

    def setFaces(self, faces):

        self.faces = faces

        self.update()

    def paintEvent(self, event):

        super().paintEvent(event)

        if self.pixmap.isNull():
            return

        painter = QPainter(self)

        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        scaled = self.pixmap.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            Qt.TransformationMode.SmoothTransformation,
        )

        offsetX = (self.width() - scaled.width()) // 2
        offsetY = (self.height() - scaled.height()) // 2

        painter.drawPixmap(
            offsetX,
            offsetY,
            scaled,
        )

        scaleX = scaled.width() / self.pixmap.width()
        scaleY = scaled.height() / self.pixmap.height()

        for face in self.faces:
            color = QColor("#00B8CC") if face.selected else QColor("#777777")

            painter.setPen(
                QPen(
                    color,
                    3,
                )
            )

            painter.drawRect(
                int(offsetX + face.x * scaleX),
                int(offsetY + face.y * scaleY),
                int(face.width * scaleX),
                int(face.height * scaleY),
            )
