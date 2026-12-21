"""
Điểm chạy chính của hệ thống phát hiện và cảnh báo buồn ngủ.

Hợp đồng giao tiếp giữa các module (các thành viên cần giữ đúng tên hàm/lớp):

1) camera.py
   class Camera:
       def __init__(self, camera_index=CAMERA_INDEX, width=FRAME_WIDTH, height=FRAME_HEIGHT)
       def open(self) -> bool
       def read(self): trả về frame (numpy array) hoặc None nếu đọc lỗi
       def release(self) -> None

2) face_detection.py
   class FaceDetector:
       def process(self, frame):
           trả về landmarks hoặc None nếu không tìm thấy khuôn mặt

3) eye_detection.py
   class EyeDetector:
       def calculate(self, landmarks) -> dict hoặc None
       dict cần có: left_ear, right_ear, ear, is_closed
       ear là trung bình EAR hai mắt; is_closed là bool

4) drowsiness.py
   class DrowsinessDetector:
       def update(self, ear, now=None) -> bool
       ear có thể là None khi không nhận diện được mắt
       trả về True khi đã nhắm mắt liên tục đủ CLOSED_EYE_SECONDS

5) alert.py
   class AlertManager:
       def update(self, is_drowsy: bool) -> None
       def draw(self, frame, is_drowsy: bool) -> frame
       update xử lý âm thanh; draw vẽ cảnh báo lên frame.
"""

import sys
import time
from pathlib import Path

import cv2

try:
    from config import (
        CAMERA_INDEX,
        FRAME_WIDTH,
        FRAME_HEIGHT,
        EAR_THRESHOLD,
        CLOSED_EYE_SECONDS,
        WINDOW_NAME,
        SHOW_FPS,
        SHOW_LANDMARKS,
        EXIT_KEYS,
    )
    from camera import Camera
    from face_detection import FaceDetector
    from eye_detection import EyeDetector
    from drowsiness import DrowsinessDetector
    from alert import AlertManager
except ImportError as exc:
    print("\n[THIEU MODULE / SAI TEN HAM]")
    print(f"Chi tiet: {exc}")
    print("Hay dam bao cac file trong src/ co dung cac class va method")
    print("duoc mo ta trong dau file main.py.")
    print("Cac module camera, face_detection, eye_detection,")
    print("drowsiness va alert hien co the van chua duoc thanh vien hoan thanh.\n")
    raise


def draw_status(frame, ear_data, is_drowsy, fps=None):
    """Vẽ thông tin EAR, trạng thái mắt và FPS lên khung hình."""
    if ear_data:
        ear = ear_data.get("ear")
        left_ear = ear_data.get("left_ear")
        right_ear = ear_data.get("right_ear")

        if ear is not None:
            cv2.putText(
                frame, f"EAR: {ear:.3f}", (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2
            )
        if left_ear is not None and right_ear is not None:
            cv2.putText(
                frame, f"Left: {left_ear:.3f}  Right: {right_ear:.3f}",
                (20, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 0), 2
            )

        eye_text = "CLOSED" if ear_data.get("is_closed") else "OPEN"
        cv2.putText(
            frame, f"Eyes: {eye_text}", (20, 95),
            cv2.FONT_HERSHEY_SIMPLEX, 0.65,
            (0, 0, 255) if ear_data.get("is_closed") else (0, 200, 0), 2
        )

    status = "DROWSINESS ALERT!" if is_drowsy else "NORMAL"
    color = (0, 0, 255) if is_drowsy else (0, 200, 0)
    cv2.putText(
        frame, status, (20, 135),
        cv2.FONT_HERSHEY_SIMPLEX, 0.85, color, 2
    )

    if fps is not None:
        cv2.putText(
            frame, f"FPS: {fps:.1f}", (20, 170),
            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1
        )
    return frame


def main():
    """Khởi tạo module và chạy vòng lặp webcam."""
    camera = Camera(
        camera_index=CAMERA_INDEX,
        width=FRAME_WIDTH,
        height=FRAME_HEIGHT,
    )
    face_detector = FaceDetector()
    eye_detector = EyeDetector()
    drowsiness_detector = DrowsinessDetector()
    alert_manager = AlertManager()

    if not camera.open():
        print(
            f"[LOI] Khong mo duoc webcam index {CAMERA_INDEX}. "
            "Hay kiem tra webcam hoac doi CAMERA_INDEX trong config.py."
        )
        return

    print("[OK] He thong da khoi dong.")
    print("Nhan Q hoac ESC de thoat.")

    previous_time = time.time()
    fps = 0.0

    try:
        while True:
            frame = camera.read()
            if frame is None:
                print("[CANH BAO] Khong doc duoc frame tu webcam.")
                break

            # 1. Phát hiện khuôn mặt và lấy landmark
            landmarks = face_detector.process(frame)

            ear_data = None
            is_drowsy = False

            if landmarks is not None:
                # 2. Tính EAR và trạng thái mắt
                ear_data = eye_detector.calculate(landmarks)

                if ear_data is not None:
                    ear = ear_data.get("ear")
                    # 3. Theo dõi thời gian nhắm mắt
                    is_drowsy = drowsiness_detector.update(ear)
                else:
                    drowsiness_detector.update(None)
            else:
                # Không thấy mặt: không tiếp tục cộng thời gian nhắm mắt
                drowsiness_detector.update(None)

            # 4. Cập nhật cảnh báo âm thanh
            alert_manager.update(is_drowsy)

            # 5. Hiển thị trạng thái
            current_time = time.time()
            elapsed = current_time - previous_time
            if elapsed > 0:
                instant_fps = 1.0 / elapsed
                fps = instant_fps if fps == 0 else (0.9 * fps + 0.1 * instant_fps)
            previous_time = current_time

            if SHOW_LANDMARKS and landmarks is not None:
                # Nếu thành viên 2 triển khai draw(frame, landmarks), gọi để vẽ mesh.
                draw_method = getattr(face_detector, "draw", None)
                if callable(draw_method):
                    draw_method(frame, landmarks)

            frame = draw_status(
                frame,
                ear_data,
                is_drowsy,
                fps if SHOW_FPS else None,
            )

            # Cho phép module alert vẽ banner cảnh báo riêng
            alert_draw = getattr(alert_manager, "draw", None)
            if callable(alert_draw):
                frame = alert_draw(frame, is_drowsy)

            cv2.imshow(WINDOW_NAME, frame)

            key = cv2.waitKey(1) & 0xFF
            if key in EXIT_KEYS:
                break

    except KeyboardInterrupt:
        print("\n[INFO] Nguoi dung da dung chuong trinh.")
    finally:
        camera.release()
        cv2.destroyAllWindows()
        print("[INFO] Da dong webcam va ket thuc chuong trinh.")


if __name__ == "__main__":
    main()
