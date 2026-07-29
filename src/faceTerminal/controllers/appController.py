from PySide6.QtCore import QTimer

from faceTerminal.models.appState import AppState
from faceTerminal.services.apiService import ApiService
from faceTerminal.services.cameraService import CameraService
from faceTerminal.services.captureService import CaptureService
from faceTerminal.services.faceDetectionService import FaceDetectionService
from faceTerminal.services.faceQualityService import FaceQualityService
from faceTerminal.services.faceSmootherService import FaceSmootherService
from faceTerminal.services.faceStabilityService import FaceStabilityService
from faceTerminal.services.faceValidatorService import FaceValidatorService


class AppController:
    def __init__(self, window):

        self.window = window

        # self.state = AppState.IDLE
        self.state = AppState.WAITING_FACE

        self.cameraService = CameraService()

        self.faceDetectionService = FaceDetectionService()

        self.cameraService.frameReady.connect(self.onFrameReady)

        self.faceValidatorService = FaceValidatorService()

        self.faceSmootherService = FaceSmootherService()

        self.faceStabilityService = FaceStabilityService()

        self.faceQualityService = FaceQualityService()

        self.captureService = CaptureService()

        self.apiService = ApiService()

        self.detectInterval = 3
        self.frameCounter = 0

    def start(self):

        self.window.footerBar.setStatus("Menunggu QR")

        self.cameraService.start()

    def stop(self):

        self.cameraService.stop()

    def reset(self):
        self.state = AppState.WAITING_FACE
        self.faceSmootherService.reset()
        self.faceStabilityService.reset()

        self.window.cameraView.setFaces([])

    def onFrameReady(
        self,
        frame,
    ):

        if self.state == AppState.IDLE:
            return

        self.frameCounter += 1

        faces = []

        #
        # YOLO hanya jalan setiap N frame
        #
        if self.frameCounter % self.detectInterval == 0:
            faces = self.faceDetectionService.detect(frame)

            faces = self.faceValidatorService.validate(faces)

            if faces:
                smoothFace = self.faceSmootherService.smooth(faces[0])

                if smoothFace:
                    faces = [smoothFace]

            else:
                self.faceSmootherService.reset()

        else:
            if self.faceSmootherService.lastFace:
                faces = [self.faceSmootherService.lastFace]

        if faces:
            smoothFace = self.faceSmootherService.smooth(faces[0])

            stableFace = self.faceStabilityService.update(smoothFace)

            if stableFace:
                qualityFace = self.faceQualityService.evaluate(
                    frame,
                    stableFace,
                )
                faces = [qualityFace]

        else:
            self.faceStabilityService.reset()

        self.window.cameraView.setFaces(faces)
        self.window.cameraView.setFrame(frame)

        if not faces:
            self.window.footerBar.setStatus("Hadapkan wajah ke kamera")

        elif not faces[0].stable:
            self.window.footerBar.setStatus("Diam sebentar...")

        elif not faces[0].quality:
            self.window.footerBar.setStatus(faces[0].qualityMessage)

        # else:
        #     self.window.footerBar.setStatus("Wajah siap diverifikasi")

        # prosess
        if (
            self.state == AppState.WAITING_FACE
            and faces
            and faces[0].stable
            and faces[0].quality
        ):
            self.state = AppState.VERIFYING

            self.window.footerBar.setStatus("Memverifikasi...")

            jpeg = self.captureService.capture(frame, faces[0])

            result = self.apiService.verifyFace(
                passportNo="K764262593",
                image=jpeg,
            )

            print(result)
            if result["statusCode"] == 200:
                self.state = AppState.SUCCESS
                self.window.footerBar.setStatus("Akses Diterima")
                QTimer.singleShot(
                    5000,
                    self.reset,
                )

            else:
                self.state = AppState.FAILED
                self.window.footerBar.setStatus("Akses Ditolak")

                QTimer.singleShot(
                    5000,
                    self.reset,
                )
