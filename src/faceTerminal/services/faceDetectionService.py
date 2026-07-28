from faceTerminal.models.faceResult import FaceResult


class FaceDetectionService:
    def detect(self, frame):

        height, width = frame.shape[:2]

        return [
            FaceResult(
                x=width // 2 - 120,
                y=height // 2 - 160,
                width=240,
                height=320,
                confidence=0.98,
                selected=True,
            )
        ]
