# Tài liệu Thành viên 2 – Camera và Nhận diện khuôn mặt

## 1. Phạm vi phụ trách
- `src/camera.py`: Khởi tạo webcam, đọc khung hình BGR theo thời gian thực, lật gương (`flip=True`), giải phóng tài nguyên.
- `src/face_detection.py`: Nhận diện khuôn mặt bằng MediaPipe và trích xuất 478 điểm landmark theo tọa độ pixel `(x, y)` để bàn giao cho Thành viên 3 (`src/eye_detection.py`) và Thành viên 1 (`src/main.py`).
- `tests/test_camera.py`: Kiểm thử thực tế với webcam vật lý.

> **Lưu ý về model MediaPipe:** Với `mediapipe >= 0.10.30` / `1.5.0` (không còn `mp.solutions`), `FaceDetector` tự động chuyển sang `mediapipe.tasks.python.vision.FaceLandmarker` và dùng file `models/face_landmarker.task` (tự tải một lần từ Google Storage nếu chưa có).

---

## 2. Hợp đồng giao tiếp (API Contract)

### 2.1. `src/camera.py` — `class Camera`
Khớp đúng chữ ký trong `src/main.py`:

```python
from camera import Camera

cam = Camera(camera_index=0, width=1280, height=720)
if cam.open():
    frame = cam.read()   # np.ndarray (H, W, 3) BGR hoặc None nếu lỗi
    cam.release()
```

- `open() -> bool`: Mở webcam (ưu tiên `cv2.CAP_DSHOW` trên Windows, fallback sang backend mặc định).
- `read() -> np.ndarray | None`: Trả về frame BGR (đã lật ngang nếu `flip=True`) hoặc `None` nếu chưa mở / đọc lỗi.
- `release() -> None`: Đóng webcam và giải phóng thiết bị.
- `is_opened() -> bool`: Kiểm tra trạng thái webcam.

### 2.2. `src/face_detection.py` — `class FaceDetector`
Khớp đúng chữ ký trong `src/main.py` và bàn giao cho Thành viên 3 (`src/eye_detection.py`):

```python
from face_detection import FaceDetector

detector = FaceDetector()
landmarks = detector.process(frame)  # list[tuple[int, int]] (478 điểm) hoặc None
detector.draw(frame, landmarks)      # Vẽ landmark, mắt và bounding box lên frame
detector.close()
```

- **`process(frame)`**:
  - Trả về `list[tuple[int, int]]` gồm **478 điểm `(x, y)`** tính bằng pixel (đã kẹp trong `[0, width - 1]` và `[0, height - 1]`) khi phát hiện được khuôn mặt.
  - Trả về `None` khi không thấy khuôn mặt hoặc `frame` rỗng/`None`.
- **`draw(frame, landmarks)`**:
  - Vẽ toàn bộ landmark màu xanh lá, 12 điểm quanh 2 mắt màu vàng và bounding box màu xanh dương, trả về `frame`.
- **`get_bounding_box(landmarks)`**:
  - Trả về `(x_min, y_min, x_max, y_max)` hoặc `None`.

### 2.3. Chỉ số Landmark hai mắt bàn giao cho Thành viên 3 (`eye_detection.py`)
Trong danh sách 478 điểm `landmarks` do `FaceDetector.process(frame)` trả về, Thành viên 3 sử dụng 6 điểm cho mỗi mắt theo công thức EAR:

- **Mắt trái (`LEFT_EYE_INDICES`)**: `[33, 160, 158, 133, 153, 144]`
- **Mắt phải (`RIGHT_EYE_INDICES`)**: `[362, 385, 387, 263, 373, 380]`

Thứ tự tương ứng với công thức EAR chuẩn:
$$\text{EAR} = \frac{\|p_1 - p_5\| + \|p_2 - p_4\|}{2 \cdot \|p_0 - p_3\|}$$

---

## 3. Cách chạy thử độc lập (Local Test)

Từ thư mục gốc của dự án (sau khi kích hoạt `.venv` và cài `requirements.txt`):

```powershell
# 1. Test mở webcam trực tiếp (nhấn Q hoặc ESC để thoát)
python src/camera.py

# 2. Test nhận diện khuôn mặt + vẽ 478 landmarks (nhấn Q hoặc ESC để thoát)
python src/face_detection.py

# 3. Chạy unit test với webcam thật
python -m unittest tests/test_camera.py -v
```
