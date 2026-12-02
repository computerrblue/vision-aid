"""Shared data types (FR02, FR03, FR05, NFR05)."""
from dataclasses import dataclass
from enum import Enum


class Position(Enum):
    LEFT = "on the left"
    CENTER = "in the center"
    RIGHT = "on the right"


class Command(Enum):
    DESCRIBE = "describe"
    REPEAT = "repeat"
    STOP = "stop"
    HELP = "help"
    UNKNOWN = "unknown"


class AppError(Enum):
    PERMISSION_DENIED_CAMERA = "permission_denied_camera"
    PERMISSION_DENIED_MIC = "permission_denied_mic"
    CAMERA_UNAVAILABLE = "camera_unavailable"
    MODEL_LOAD_FAILED = "model_load_failed"
    SPEECH_UNAVAILABLE = "speech_unavailable"
    RECOGNITION_UNAVAILABLE = "recognition_unavailable"
    BAD_IMAGE = "bad_image"
    SERVER_UNAVAILABLE = "server_unavailable"


@dataclass(frozen=True)
class Detection:
    """One detected object. Box is (x1, y1, x2, y2) in pixels."""
    label: str
    score: float
    box: tuple

    @property
    def center_x(self) -> float:
        return (self.box[0] + self.box[2]) / 2.0
