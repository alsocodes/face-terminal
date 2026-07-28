from dataclasses import dataclass


@dataclass
class FaceResult:
    x: int
    y: int

    width: int
    height: int

    confidence: float

    selected: bool = False

    @property
    def area(self) -> int:
        return self.width * self.height
