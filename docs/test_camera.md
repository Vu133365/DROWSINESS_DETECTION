# Kiểm thử camera và nhận diện mặt (`test_camera.py`)

## 1. Tổng quan

File kiểm tra hai thành phần `Camera` và `FaceDetector` trên **webcam thật**, gồm 2 test.

```mermaid
flowchart LR
    A[Webcam thật] --> B[Camera<br>test 1 và 2]
    B --> C[FaceDetector<br>test 2]
```

## 2. Cơ sở lý thuyết

### 2.1. Unit test và integration test

| Loại | Đặc điểm | Ví dụ trong dự án |
|---|---|---|
| Unit test | Kiểm tra một phần riêng, dùng dữ liệu giả | `test_eye_detection.py`, `test_drowsiness.py` |
| Integration test | Kiểm tra nhiều phần chạy cùng nhau, với thiết bị thật | `test_camera.py` |

Integration test phát hiện được lỗi phần cứng và ghép nối, nhưng kết quả phụ thuộc môi trường (webcam, ánh sáng, người ngồi trước máy).

### 2.2. Phép khẳng định (assertion)

`unittest` đánh giá test bằng các lệnh `assert`. Một lệnh sai thì test **không đạt**.

| Lệnh | Ý nghĩa |
|---|---|
| `assertTrue`, `assertFalse` | Điều kiện đúng hoặc sai |
| `assertIsNone`, `assertIsNotNone` | Giá trị là hoặc không là `None` |
| `assertEqual` | Hai giá trị bằng nhau |
| `assertGreater`, `assertLess` | Lớn hơn, nhỏ hơn |

### 2.3. Giải phóng tài nguyên

Webcam chỉ nên được một chương trình giữ tại một thời điểm. Test dùng `try/finally` để gọi `release()` kể cả khi có assertion thất bại.

## 3. Nội dung các test

### 3.1. `test_camera_open_read_30_frames_and_release`

1. Mở webcam và xác nhận đã mở.
2. Đọc 30 khung hình. Mỗi khung phải:
   - không phải `None`, là mảng NumPy;
   - có 3 chiều, chiều cao và rộng lớn hơn 0;
   - không đen hoàn toàn (giá trị trung bình lớn hơn 0).
3. Đóng webcam.
4. Xác nhận `is_opened()` là `False` và `read()` trả về `None`.

### 3.2. `test_face_detector_processes_real_webcam_frames`

1. Mở webcam, tạo `FaceDetector`.
2. Xử lý 30 khung hình.
3. Nếu phát hiện mặt, kiểm tra:
   - tọa độ là số nguyên và nằm trong ảnh;
   - khung bao hợp lệ (`x1 ≤ x2`, `y1 ≤ y2`);
   - vẽ xong ảnh giữ nguyên kích thước.
4. In backend, số khung phát hiện được, số điểm mốc và FPS.
5. Đóng detector và webcam.

## 4. Cách chạy

Chạy từ thư mục gốc:

```bash
python -m unittest tests/test_camera.py -v
```

Trước khi chạy:

- Cắm webcam và đóng các ứng dụng đang dùng nó (Zoom, Teams).
- Ngồi trước camera, đủ sáng.
- Nếu dùng backend `tasks` mà chưa có file model, lần đầu cần mạng.

## 5. Đọc kết quả

Dòng in ra có dạng:

```
[REAL TEST] backend=..., detected=.../30, landmark_counts=[...], avg_fps=...
```

| Giá trị | Cách hiểu |
|---|---|
| `backend` | `solutions` hoặc `tasks` |
| `detected` | Càng gần 30 càng tốt; `0` nghĩa là không nhận được mặt |
| `landmark_counts` | Kỳ vọng `[478]` |
| `avg_fps` | Tốc độ của cả vòng lặp đọc, nhận diện và kiểm tra, không riêng nhận diện |

## 6. Lỗi thường gặp

| Hiện tượng | Nguyên nhân có thể | Cách xử lý |
|---|---|---|
| Webcam không mở được | Đang bị ứng dụng khác dùng, chưa cấp quyền, sai chỉ số camera | Đóng ứng dụng, cấp quyền, kiểm tra cấu hình |
| Khung hình đen | Nắp camera đang đóng hoặc camera đang khởi động | Mở nắp, chạy lại |
| `detected=0/30` | Thiếu sáng, mặt ngoài khung | Chỉnh ánh sáng và vị trí |
| `ModuleNotFoundError` | Thiếu thư viện hoặc sai cấu trúc thư mục | Cài thư viện, giữ mã trong `src/` |

## 7. Hạn chế

- **Test nhận diện vẫn đạt khi `detected=0`.**
- **Không kiểm tra đúng 478 điểm**, chỉ in ra.
- **Không kiểm tra vị trí điểm mốc có đúng** trên mắt hay không.
- **Không có ngưỡng FPS**, máy chậm vẫn đạt.
- **Không tự bỏ qua khi thiếu webcam**, test sẽ thất bại trên máy chủ CI.
- **Nếu `FaceDetector()` lỗi khi khởi tạo**, `cam.release()` không được gọi vì lệnh tạo nằm ngoài khối `try`.

