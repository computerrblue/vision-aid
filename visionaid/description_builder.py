"""DescriptionBuilder: turns detections into one short sentence (FR03, FR06)."""
from typing import List, Optional

from .models import Detection, Position
from .message_provider import MessageProvider

MAX_OBJECTS = 3


class DescriptionBuilder:
    def __init__(self, threshold: float = 0.60, messages: Optional[MessageProvider] = None):
        self.threshold = threshold
        self.messages = messages or MessageProvider()

    @staticmethod
    def get_position(center_x: float, image_width: int) -> Position:
        """Left / center / right third of the image.
        Boundary rule from the requirements: x = 1/3 -> center, x = 2/3 -> right."""
        if image_width <= 0:
            raise ValueError("image_width must be positive")
        ratio = center_x / image_width
        if ratio < 1 / 3:
            return Position.LEFT
        if ratio < 2 / 3:
            return Position.CENTER
        return Position.RIGHT

    def select(self, detections: List[Detection]) -> List[Detection]:
        """Keep detections >= threshold, top 3 by score, ordered left to right."""
        kept = [d for d in detections if d.score >= self.threshold]
        kept.sort(key=lambda d: d.score, reverse=True)
        kept = kept[:MAX_OBJECTS]
        kept.sort(key=lambda d: d.center_x)
        return kept

    def build(self, detections: List[Detection], image_width: int) -> str:
        kept = self.select(detections)
        if not kept:
            # FR06: uncertainty message, never "the path is clear"
            return self.messages.no_object_message()
        parts = [f"{self._article(d.label)} {d.label} "
                 f"{self.get_position(d.center_x, image_width).value}" for d in kept]
        if len(parts) == 1:
            body = parts[0]
        else:
            body = ", ".join(parts[:-1]) + " and " + parts[-1]
        return f"I see {body}."

    @staticmethod
    def _article(label: str) -> str:
        return "an" if label[:1].lower() in "aeiou" else "a"
