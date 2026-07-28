from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
)


class CameraView(QFrame):
    def __init__(self):
        super().__init__()

        self.setObjectName("cameraView")

        self.setSizePolicy(
            QSizePolicy.Expanding,  # type: ignore
            QSizePolicy.Expanding,  # type: ignore
        )

        layout = QVBoxLayout(self)

        self.previewLabel = QLabel("Camera Preview")
        self.previewLabel.setAlignment(Qt.AlignCenter)  # type: ignore

        layout.addWidget(self.previewLabel)

    def setFrame(self, frame):
        # nanti di Part OpenCV
        pass
