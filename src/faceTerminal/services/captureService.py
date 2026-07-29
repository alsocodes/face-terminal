import cv2

from faceTerminal.models.faceResult import FaceResult


class CaptureService:
    #
    # Config
    #
    USE_CROP = False

    CROP_MARGIN = 0.20

    JPEG_QUALITY = 90

    def capture(
        self,
        frame,
        face: FaceResult,
    ) -> bytes:

        image = frame

        if self.USE_CROP:
            frameHeight, frameWidth = frame.shape[:2]

            marginX = int(face.width * self.CROP_MARGIN)
            marginY = int(face.height * self.CROP_MARGIN)

            x1 = max(face.x - marginX, 0)
            y1 = max(face.y - marginY, 0)

            x2 = min(
                face.x + face.width + marginX,
                frameWidth,
            )

            y2 = min(
                face.y + face.height + marginY,
                frameHeight,
            )

            image = frame[
                y1:y2,
                x1:x2,
            ]

        success, jpeg = cv2.imencode(
            ".jpg",
            image,
            [
                cv2.IMWRITE_JPEG_QUALITY,
                self.JPEG_QUALITY,
            ],
        )

        if not success:
            raise RuntimeError("Failed to encode image.")

        return jpeg.tobytes()
