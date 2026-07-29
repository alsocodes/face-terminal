import cv2

from faceTerminal.models.faceResult import FaceResult


class FaceQualityService:
    MIN_FACE_SIZE = 180
    MIN_BRIGHTNESS = 60
    MIN_BLUR_SCORE = 50

    def evaluate(
        self,
        frame,
        face: FaceResult,
    ) -> FaceResult:

        #
        # ukuran wajah
        #

        if face.width < self.MIN_FACE_SIZE or face.height < self.MIN_FACE_SIZE:
            face.quality = False
            face.qualityMessage = "Dekatkan wajah"

            return face

        #
        # crop
        #

        crop = frame[
            face.y : face.y + face.height,
            face.x : face.x + face.width,
        ]

        if crop.size == 0:
            face.quality = False
            face.qualityMessage = "Wajah tidak valid"

            return face

        #
        # brightness
        #

        gray = cv2.cvtColor(
            crop,
            cv2.COLOR_BGR2GRAY,
        )

        brightness = gray.mean()

        if brightness < self.MIN_BRIGHTNESS:
            face.quality = False
            face.qualityMessage = "Kurang cahaya"

            return face

        #
        # blur
        #

        # blur = cv2.Laplacian(
        #     gray,
        #     cv2.CV_64F,
        # ).var()

        # if blur < self.MIN_BLUR_SCORE:
        #     face.quality = False
        #     face.qualityMessage = "Wajah blur"

        #     return face

        #
        # frame boundary
        #

        frameHeight, frameWidth = frame.shape[:2]

        if (
            face.x < 5
            or face.y < 5
            or face.x + face.width > frameWidth - 5
            or face.y + face.height > frameHeight - 5
        ):
            face.quality = False
            face.qualityMessage = "Posisikan wajah di tengah"

            return face

        face.quality = True
        face.qualityMessage = "OK"

        return face
