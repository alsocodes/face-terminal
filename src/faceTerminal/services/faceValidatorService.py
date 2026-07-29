from faceTerminal.models.faceResult import FaceResult


class FaceValidatorService:
    MIN_CONFIDENCE = 0.75
    MIN_FACE_SIZE = 180

    def validate(
        self,
        faces: list[FaceResult],
    ) -> list[FaceResult]:

        validFaces: list[FaceResult] = []

        for face in faces:
            if face.confidence < self.MIN_CONFIDENCE:
                continue

            if face.width < self.MIN_FACE_SIZE or face.height < self.MIN_FACE_SIZE:
                continue

            validFaces.append(face)

        if not validFaces:
            return []

        bestFace = max(
            validFaces,
            key=lambda face: face.area * face.confidence,
        )

        bestFace.selected = True

        return validFaces
