"""ObjectDetector: pretrained YOLO model on the device (FR02, NFR02, NFR06)."""
from pathlib import Path
from typing import Callable, List, Optional

from .models import AppError, Detection

# Supported categories for the first version (5 evaluated in NFR02 + a few extra).
SUPPORTED_LABELS = {
    "person", "chair", "cup", "bottle", "laptop",
    "couch", "bed", "dining table", "tv", "cell phone", "book",
}


class ModelLoadError(Exception):
    error = AppError.MODEL_LOAD_FAILED


class ObjectDetector:
    def __init__(self, model_path: str = "models/yolov8n.pt", threshold: float = 0.60,
                 model_factory: Optional[Callable] = None):
        self.model_path = model_path
        self.threshold = threshold
        self._factory = model_factory or self._default_model
        self._model = None

    @staticmethod
    def _default_model(path):
        if not Path(path).exists():
            raise FileNotFoundError(path)
        from ultralytics import YOLO
        return YOLO(path)

    def load(self):
        """Load once at start-up so the first Describe is fast (NFR01)."""
        try:
            self._model = self._factory(self.model_path)
        except Exception as exc:
            raise ModelLoadError(str(exc)) from exc

    def detect(self, frame) -> List[Detection]:
        if self._model is None:
            self.load()
        results = self._model(frame, conf=self.threshold, verbose=False)
        detections: List[Detection] = []
        for r in results:
            names = r.names
            for box in r.boxes:
                label = names[int(box.cls[0])]
                score = float(box.conf[0])
                if label in SUPPORTED_LABELS and score >= self.threshold:
                    x1, y1, x2, y2 = (float(v) for v in box.xyxy[0])
                    detections.append(Detection(label, score, (x1, y1, x2, y2)))
        return detections
