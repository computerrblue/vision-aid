"""T01 - FR02, FR03, NFR02: confidence filter, max three results, order, positions."""
import pytest

from visionaid.description_builder import DescriptionBuilder
from visionaid.models import Detection, Position

W = 600  # image width -> thirds at 200 and 400


def det(label, score, cx):
    return Detection(label, score, (cx - 10, 0, cx + 10, 50))


@pytest.mark.parametrize("cx,expected", [
    (0, Position.LEFT), (199.9, Position.LEFT),
    (200, Position.CENTER),          # boundary 1/3 belongs to center
    (399.9, Position.CENTER),
    (400, Position.RIGHT),           # boundary 2/3 belongs to right
    (600, Position.RIGHT),
])
def test_position_rule_and_boundaries(cx, expected):
    assert DescriptionBuilder.get_position(cx, W) == expected


def test_threshold_filter_keeps_only_060_and_above():
    b = DescriptionBuilder(0.60)
    kept = b.select([det("cup", 0.59, 100), det("chair", 0.60, 300), det("person", 0.95, 500)])
    assert [d.label for d in kept] == ["chair", "person"]


def test_max_three_highest_scores_ordered_left_to_right():
    b = DescriptionBuilder(0.60)
    dets = [det("person", 0.90, 550), det("chair", 0.70, 50), det("cup", 0.65, 300),
            det("bottle", 0.61, 120), det("laptop", 0.99, 250)]
    kept = b.select(dets)
    assert [d.label for d in kept] == ["chair", "laptop", "person"]   # bottle & cup dropped


def test_sentence_format():
    b = DescriptionBuilder(0.60)
    text = b.build([det("chair", 0.8, 50), det("person", 0.9, 300), det("cup", 0.7, 500)], W)
    assert text == "I see a chair on the left, a person in the center and a cup on the right."


def test_article_an():
    assert DescriptionBuilder(0.6).build([det("apple", 0.9, 300)], W) == "I see an apple in the center."
