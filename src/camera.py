"""Webcam capture module for Member 2 (Camera & Face Detection).

Provides the ``Camera`` class matching the group interface in ``src/main.py``:
- ``Camera(camera_index=..., width=..., height=...)``
- ``open() -> bool``
- ``read() -> np.ndarray | None``
- ``release() -> None``
"""

from __future__ import annotations

import os
import sys
import time
from typing import Optional

import cv2
import numpy as np


def _load_camera_defaults() -> tuple[int, int, int, int]:
    """Load camera defaults from config.py if available, else return fallbacks."""
    try:
        import config  # When running from src/
    except ImportError:
        try:
            from src import config  # When running from repo root
        except ImportError:
            config = None

    camera_index = getattr(config, "CAMERA_INDEX", 0)
    width = getattr(config, "FRAME_WIDTH", 1280)
    height = getattr(config, "FRAME_HEIGHT", 720)
    fps = getattr(config, "CAMERA_FPS", 30)
    return int(camera_index), int(width), int(height), int(fps)


class Camera:
    """Wrapper around OpenCV VideoCapture for reading webcam frames."""

    def __init__(
        self,
        camera_index: Optional[int] = None,
        width: Optional[int] = None,
        height: Optional[int] = None,
        fps: Optional[int] = None,
        flip: bool = True,
    ) -> None:
        default_index, default_width, default_height, default_fps = _load_camera_defaults()
        self.camera_index = default_index if camera_index is None else int(camera_index)
        self.width = default_width if width is None else int(width)
        self.height = default_height if height is None else int(height)
        self.fps = default_fps if fps is None else int(fps)
        self.flip = bool(flip)
        self._cap: Optional[cv2.VideoCapture] = None

    def open(self) -> bool:
        """Open the webcam and apply resolution/FPS settings."""
        if self.is_opened():
            return True

        # On Windows, CAP_DSHOW avoids slow MSMF initialization on many webcams.
        if os.name == "nt":
            cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
            if not cap.isOpened():
                cap.release()
                cap = cv2.VideoCapture(self.camera_index)
        else:
            cap = cv2.VideoCapture(self.camera_index)

        if not cap.isOpened():
            cap.release()
            self._cap = None
            return False

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        cap.set(cv2.CAP_PROP_FPS, self.fps)
        # Warm up 2 frames so cold-start black frames on Windows DSHOW are discarded.
        for _ in range(2):
            cap.grab()
        self._cap = cap
        return True

    def is_opened(self) -> bool:
        """Return True if the underlying VideoCapture is currently open."""
        return self._cap is not None and self._cap.isOpened()

    def read(self) -> Optional[np.ndarray]:
        """Read a single BGR frame from the webcam, or return None on failure."""
        if not self.is_opened():
            return None

        ok, frame = self._cap.read()
        if not ok or frame is None or frame.size == 0:
            return None

        if self.flip:
            frame = cv2.flip(frame, 1)
        return frame

    def release(self) -> None:
        """Release the webcam resource."""
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    def __enter__(self) -> "Camera":
        if not self.open():
            raise RuntimeError(f"Khong mo duoc webcam index {self.camera_index}.")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.release()


def _run_standalone_preview() -> None:
    """Standalone webcam preview for testing Camera directly."""
    cam = Camera()
    if not cam.open():
        print(f"[LOI] Khong mo duoc webcam index {cam.camera_index}.")
        sys.exit(1)

    print("[OK] Camera da mo. Nhan Q hoac ESC de thoat.")
    prev_time = time.time()
    fps = 0.0

    try:
        while True:
            frame = cam.read()
            if frame is None:
                print("[CANH BAO] Khong doc duoc frame tu webcam.")
                break

            now = time.time()
            dt = now - prev_time
            if dt > 0:
                inst = 1.0 / dt
                fps = inst if fps == 0.0 else (0.9 * fps + 0.1 * inst)
            prev_time = now

            h, w = frame.shape[:2]
            cv2.putText(
                frame,
                f"Camera {w}x{h} | FPS: {fps:.1f}",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
            )
            cv2.imshow("Camera Test (Q/ESC to quit)", frame)

            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break
    finally:
        cam.release()
        cv2.destroyAllWindows()
        print("[INFO] Da dong webcam.")


if __name__ == "__main__":
    _run_standalone_preview()
