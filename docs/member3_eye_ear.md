# Tài liệu Thành viên 3 – Tính EAR và Nhận diện mắt mở/nhắm

## 1. Phạm vi phụ trách
- `src/eye_detection.py`: Tính chỉ số **Eye Aspect Ratio (EAR)** từ 6 điểm landmark mỗi mắt do `FaceDetector.process(frame)` (Thành viên 2) trả về, và phân loại trạng thái mắt `OPEN` / `CLOSED`.
- `tests/test_eye_detection.py`: Kiểm thử tự động (unit test) cho các hàm tính EAR và `detect_eyes`.

> **Lưu ý về ngưỡng `EAR_THRESHOLD`:** Giá trị mặc định hiện tại là `0.21`. Thực tế tùy thuộc vào cấu trúc mắt, khoảng cách ngồi và góc webcam, có thể tinh chỉnh lại trong khoảng `0.18 – 0.23` khi tích hợp ở Thành viên 4 (`drowsiness.py`).

---

## 2. Hợp đồng giao tiếp (API Contract)

### 2.1. Hằng số dùng chung
Khớp đúng thứ tự 6 điểm landmark quanh mỗi mắt do Thành viên 2 bàn giao:

- `LEFT_EYE_INDICES = [33, 160, 158, 133, 153, 144]`
- `RIGHT_EYE_INDICES = [362, 385, 387, 263, 373, 380]`
- `EAR_THRESHOLD = 0.21`

### 2.2. Các hàm chính (`src/eye_detection.py`)

```python
from eye_detection import eye_aspect_ratio, detect_eyes

# 1. Tính EAR cho 1 mắt (6 điểm tọa độ pixel)
ear_value = eye_aspect_ratio(points)  # float

# 2. Nhận diện trạng thái 2 mắt từ danh sách 478 landmarks
result = detect_eyes(landmarks, threshold=EAR_THRESHOLD)