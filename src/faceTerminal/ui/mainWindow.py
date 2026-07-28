from PySide6.QtWidgets import (
    QMainWindow,
    QVBoxLayout,
    QWidget,
)

from faceTerminal.ui.widgets.cameraView import CameraView
from faceTerminal.ui.widgets.footerBar import FooterBar
from faceTerminal.ui.widgets.topBar import TopBar


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Face Terminal")

        self.resize(540, 960)

        self.setStyleSheet("""
            QMainWindow{
                background:#121212;
            }

            QLabel{
                color:white;
                font-size:15px;
            }

            QFrame#cameraView{
                background:#222;
                border:2px dashed #444;
                border-radius:10px;
            }
        """)

        self.buildUi()

    def buildUi(self):

        root = QWidget()

        self.setCentralWidget(root)

        layout = QVBoxLayout(root)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        self.topBar = TopBar()
        self.cameraView = CameraView()
        self.footerBar = FooterBar()

        layout.addWidget(
            self.topBar,
        )
        layout.addWidget(self.cameraView, 1)
        layout.addWidget(
            self.footerBar,
        )
