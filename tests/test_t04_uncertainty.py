"""T04 - FR06: empty and below-threshold detections give the uncertainty message, never 'clear'."""
from visionaid.description_builder import DescriptionBuilder
from visionaid.message_provider import MessageProvider
from visionaid.models import Detection


def test_empty_detections():
    assert DescriptionBuilder(0.6).build([], 640) == MessageProvider.NO_OBJECT


def test_below_threshold_detections():
    dets = [Detection("chair", 0.59, (0, 0, 10, 10)), Detection("cup", 0.2, (300, 0, 320, 10))]
    assert DescriptionBuilder(0.6).build(dets, 640) == MessageProvider.NO_OBJECT


def test_never_claims_path_is_clear():
    text = DescriptionBuilder(0.6).build([], 640).lower()
    assert "does not mean the path is clear" in text
    assert "path is clear." not in text.replace("does not mean the path is clear.", "")
    assert "safe" not in text
