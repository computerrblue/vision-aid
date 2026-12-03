"""T01 - FR02, NFR02: ObjectDetector keeps only supported labels above the threshold."""
import pytest

from visionaid.object_detector import ObjectDetector
from tests.fakes import FakeYolo


def test_detector_filters_unsupported_and_low_score():
    boxes = [(56, 0.88, (10, 10, 100, 200)),    # chair  -> keep
             (2, 0.95, (300, 10, 400, 200)),    # car    -> unsupported, drop
             (41, 0.40, (450, 10, 500, 60))]    # cup    -> below threshold, drop
    d = ObjectDetector(threshold=0.60, model_factory=lambda p: FakeYolo(boxes))
    d.load()
    out = d.detect(frame=None)
    assert len(out) == 1 and out[0].label == "chair" and out[0].score == pytest.approx(0.88)
