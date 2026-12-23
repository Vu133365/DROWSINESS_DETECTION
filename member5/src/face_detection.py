"""Face & 478-landmark detection module for Member 2.

Provides ``FaceDetector`` matching the group interface in ``src/main.py``:
- ``FaceDetector(...)``
- ``process(frame) -> list[tuple[int, int]] | None``
- ``draw(frame, landmarks) -> np.ndarray``

Supports both legacy ``mp.solutions.face_mesh`` and modern
``mediapipe.tasks.python.vision.FaceLandmarker`` (auto-selected at runtime).
"""

from __future__ import annotations

import os
import sys
import time
import urllib.request
from pathlib import Path
from typing import List, Optional, Tuple

import cv2
import mediapipe as mp
import numpy as np

LandmarkList = List[Tuple[int, int]]
BBox = Tuple[int, int, int, int]

# Standard 6-point EAR indices in MediaPipe 468/478-landmark topology
# (shared with Member 3's eye_detection.py).
LEFT_EYE_INDICES = (33, 160, 158, 133, 153, 144)
RIGHT_EYE_INDICES = (362, 385, 387, 263, 373, 380)

FACE_LANDMARKER_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "face_landmarker/face_landmarker/float16/1/face_landmarker.task"
)
DEFAULT_MODEL_PATH = (
    Path(__file__).resolve().parent.parent / "models" / "face_landmarker.task"
)


def _load_face_defaults() -> tuple[float, float, int]:
    """Load face detection defaults from config.py if available."""
    try:
        import config  # When running from src/
    except ImportError:
        try:
            from src import config  # When running from repo root
        except ImportError:
            config = None

    min_det = getattr(config, "MIN_DETECTION_CONFIDENCE", 0.5)
    min_trk = getattr(config, "MIN_TRACKING_CONFIDENCE", 0.5)
    max_faces = getattr(config, "MAX_NUM_FACES", 1)
    return float(min_det), float(min_trk), int(max_faces)


def _ensure_landmarker_model(model_path: Path) -> Path:
    """Download face_landmarker.task once if it is not present locally."""
    if model_path.is_file() and model_path.stat().st_size > 0:
        return model_path

    model_path.parent.mkdir(parents=True, exist_ok=True)
    print(
        f"[INFO] Dang tai model MediaPipe FaceLandmarker ve: {model_path}\n"
        "[LUU Y] Nho commit file model nay len GitHub de cac thanh vien khac chay offline."
    )
    tmp_path = model_path.with_suffix(".task.tmp")
    try:
        urllib.request.urlretrieve(FACE_LANDMARKER_MODEL_URL, tmp_path)
        os.replace(tmp_path, model_path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise
    return model_path


class FaceDetector:
    """Detect a face and extract pixel (x, y) landmarks using MediaPipe."""

    def __init__(
        self,
        min_detection_confidence: Optional[float] = None,
        min_tracking_confidence: Optional[float] = None,
        max_num_faces: Optional[int] = None,
        model_path: Optional[str | Path] = None,
    ) -> None:
        def_det, def_trk, def_max = _load_face_defaults()
        self.min_detection_confidence = (
            def_det if min_detection_confidence is None else float(min_detection_confidence)
        )
        self.min_tracking_confidence = (
            def_trk if min_tracking_confidence is None else float(min_tracking_confidence)
        )
        self.max_num_faces = def_max if max_num_faces is None else int(max_num_faces)
        self.model_path = Path(model_path) if model_path is not None else DEFAULT_MODEL_PATH

        self._backend: str = ""
        self._face_mesh = None
        self._landmarker = None

        if hasattr(mp, "solutions") and hasattr(mp.solutions, "face_mesh"):
            self._backend = "solutions"
            self._face_mesh = mp.solutions.face_mesh.FaceMesh(
                static_image_mode=False,
                max_num_faces=self.max_num_faces,
                refine_landmarks=True,
                min_detection_confidence=self.min_detection_confidence,
                min_tracking_confidence=self.min_tracking_confidence,
            )
        else:
            from mediapipe.tasks import python as mp_python
            from mediapipe.tasks.python import vision

            resolved_model = _ensure_landmarker_model(self.model_path)
            options = vision.FaceLandmarkerOptions(
                base_options=mp_python.BaseOptions(
                    model_asset_path=str(resolved_model)
                ),
                running_mode=vision.RunningMode.IMAGE,
                num_faces=self.max_num_faces,
                min_face_detection_confidence=self.min_detection_confidence,
                min_face_presence_confidence=self.min_detection_confidence,
                min_tracking_confidence=self.min_tracking_confidence,
            )
            self._backend = "tasks"
            self._landmarker = vision.FaceLandmarker.create_from_options(options)

    @property
    def backend(self) -> str:
        """Return active MediaPipe backend ('solutions' or 'tasks')."""
        return self._backend

    def process(self, frame: np.ndarray) -> Optional[LandmarkList]:
        """Detect face landmarks on a BGR frame.

        Returns a list of ``(x, y)`` pixel coordinates (478 points) for the
        first detected face, or ``None`` if no face is found.
        """
        if frame is None or frame.size == 0:
            return None

        height, width = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        if self._backend == "solutions":
            results = self._face_mesh.process(rgb)
            if not results.multi_face_landmarks:
                return None
            raw_landmarks = results.multi_face_landmarks[0].landmark
        else:
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            results = self._landmarker.detect(mp_image)
            if not results.face_landmarks:
                return None
            raw_landmarks = results.face_landmarks[0]

        landmarks: LandmarkList = []
        for lm in raw_landmarks:
            x = min(max(int(round(lm.x * width)), 0), width - 1)
            y = min(max(int(round(lm.y * height)), 0), height - 1)
            landmarks.append((x, y))
        return landmarks

    @staticmethod
    def get_bounding_box(landmarks: LandmarkList) -> Optional[BBox]:
        """Compute (x_min, y_min, x_max, y_max) bounding box from landmarks."""
        if not landmarks:
            return None
        xs = [pt[0] for pt in landmarks]
        ys = [pt[1] for pt in landmarks]
        return min(xs), min(ys), max(xs), max(ys)

    def draw(
        self,
        frame: np.ndarray,
        landmarks: Optional[LandmarkList],
        draw_bbox: bool = True,
        draw_eyes: bool = True,
    ) -> np.ndarray:
        """Draw face landmarks, eye keypoints, and bounding box onto frame."""
        if frame is None or not landmarks:
            return frame

        for x, y in landmarks:
            cv2.circle(frame, (x, y), 1, (0, 220, 0), -1)

        if draw_eyes:
            eye_indices = LEFT_EYE_INDICES + RIGHT_EYE_INDICES
            num_landmarks = len(landmarks)
            for idx in eye_indices:
                if idx < num_landmarks:
                    cv2.circle(frame, landmarks[idx], 2, (0, 255, 255), -1)

        if draw_bbox:
            bbox = self.get_bounding_box(landmarks)
            if bbox is not None:
                x1, y1, x2, y2 = bbox
                cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 200, 0), 2)

        return frame

    def close(self) -> None:
        """Release underlying MediaPipe resources."""
        if self._face_mesh is not None:
            self._face_mesh.close()
            self._face_mesh = None
        if self._landmarker is not None:
            self._landmarker.close()
            self._landmarker = None

    def __enter__(self) -> "FaceDetector":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()


def _run_standalone_demo() -> None:
    """Standalone demo combining Camera and FaceDetector."""
    try:
        from camera import Camera
    except ImportError:
        from src.camera import Camera

    cam = Camera()
    if not cam.open():
        print(f"[LOI] Khong mo duoc webcam index {cam.camera_index}.")
        sys.exit(1)

    detector = FaceDetector()
    print(
        f"[OK] FaceDetector san sang (backend={detector.backend}). "
        "Nhan Q hoac ESC de thoat."
    )

    prev_time = time.time()
    fps = 0.0

    try:
        while True:
            frame = cam.read()
            if frame is None:
                print("[CANH BAO] Khong doc duoc frame tu webcam.")
                break

            landmarks = detector.process(frame)

            now = time.time()
            dt = now - prev_time
            if dt > 0:
                inst = 1.0 / dt
                fps = inst if fps == 0.0 else (0.9 * fps + 0.1 * inst)
            prev_time = now

            if landmarks is not None:
                detector.draw(frame, landmarks)
                status = f"Face OK | Landmarks: {len(landmarks)} | FPS: {fps:.1f}"
                color = (0, 255, 0)
            else:
                status = f"No Face | FPS: {fps:.1f}"
                color = (0, 0, 255)

            cv2.putText(
                frame, status, (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2
            )
            cv2.imshow("Face Detection Test (Q/ESC to quit)", frame)

            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break
    finally:
        detector.close()
        cam.release()
        cv2.destroyAllWindows()
        print("[INFO] Da dong FaceDetector va webcam.")


if __name__ == "__main__":
    _run_standalone_demo()
