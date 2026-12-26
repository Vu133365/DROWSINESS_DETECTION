"""Lưu ảnh, video demo và nhật ký kết quả vào thư mục results/."""

import csv
import time
from datetime import datetime
from pathlib import Path

import cv2

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
VIDEO_FPS = 20.0


class Recorder:
    def __init__(self, results_dir=RESULTS_DIR):
        self.image_dir = Path(results_dir) / "images"
        self.video_dir = Path(results_dir) / "videos"
        self.image_dir.mkdir(parents=True, exist_ok=True)
        self.video_dir.mkdir(parents=True, exist_ok=True)
        self.log_path = Path(results_dir) / "ket_qua.csv"
        self.writer = None
        self.video_start = 0.0
        self.frames_written = 0
        self.last_status = None

    @staticmethod
    def _timestamp():
        return datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]

    def save_image(self, frame, label="anh"):
        path = self.image_dir / f"{label}_{self._timestamp()}.jpg"
        if cv2.imwrite(str(path), frame):
            print(f"\n[LUU ANH] {path}")
            return path
        print(f"\n[LOI] Khong luu duoc anh: {path}")
        return None

    def toggle_video(self, frame):
        if self.writer is not None:
            self.stop_video()
            return
        path = self.video_dir / f"demo_{self._timestamp()}.mp4"
        h, w = frame.shape[:2]
        writer = cv2.VideoWriter(
            str(path), cv2.VideoWriter_fourcc(*"mp4v"), VIDEO_FPS, (w, h))
        if not writer.isOpened():
            print("\n[LOI] Khong tao duoc file video.")
            return
        self.writer = writer
        self.video_start = time.time()
        self.frames_written = 0
        print(f"\n[QUAY VIDEO] {path}")

    def write_video(self, frame):
        if self.writer is None:
            return
        # Lặp khung hình khi máy chạy chậm, để video phát đúng tốc độ thật
        target = int((time.time() - self.video_start) * VIDEO_FPS) + 1
        while self.frames_written < target:
            self.writer.write(frame)
            self.frames_written += 1

    def stop_video(self):
        if self.writer is not None:
            self.writer.release()
            self.writer = None
            print("\n[INFO] Da luu video.")

    def log_status(self, status, ear, frame):
        """Ghi một dòng mỗi khi trạng thái đổi; tự chụp ảnh khi buồn ngủ."""
        if status == self.last_status:
            return
        self.last_status = status
        image = ""
        if status == "BUON_NGU":
            saved = self.save_image(frame, "buon_ngu")
            image = saved.name if saved else ""
        try:
            new_file = not self.log_path.exists()
            with open(self.log_path, "a", newline="", encoding="utf-8-sig") as f:
                out = csv.writer(f)
                if new_file:
                    out.writerow(["thoi_gian", "trang_thai", "EAR", "anh"])
                out.writerow([
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    status, "" if ear is None else f"{ear:.3f}", image,
                ])
        except PermissionError:
            print("\n[LOI] Hay dong file ket_qua.csv (dang mo trong Excel).")

    def close(self):
        self.stop_video()