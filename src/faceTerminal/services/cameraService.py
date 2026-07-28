import cv2
from PySide6.QtCore import QThread, Signal


class CameraService(QThread):
    frameReady = Signal(object)

    def __init__(self, cameraIndex=0):
        super().__init__()

        self.cameraIndex = cameraIndex
        self.running = False

    def run(self):

        camera = cv2.VideoCapture(self.cameraIndex)

        if not camera.isOpened():
            print("Cannot open camera")
            return

        self.running = True

        while self.running:
            success, frame = camera.read()

            if not success:
                continue

            self.frameReady.emit(frame)

        camera.release()

    def stop(self):

        self.running = False
        self.wait()
