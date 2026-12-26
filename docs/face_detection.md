# Phát hiện khuôn mặt và điểm mốc (`face_detection.py`)

## 1. Tổng quan

Module tìm khuôn mặt trong khung hình và trả về **478 điểm mốc** dưới dạng tọa độ pixel. Đây là đầu vào cho `eye_detection.py`.

```mermaid
flowchart LR
    A[Khung hình BGR] --> B[Đổi sang RGB] --> C[MediaPipe] --> D[Đổi sang pixel] --> E[478 điểm x, y]
```

Module không tính EAR và không kết luận buồn ngủ.

## 2. Cơ sở lý thuyết

### 2.1. Phát hiện mặt và điểm mốc

- **Phát hiện khuôn mặt** trả lời: mặt nằm ở đâu trong ảnh?
- **Ước lượng điểm mốc** trả lời: mắt, mũi, miệng, đường viền mặt nằm ở đâu trong vùng đó?

MediaPipe thực hiện cả hai bằng các mô hình đã huấn luyện sẵn. Khi xử lý video, nó có thể **theo dõi** mặt từ khung hình trước, thay vì phát hiện lại từ đầu.

### 2.2. Tọa độ chuẩn hóa và tọa độ pixel

MediaPipe trả về tọa độ chuẩn hóa, thường trong khoảng 0 đến 1. Module đổi sang pixel:

```
x = làm tròn(lm.x × chiều_rộng)
y = làm tròn(lm.y × chiều_cao)
```

Sau đó giá trị được giới hạn trong khung ảnh: `0 ≤ x ≤ rộng - 1`, `0 ≤ y ≤ cao - 1`.

Ví dụ với ảnh 640 × 480, điểm `(0.5, 0.25)` thành `(320, 120)`.

### 2.3. Không gian màu

OpenCV lưu ảnh theo thứ tự **BGR**, còn MediaPipe cần **RGB**. `process` tự chuyển đổi, nên nơi gọi cứ truyền ảnh đọc từ OpenCV.

### 2.4. Các ngưỡng tin cậy

| Tham số | Ý nghĩa | Mặc định |
|---|---|---|
| `min_detection_confidence` | Độ tin cậy tối thiểu để chấp nhận một khuôn mặt | `0.5` |
| `min_tracking_confidence` | Độ tin cậy tối thiểu để tiếp tục theo dõi | `0.5` |
| `max_num_faces` | Số mặt tối đa cần tìm | `1` |

Ngưỡng cao giảm nhận nhầm nhưng dễ mất mặt. Ngưỡng thấp thì ngược lại.

## 3. Cài đặt trong code

### 3.1. Hai backend

| Backend | Điều kiện dùng | Đặc điểm |
|---|---|---|
| `solutions` | Có `mp.solutions.face_mesh` | Chạy chế độ video, có theo dõi |
| `tasks` | Không có `mp.solutions.face_mesh` | Dùng `FaceLandmarker`, chế độ `IMAGE`, cần file model |

Ở backend `tasks`, chế độ `IMAGE` xử lý từng khung hình độc lập, nên `min_tracking_confidence` gần như không có tác dụng.

Với `tasks`, nếu chưa có `models/face_landmarker.task`, module tự tải về trong lần chạy đầu (cần mạng). File được tải vào tên tạm rồi mới đổi tên, tránh để lại file dở dang khi tải lỗi.

### 3.2. Lớp `FaceDetector`

| Thành phần | Chức năng |
|---|---|
| `process(frame)` | Trả về danh sách 478 điểm của mặt đầu tiên, hoặc `None` |
| `get_bounding_box(landmarks)` | Trả về `(x_min, y_min, x_max, y_max)`, hoặc `None` |
| `draw(frame, landmarks, draw_bbox, draw_eyes)` | Vẽ điểm mốc, điểm mắt và khung mặt |
| `backend` | Cho biết backend đang dùng |
| `close()` | Giải phóng tài nguyên |

`process` trả về `None` khi khung hình rỗng hoặc không tìm thấy mặt.

`draw` **vẽ trực tiếp lên ảnh gốc**. Nếu cần giữ ảnh sạch, truyền `frame.copy()`. Màu vẽ: điểm mốc xanh lá, điểm mắt vàng, khung mặt xanh dương nhạt.

Ngưỡng mặc định được đọc từ `config.py` nếu có.

### 3.3. Cách dùng

```python
with FaceDetector() as detector:
    landmarks = detector.process(frame)
    if landmarks is not None:
        detector.draw(frame, landmarks)
```

Khối `with` tự gọi `close()`.

### 3.4. Chạy thử với webcam

```bash
python src/face_detection.py
```

Màn hình hiện điểm mốc, số điểm và FPS. Nhấn `Q` hoặc `ESC` để thoát. Cần có `camera.py`.

## 4. Kiểm thử

```bash
python -m unittest tests/test_camera.py -v
```

Cần **webcam thật**.

| Test | Kiểm tra |
|---|---|
| `test_camera_open_read_30_frames_and_release` | Mở webcam, đọc 30 khung hình, đóng đúng cách |
| `test_face_detector_processes_real_webcam_frames` | Xử lý 30 khung hình; nếu thấy mặt thì tọa độ phải nằm trong ảnh |

Test thứ hai **vẫn đạt khi không phát hiện được mặt nào**. Cần xem dòng `detected=.../30` được in ra.

## 5. Hạn chế

### 5.1. Hạn chế của phương pháp

- Thiếu sáng, ngược sáng làm phát hiện kém ổn định.
- Mặt quay nhiều hoặc bị che (khẩu trang, kính râm, tay) làm điểm mốc sai.
- Mặt ở xa camera cho ít pixel, điểm mốc kém chính xác.
- Chạy mô hình ở mỗi khung hình tốn tài nguyên trên máy yếu.

### 5.2. Hạn chế của code

- **Chỉ trả về mặt đầu tiên**, kể cả khi `max_num_faces > 1`. Mặt đó chưa chắc là người lái.
- **Bỏ tọa độ độ sâu (z)**, nên khó ước lượng góc đầu chính xác.
- **Làm tròn về số nguyên** gây sai số nhỏ, có ảnh hưởng đến EAR khi mắt nhỏ trên ảnh.
- **Gọi `process` sau `close()`** sẽ gây lỗi.
- **File model tải về không được kiểm tra toàn vẹn.**
- **Chỉ số mắt khai báo lặp** ở đây và trong `eye_detection.py`.
