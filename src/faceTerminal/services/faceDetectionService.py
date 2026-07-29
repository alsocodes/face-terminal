from ultralytics import YOLO

from faceTerminal.models.faceResult import FaceResult


class FaceDetectionService:
    def __init__(self):

        self.model = YOLO("resources/models/yolov11n-face.pt")

    def detect(self, frame) -> list[FaceResult]:

        results = self.model.predict(
            source=frame,
            conf=0.7,
            verbose=False,
        )

        faces: list[FaceResult] = []

        for result in results:
            if result.boxes is None:  # type: ignore
                continue

            for box in result.boxes:  # type: ignore
                xyxy = box.xyxy.cpu().numpy()  # type: ignore

                if len(xyxy) == 0:
                    continue

                x1, y1, x2, y2 = xyxy[0].astype(int)

                confidence = float(box.conf.item())

                faces.append(
                    FaceResult(
                        x=x1,
                        y=y1,
                        width=x2 - x1,
                        height=y2 - y1,
                        confidence=confidence,
                    )
                )

        if not faces:
            return []

        bestFace = max(
            faces,
            key=lambda face: face.area * face.confidence,
        )

        bestFace.selected = True

        return faces
