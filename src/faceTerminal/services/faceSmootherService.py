from faceTerminal.models.faceResult import FaceResult


class FaceSmootherService:
    def __init__(self):

        self.lastFace: FaceResult | None = None

        self.alpha = 0.7

    def reset(self):

        self.lastFace = None

    def smooth(
        self,
        face: FaceResult | None,
    ) -> FaceResult | None:

        if face is None:
            self.lastFace = None

            return None

        if self.lastFace is None:
            self.lastFace = face

            return face

        smoothFace = FaceResult(
            x=int(self.alpha * self.lastFace.x + (1 - self.alpha) * face.x),
            y=int(self.alpha * self.lastFace.y + (1 - self.alpha) * face.y),
            width=int(self.alpha * self.lastFace.width + (1 - self.alpha) * face.width),
            height=int(
                self.alpha * self.lastFace.height + (1 - self.alpha) * face.height
            ),
            confidence=face.confidence,
            selected=True,
        )

        self.lastFace = smoothFace

        return smoothFace
