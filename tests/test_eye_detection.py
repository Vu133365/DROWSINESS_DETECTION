"""Tests for eye detection module (to be added)."""
"""Tests for eye detection module."""
import sys
import unittest
from pathlib import Path

# Them thu muc src vao sys.path de import duoc eye_detection
SRC_DIR = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC_DIR))

from eye_detection import (
    EAR_THRESHOLD,
    LEFT_EYE_INDICES,
    RIGHT_EYE_INDICES,
    detect_eyes,
    eye_aspect_ratio,
)


def make_mock_landmarks(open_eye=True):
    """Tao danh sach 478 diem landmark gia lap de test."""
    landmarks = [(0, 0)] * 478

    if open_eye:
        # Mat mo: chieu cao lon (EAR ~ 0.6)
        eye_points = [(0, 0), (1, 3), (3, 3), (10, 0), (3, -3), (1, -3)]
    else:
        # Mat nham: chieu cao nho (EAR ~ 0.05)
        eye_points = [(0, 0), (1, 0.25), (3, 0.25), (10, 0), (3, -0.25), (1, -0.25)]

    for idx, pt in zip(LEFT_EYE_INDICES, eye_points):
        landmarks[idx] = pt
    for idx, pt in zip(RIGHT_EYE_INDICES, eye_points):
        landmarks[idx] = pt

    return landmarks


class TestEyeDetection(unittest.TestCase):
    def test_ear_open_eye(self):
        points = [(0, 0), (1, 3), (3, 3), (10, 0), (3, -3), (1, -3)]
        ear = eye_aspect_ratio(points)
        self.assertGreater(ear, EAR_THRESHOLD)
        self.assertAlmostEqual(ear, 0.6, places=2)

    def test_ear_closed_eye(self):
        points = [(0, 0), (1, 0.5), (3, 0.5), (10, 0), (3, -0.5), (1, -0.5)]
        ear = eye_aspect_ratio(points)
        self.assertLess(ear, EAR_THRESHOLD)
        self.assertAlmostEqual(ear, 0.1, places=2)

    def test_ear_zero_width(self):
        # 2 khoe mat trung nhau -> khong bi loi chia cho 0
        points = [(5, 5), (5, 6), (5, 6), (5, 5), (5, 4), (5, 4)]
        self.assertEqual(eye_aspect_ratio(points), 0.0)

    def test_detect_eyes_none(self):
        self.assertIsNone(detect_eyes(None))
        self.assertIsNone(detect_eyes([]))

    def test_detect_eyes_open_and_closed(self):
        res_open = detect_eyes(make_mock_landmarks(open_eye=True))
        self.assertIsNotNone(res_open)
        self.assertFalse(res_open["closed"])
        self.assertEqual(len(res_open["left_eye"]), 6)
        self.assertEqual(len(res_open["right_eye"]), 6)

        res_closed = detect_eyes(make_mock_landmarks(open_eye=False))
        self.assertIsNotNone(res_closed)
        self.assertTrue(res_closed["closed"])


if __name__ == "__main__":
    unittest.main()