import sys

from PySide6.QtWidgets import QApplication

from faceTerminal.controllers.appController import AppController
from faceTerminal.ui.mainWindow import MainWindow


class FaceTerminalApp:
    def __init__(self):

        self.qtApp = QApplication(sys.argv)

        self.qtApp.setApplicationName("Face Terminal")
        self.qtApp.setOrganizationName("GITRONIK")

        self.mainWindow = MainWindow()

        self.controller = AppController(self.mainWindow)

    def run(self):
        self.controller.start()

        self.mainWindow.show()

        try:
            sys.exit(self.qtApp.exec())
        finally:
            self.controller.stop()
