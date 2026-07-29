from enum import Enum


class AppState(Enum):
    IDLE = "idle"

    WAITING_FACE = "waitingFace"

    READY = "ready"

    VERIFYING = "verifying"

    SUCCESS = "success"

    FAILED = "failed"
