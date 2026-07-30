import cv2
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QImage,
    QPainter,
    QPen,
    QPixmap,
)
from PySide6.QtWidgets import QFrame

from faceTerminal.config.theme import Theme
from faceTerminal.models.appState import AppState
from faceTerminal.ui.widgets.bottomInstructionBar import BottomInstructionBar
from faceTerminal.ui.widgets.idleScreen import IdleScreen
from faceTerminal.ui.widgets.serverOverlay import ServerOverlay
from faceTerminal.ui.widgets.topBarOverlay import TopBarOverlay


class CameraView(QFrame):
    """Full-screen video surface. Also hosts and positions every overlay
    layer (idle wallpaper, top chrome, bottom instructions, server /
    result card) so the whole terminal screen lives in one place.
    """

    def __init__(self):
        super().__init__()

        self.setObjectName("cameraView")

        self.pixmap = QPixmap()
        self.faces = []
        self.state = AppState.IDLE
        self.showGuide = False

        self.idleScreen = IdleScreen(self)
        self.topBarOverlay = TopBarOverlay(self)
        self.bottomBar = BottomInstructionBar(self)
        self.serverOverlay = ServerOverlay(self)

        self.idleScreen.hide()
        self.topBarOverlay.hide()
        self.bottomBar.hide()
        self.serverOverlay.hide()

    # -- video frame -----------------------------------------------------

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

    # -- device identity, delegated to the overlays that show it --------

    def setDeviceId(self, deviceId: str):
        self.idleScreen.setDeviceId(deviceId)
        self.topBarOverlay.setDeviceId(deviceId)

    def setOnline(self, online: bool):
        self.idleScreen.setOnline(online)
        self.topBarOverlay.setOnline(online)

    # -- state machine -----------------------------------------------------

    def applyState(self, state: AppState, message: str | None = None):
        self.state = state

        isIdle = state == AppState.IDLE
        isChrome = state in (AppState.WAITING_FACE, AppState.READY)
        isServer = state in (AppState.VERIFYING, AppState.SUCCESS, AppState.FAILED)

        self.idleScreen.setVisible(isIdle)
        self.topBarOverlay.setVisible(not isIdle)
        self.bottomBar.setVisible(isChrome)

        if isChrome:
            self.bottomBar.setState(state, message)

        if not isServer:
            self.serverOverlay.hideOverlay()

        self.showGuide = isChrome
        self.update()

        if isIdle:
            self.idleScreen.raise_()
        else:
            self.topBarOverlay.raise_()
            self.bottomBar.raise_()

    def startSending(self):
        self.serverOverlay.showSending()
        self.topBarOverlay.raise_()

    def showResult(
        self,
        success: bool,
        imageBytes: bytes | None,
        message: str,
        no: str | None,
        name: str | None,
    ):
        self.serverOverlay.showResult(success, imageBytes, message, no, name)
        self.topBarOverlay.raise_()

    # -- layout -----------------------------------------------------------

    def resizeEvent(self, event):
        super().resizeEvent(event)

        rect = self.rect()

        self.idleScreen.setGeometry(rect)
        self.topBarOverlay.setGeometry(0, 0, rect.width(), self.topBarOverlay.height())
        self.bottomBar.setGeometry(
            0,
            rect.height() - self.bottomBar.height(),
            rect.width(),
            self.bottomBar.height(),
        )
        self.serverOverlay.setGeometry(rect)

    # -- painting -----------------------------------------------------------

    def paintEvent(self, event):
        super().paintEvent(event)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        if not self.pixmap.isNull():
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

            if self.showGuide:
                for face in self.faces:
                    ready = face.stable and face.quality
                    baseColor = (
                        Theme.Colors.success if ready else Theme.Colors.waitingFace
                    )
                    color = QColor(baseColor)
                    color.setAlpha(170)

                    pen = QPen(color, 3, Qt.PenStyle.DashLine)
                    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
                    painter.setPen(pen)
                    painter.setBrush(Qt.BrushStyle.NoBrush)

                    painter.drawRoundedRect(
                        int(offsetX + face.x * scaleX),
                        int(offsetY + face.y * scaleY),
                        int(face.width * scaleX),
                        int(face.height * scaleY),
                        18,
                        18,
                    )
                # for face in self.faces:
                #     ready = face.stable and face.quality
                #     color = QColor(
                #         Theme.Colors.success if ready else Theme.Colors.waitingFace
                #     )

                #     painter.setPen(QPen(color, 4))
                #     painter.setBrush(Qt.BrushStyle.NoBrush)

                #     painter.drawRoundedRect(
                #         int(offsetX + face.x * scaleX),
                #         int(offsetY + face.y * scaleY),
                #         int(face.width * scaleX),
                #         int(face.height * scaleY),
                #         18,
                #         18,
                #     )

        # Soft oval guide shown while no face is locked on yet
        if self.showGuide and not self.faces:
            self._drawGuide(painter)

    def _drawGuide(self, painter: QPainter):
        w, h = self.width(), self.height()

        guideW = min(w, h) * 0.48
        guideH = guideW * 1.3
        cx, cy = w / 2, h / 2 - 30

        rect = QRectF(cx - guideW / 2, cy - guideH / 2, guideW, guideH)
        guideColor = QColor(Theme.Colors.waitingFace)
        guideColor.setAlpha(150)

        painter.setPen(QPen(QColor(Theme.Colors.waitingFace), 3, Qt.PenStyle.DashLine))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(rect)
