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

RESET_DELAY_MS = 3000
ERR_RESET_DELAY_MS = 1000
DEBUG_RESULT = AppState.VERIFYING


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

        # if DEBUG_RESULT == AppState.SUCCESS:
        #     self.setState(AppState.SUCCESS)
        #     self.window.cameraView.showResult(
        #         True,
        #         None,
        #         "Selamat datang kembali, monggo melebet! Selamat bekerja dengan giat jangan malas",
        #         "K1937377101",
        #         "M ALI SHODIKIN",
        #     )
        #     self.cameraService.start()
        #     return

        # if DEBUG_RESULT == AppState.FAILED:
        #     self.setState(AppState.FAILED)
        #     self.window.cameraView.showResult(
        #         False, None, "Silakan coba lagi", None, None
        #     )
        #     self.cameraService.start()

        #     return

        self.setState(AppState.WAITING_FACE)

        self.cameraService.start()

    def stop(self):

        self.cameraService.stop()

    def setState(
        self,
        state: AppState,
        message: str | None = None,
    ):
        """Single place that drives which overlay layer is shown."""

        self.state = state

        self.window.cameraView.applyState(state, message)

    def reset(self):

        self.faceSmootherService.reset()
        self.faceStabilityService.reset()

        self.window.cameraView.setFaces([])

        self.setState(AppState.WAITING_FACE)

    def onFrameReady(
        self,
        frame,
    ):

        if self.state == AppState.IDLE:
            return

        # Freeze detection pipeline while verifying / showing a result
        if self.state in (AppState.VERIFYING, AppState.SUCCESS, AppState.FAILED):
            self.window.cameraView.setFrame(frame)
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
            self.setState(AppState.WAITING_FACE, "Hadapkan wajah ke kamera")

        elif not faces[0].stable:
            self.setState(AppState.WAITING_FACE, "Diam sebentar...")

        elif not faces[0].quality:
            self.setState(AppState.WAITING_FACE, faces[0].qualityMessage)

        else:
            self.setState(AppState.READY, "Wajah siap diverifikasi")

        # prosess
        if (
            self.state == AppState.READY
            and faces
            and faces[0].stable
            and faces[0].quality
        ):
            jpeg = self.captureService.capture(frame, faces[0])

            self.setState(AppState.VERIFYING, "Memverifikasi wajah...")
            self.window.cameraView.startSending()

            result = self.apiService.verifyFace(
                passportNo="K764262593",
                image=jpeg,
            )

            print(result)

            if result.get("statusCode") == 200:
                message = result.get("message") or "Selamat datang!"

                self.setState(AppState.SUCCESS, "Akses Diterima")
                self.window.cameraView.showResult(
                    True, jpeg, message, "1234", "Nama Pekerja"
                )

                QTimer.singleShot(
                    RESET_DELAY_MS,
                    self.reset,
                )

            else:
                message = result.get("message") or "Silakan coba lagi"

                self.setState(AppState.FAILED, "Akses Ditolak")
                self.window.cameraView.showResult(False, jpeg, message, None, None)

                QTimer.singleShot(
                    ERR_RESET_DELAY_MS,
                    self.reset,
                )
