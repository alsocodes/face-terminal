import time

from faceTerminal.models.faceResult import FaceResult


class FaceStabilityService:
    def __init__(self):

        self.lastFace: FaceResult | None = None

        self.startTime = 0.0

        self.maxMove = 15

        self.requiredDuration = 0.5

    def reset(self):

        self.lastFace = None
        self.startTime = 0.0

    def update(
        self,
        face: FaceResult | None,
    ) -> FaceResult | None:

        if face is None:
            self.reset()

            return None

        now = time.time()

        if self.lastFace is None:
            self.lastFace = face
            self.startTime = now

            return face

        moveX = abs(face.x - self.lastFace.x)
        moveY = abs(face.y - self.lastFace.y)

        if moveX > self.maxMove or moveY > self.maxMove:
            self.lastFace = face
            self.startTime = now

            return face

        if now - self.startTime >= self.requiredDuration:
            face.stable = True

        self.lastFace = face

        return face
