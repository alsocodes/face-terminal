import sys

from PySide6.QtWidgets import QApplication

from faceTerminal.ui.mainWindow import MainWindow


class FaceTerminalApp:
    def __init__(self):
        self.qtApp = QApplication(sys.argv)

        self.qtApp.setApplicationName("Face Terminal")
        self.qtApp.setOrganizationName("Gitronik")

        self.mainWindow = MainWindow()

    def run(self):
        self.mainWindow.show()
        sys.exit(self.qtApp.exec())
