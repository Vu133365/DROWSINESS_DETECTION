"""Tests for drowsiness logic (to be added)."""

import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from drowsiness import DrowsinessDetector


class TestDrowsiness(unittest.TestCase):
    def setUp(self):
        self.detector = DrowsinessDetector(ear_threshold=0.22, drowsy_time_threshold=1.5)
        self.detector.alert_system = mock.Mock()

    def step(self, ear, now):
        with mock.patch("time.time", return_value=now):
            return self.detector.update(ear)[0]

    def test_closed_long_enough(self):
        self.assertEqual(self.step(0.1, 10.0), "WARNING")
        self.assertEqual(self.step(0.1, 11.6), "DROWSY")

    def test_open_or_no_face_resets(self):
        for ear in (0.3, None):
            self.step(0.1, 10.0)
            self.assertEqual(self.step(ear, 11.0), "NORMAL")
            self.assertEqual(self.step(0.1, 12.0), "WARNING")
            self.step(0.3, 13.0)


if __name__ == "__main__":
    unittest.main()
