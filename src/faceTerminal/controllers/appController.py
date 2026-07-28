from faceTerminal.services.cameraService import CameraService
from faceTerminal.services.faceDetectionService import FaceDetectionService


class AppController:
    def __init__(self, window):

        self.window = window

        self.cameraService = CameraService()

        self.faceDetectionService = FaceDetectionService()

        self.cameraService.frameReady.connect(self.onFrameReady)

    def start(self):

        self.window.footerBar.setStatus("Menunggu QR")

        self.cameraService.start()

    def stop(self):

        self.cameraService.stop()

    def onFrameReady(self, frame):

        faces = self.faceDetectionService.detect(frame)

        self.window.cameraView.setFaces(faces)

        self.window.cameraView.setFrame(frame)
