from PySide6.QtCore import QSettings
from PySide6.QtWidgets import (
    QMainWindow,
    QVBoxLayout,
    QWidget,
)

from faceTerminal.config.theme import Theme
from faceTerminal.ui.widgets.cameraView import CameraView
from faceTerminal.ui.widgets.footerBar import FooterBar
from faceTerminal.ui.widgets.topBar import TopBar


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

        root = QWidget()
        self.setCentralWidget(root)

        layout = QVBoxLayout(root)
        layout.setContentsMargins(
            Theme.Layout.margin,
            Theme.Layout.margin,
            Theme.Layout.margin,
            Theme.Layout.margin,
        )
        layout.setSpacing(Theme.Layout.spacing)

        self.topBar = TopBar()
        self.cameraView = CameraView()
        self.footerBar = FooterBar()

        layout.addWidget(self.topBar, 1)
        layout.addWidget(self.cameraView, 20)
        layout.addWidget(self.footerBar, 2)

    def applyTheme(self):

        self.setStyleSheet(
            f"""
            QMainWindow {{
                background: {Theme.Colors.background};
            }}

            QLabel {{
                color: {Theme.Colors.text};
                font-size: {Theme.Font.normal}px;
            }}

            QFrame#cameraView {{
                background: {Theme.Colors.cameraBackground};
                border: 2px dashed {Theme.Colors.cameraBorder};
                border-radius: {Theme.Layout.radius}px;
            }}
            """
        )

    def restoreWindowState(self):

        geometry = self.settings.value("geometry")

        if geometry:
            self.restoreGeometry(geometry)
        else:
            self.resize(800, 600)

    def closeEvent(self, event):

        self.settings.setValue(
            "geometry",
            self.saveGeometry(),
        )

        super().closeEvent(event)
