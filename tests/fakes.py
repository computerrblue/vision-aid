"""Test doubles so server tests run without the YOLO model or a phone camera."""
import cv2
import numpy as np


def jpeg_bytes(width=640, height=480):
    """A real JPEG, like the one the phone sends."""
    ok, buf = cv2.imencode(".jpg", np.zeros((height, width, 3), dtype=np.uint8))
    return buf.tobytes()


class _Tensor(list):
    pass


class FakeBox:
    def __init__(self, cls, conf, xyxy):
        self.cls = _Tensor([cls])
        self.conf = _Tensor([conf])
        self.xyxy = _Tensor([xyxy])


class FakeResult:
    def __init__(self, boxes, names):
        self.boxes = boxes
        self.names = names


class FakeYolo:
    """Mimics ultralytics output shape: results -> r.boxes -> box.cls/conf/xyxy."""
    NAMES = {0: "person", 56: "chair", 41: "cup", 39: "bottle", 63: "laptop", 2: "car"}

    def __init__(self, boxes):
        self.boxes = boxes
        self.calls = 0

    def __call__(self, frame, conf=0.25, verbose=False):
        self.calls += 1
        return [FakeResult([FakeBox(*b) for b in self.boxes], self.NAMES)]
