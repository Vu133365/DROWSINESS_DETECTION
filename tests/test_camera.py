"""Real-webcam integration tests for Member 2 (Camera & FaceDetector).

Run from repo root:
    python -m unittest tests/test_camera.py -v
"""

from __future__ import annotations

import sys
import time
import unittest
from pathlib import Path

import numpy as np

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from camera import Camera
from face_detection import FaceDetector


class TestCameraAndFaceDetection(unittest.TestCase):
    """Verify Camera and FaceDetector against a real physical webcam."""

    def test_camera_open_read_30_frames_and_release(self) -> None:
        cam = Camera()
        opened = cam.open()
        self.assertTrue(opened, "Webcam phai mo duoc (Camera.open() == True)")
        self.assertTrue(cam.is_opened())

        try:
            frames = []
            for _ in range(30):
                frame = cam.read()
                self.assertIsNotNone(frame, "Frame doc tu webcam khong duoc None")
                self.assertIsInstance(frame, np.ndarray)
                self.assertEqual(frame.ndim, 3)
                self.assertGreater(frame.shape[0], 0)
                self.assertGreater(frame.shape[1], 0)
                self.assertGreater(float(frame.mean()), 0.0, "Frame khong duoc den trang")
                frames.append(frame)

            self.assertEqual(len(frames), 30)
        finally:
            cam.release()

        self.assertFalse(cam.is_opened(), "Camera.release() phai dong webcam")
        self.assertIsNone(cam.read(), "Sau release(), Camera.read() phai tra ve None")

    def test_face_detector_processes_real_webcam_frames(self) -> None:
        cam = Camera()
        self.assertTrue(cam.open(), "Webcam phai mo duoc de test FaceDetector")

        detector = FaceDetector()
        try:
            detected_count = 0
            landmark_counts = set()
            total_frames = 30
            start = time.time()

            for _ in range(total_frames):
                frame = cam.read()
                self.assertIsNotNone(frame)
                landmarks = detector.process(frame)
                if landmarks is not None:
                    detected_count += 1
                    landmark_counts.add(len(landmarks))
                    h, w = frame.shape[:2]
                    for x, y in landmarks:
                        self.assertIsInstance(x, int)
                        self.assertIsInstance(y, int)
                        self.assertGreaterEqual(x, 0)
                        self.assertLess(x, w)
                        self.assertGreaterEqual(y, 0)
                        self.assertLess(y, h)
                    bbox = detector.get_bounding_box(landmarks)
                    self.assertIsNotNone(bbox)
                    x1, y1, x2, y2 = bbox
                    self.assertLessEqual(x1, x2)
                    self.assertLessEqual(y1, y2)

                    drawn = detector.draw(frame.copy(), landmarks)
                    self.assertEqual(drawn.shape, frame.shape)

            elapsed = time.time() - start
            fps = total_frames / elapsed if elapsed > 0 else 0.0
            print(
                f"\n[REAL TEST] backend={detector.backend}, "
                f"detected={detected_count}/{total_frames}, "
                f"landmark_counts={sorted(landmark_counts)}, "
                f"avg_fps={fps:.1f}"
            )
        finally:
            detector.close()
            cam.release()


if __name__ == "__main__":
    unittest.main()
