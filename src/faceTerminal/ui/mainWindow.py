from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QMainWindow

from faceTerminal.config.theme import Theme
from faceTerminal.ui.widgets.cameraView import CameraView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.settings = QSettings(
            "GITRONIK",
            "FaceTerminal",
        )

        self.setWindowTitle("Face Terminal")
        # self.settings.clear()

        self.buildUi()
        self.applyTheme()
        self.restoreWindowState()

    def buildUi(self):

        # The camera view fills the entire window; every screen (idle
        # wallpaper, camera chrome, server/result card) is an overlay
        # layer it manages internally -- no boxy panels/margins.
        self.cameraView = CameraView()
        self.setCentralWidget(self.cameraView)

    def applyTheme(self):

        self.setStyleSheet(
            f"""
            QMainWindow {{
                background: {Theme.Colors.background};
            }}

            QWidget {{
                font-family: "{Theme.Font.family}";
            }}

            QLabel {{
                color: {Theme.Colors.text};
                font-size: {Theme.Font.normal}px;
            }}

            QFrame#cameraView {{
                background: {Theme.Colors.surface};
            }}
            """
        )

    def restoreWindowState(self):

        geometry = self.settings.value("geometry")

        if geometry:
            self.restoreGeometry(geometry)
        else:
            self.resize(420, 800)

    def closeEvent(self, event):

        self.settings.setValue(
            "geometry",
            self.saveGeometry(),
        )

        super().closeEvent(event)
