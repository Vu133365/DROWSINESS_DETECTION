"""Entry point for the drowsiness detection system."""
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
import numpy as np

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
        NO_FACE_RESET_SECONDS,
    )
    from camera import Camera
    from face_detection import FaceDetector
    from eye_detection import (
        EyeDetector,
        LEFT_EYE_INDICES,
        RIGHT_EYE_INDICES,
    )
    from drowsiness import DrowsinessDetector
    from alert import AlertManager
    from recorder import Recorder
except ImportError as exc:
    print("\n[THIEU MODULE / SAI TEN HAM]")
    print(f"Chi tiet: {exc}")
    print("Hay dam bao cac file trong src/ co dung cac class va method")
    print("duoc mo ta trong dau file main.py.")
    print("Cac module camera, face_detection, eye_detection,")
    print("drowsiness va alert hien co the van chua duoc thanh vien hoan thanh.\n")
    raise


def is_facing_camera(landmarks):
    """False nếu quay mặt sang bên: mũi (1) lệch hẳn về một mép mặt (234, 454)."""
    nose_x = landmarks[1][0]
    left_x, right_x = landmarks[234][0], landmarks[454][0]
    width = right_x - left_x
    if width == 0:
        return True
    return 0.25 <= (nose_x - left_x) / width <= 0.75


# Dưới ngưỡng này coi là mắt bị kính râm che (chỉnh theo số "Eye/skin")
SUNGLASSES_RATIO = 0.8


def eye_skin_ratio(frame, landmarks):
    """Độ sáng vùng ngay dưới hai mắt chia cho độ sáng hai bên má."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    def brightness(x1, y1, x2, y2):
        x1, y1, x2, y2 = (max(int(v), 0) for v in (x1, y1, x2, y2))
        area = gray[y1:y2, x1:x2]
        return float(np.median(area)) if area.size else 0.0

    under_eyes = 0.0
    for indices in (LEFT_EYE_INDICES, RIGHT_EYE_INDICES):
        xs = [landmarks[i][0] for i in indices]
        ys = [landmarks[i][1] for i in indices]
        w = max(xs) - min(xs)
        cy = sum(ys) / len(ys)
        under_eyes += brightness(min(xs), cy + 0.3 * w, max(xs), cy + 0.6 * w)

    r = max(abs(landmarks[454][0] - landmarks[234][0]) // 20, 2)
    cheeks = sum(
        brightness(x - r, y - r, x + r, y + r)
        for x, y in (landmarks[50], landmarks[280])
    )
    return under_eyes / cheeks if cheeks > 0 else 1.0


# Mắt thật có con ngươi đen và lòng trắng nên độ tương phản cao hơn tròng kính
SUNGLASSES_CONTRAST = 0.6


def eye_contrast(frame, landmarks):
    """Độ tương phản (sáng nhất - tối nhất) / trung vị trong vùng hai mắt."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    values = []
    for indices in (LEFT_EYE_INDICES, RIGHT_EYE_INDICES):
        xs = [int(landmarks[i][0]) for i in indices]
        ys = [int(landmarks[i][1]) for i in indices]
        half = int((max(xs) - min(xs)) * 0.2)
        cy = sum(ys) // len(ys)
        area = gray[max(cy - half, 0):cy + half, max(min(xs), 0):max(xs)]
        if area.size:
            low, mid, high = np.percentile(area, (5, 50, 95))
            values.append((high - low) / max(mid, 1.0))
    return float(sum(values) / len(values)) if values else 1.0


def draw_status(frame, ear_data, is_drowsy, fps=None, face_lost=False,
                covered=False):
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
    if face_lost:
        status = "LOI: KHONG NHAN DIEN DUOC KHUON MAT"
        color = (0, 0, 255)
    if covered:
        status = "LOI: MAT BI CHE, HAY THAO KINH RAM"
        color = (0, 0, 255)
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
    print("Drowsiness Detection System - project scaffold ready")
    """Khởi tạo module và chạy vòng lặp webcam."""
    camera = Camera(
        camera_index=CAMERA_INDEX,
        width=FRAME_WIDTH,
        height=FRAME_HEIGHT,
    )
    face_detector = FaceDetector()
    eye_detector = EyeDetector()
    drowsiness_detector = DrowsinessDetector(
        ear_threshold=EAR_THRESHOLD,
        drowsy_time_threshold=CLOSED_EYE_SECONDS,
    )
    # Dùng chung một AlertSystem để không phát hai còi cùng lúc
    alert_manager = AlertManager(drowsiness_detector.alert_system)

    if not camera.open():
        print(
            f"[LOI] Khong mo duoc webcam index {CAMERA_INDEX}. "
            "Hay kiem tra webcam hoac doi CAMERA_INDEX trong config.py."
        )
        return

    print("[OK] He thong da khoi dong.")
    print("Nhan Q hoac ESC de thoat.")
    print("Nhan S de chup anh, R de bat/tat quay video.")
    recorder = Recorder()

    previous_time = time.time()
    fps = 0.0
    face_lost_since = None
    covered = False
    covered_since = None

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

            face_ok = landmarks is not None and is_facing_camera(landmarks)

            # Báo lỗi nếu mất khuôn mặt liên tục quá NO_FACE_RESET_SECONDS
            if face_ok:
                face_lost_since = None
            elif face_lost_since is None:
                face_lost_since = time.time()
            face_lost = (
                face_lost_since is not None
                and time.time() - face_lost_since >= NO_FACE_RESET_SECONDS
            )

            ratio = eye_skin_ratio(frame, landmarks) if face_ok else None
            contrast = eye_contrast(frame, landmarks) if face_ok else None

            # Chỉ xét kính râm khi mắt đang "mở": nhắm mắt cũng làm giảm
            # tương phản, không được để nó tắt mất cảnh báo buồn ngủ
            if not face_ok:
                covered, covered_since = False, None
            elif eye_detector.calculate(landmarks)["ear"] >= EAR_THRESHOLD:
                if ratio < SUNGLASSES_RATIO and contrast < SUNGLASSES_CONTRAST:
                    if covered_since is None:
                        covered_since = time.time()
                    covered = time.time() - covered_since >= 1.0
                else:
                    covered, covered_since = False, None

            if face_ok and not covered:
                # 2. Tính EAR và trạng thái mắt
                ear_data = eye_detector.calculate(landmarks)

                if ear_data is not None:
                    ear = ear_data.get("ear")
                    # 3. Theo dõi thời gian nhắm mắt
                    status, _, _ = drowsiness_detector.update(ear)
                    is_drowsy = status == "DROWSY"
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
                face_lost,
                covered,
            )

            if ratio is not None:
                cv2.putText(
                    frame, f"Eye/skin: {ratio:.2f}  Contrast: {contrast:.2f}", (20, 200),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1
                )

            # Cho phép module alert vẽ banner cảnh báo riêng
            alert_draw = getattr(alert_manager, "draw", None)
            if callable(alert_draw):
                frame = alert_draw(frame, is_drowsy)

            # Ghi kết quả và video (lưu khung hình đã vẽ thông tin)
            if is_drowsy:
                result = "BUON_NGU"
            elif covered:
                result = "MAT_BI_CHE"
            elif face_lost:
                result = "MAT_KHUON_MAT"
            else:
                result = "BINH_THUONG"
            recorder.log_status(
                result, ear_data["ear"] if ear_data else None, frame)
            recorder.write_video(frame)

            cv2.imshow(WINDOW_NAME, frame)

            key = cv2.waitKey(1) & 0xFF
            if key in EXIT_KEYS:
                break
            if key in (ord("s"), ord("S")):
                recorder.save_image(frame)
            if key in (ord("r"), ord("R")):
                recorder.toggle_video(frame)

    except KeyboardInterrupt:
        print("\n[INFO] Nguoi dung da dung chuong trinh.")
    finally:
        alert_manager.update(False)
        face_detector.close()
        recorder.close()
        camera.release()
        cv2.destroyAllWindows()
        print("[INFO] Da dong webcam va ket thuc chuong trinh.")


if __name__ == "__main__":
    main()
