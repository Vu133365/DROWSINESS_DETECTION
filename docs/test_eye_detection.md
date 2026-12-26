# Kiểm thử phát hiện mắt (`test_eye_detection.py`)

## 1. Tổng quan

File kiểm tra công thức EAR và việc phân loại mắt nhắm/mở trong `eye_detection.py`, gồm **5 test**. Không cần webcam hay MediaPipe.

## 2. Cơ sở lý thuyết

### 2.1. Unit test với dữ liệu giả lập

Thay vì dùng khuôn mặt thật, test tự đặt tọa độ các điểm. Nhờ vậy giá trị EAR **tính được trước bằng tay**, rồi so với kết quả của code.

### 2.2. Công thức được kiểm tra

```
EAR = (d(p2, p6) + d(p3, p5)) / (2 × d(p1, p4))
```

### 2.3. So sánh số thực

Số thực trên máy tính có sai số làm tròn, nên test dùng `assertAlmostEqual(..., places=2)`: hai giá trị được coi là bằng nhau nếu hiệu của chúng làm tròn đến 2 chữ số thập phân bằng 0.

### 2.4. Các loại trường hợp

| Loại | Ví dụ trong file |
|---|---|
| Bình thường | Mắt mở, mắt nhắm |
| Đầu vào rỗng | `None`, `[]` |
| Suy biến | Chiều rộng mắt bằng 0 |

## 3. Dữ liệu giả lập

`make_mock_landmarks(open_eye)` tạo 478 điểm `(0, 0)`, rồi gán 6 điểm cho mỗi mắt. Hai mắt nhận **cùng tọa độ**.

| Điểm | Mắt mở | Mắt nhắm |
|---|---|---|
| p1 | (0, 0) | (0, 0) |
| p2 | (1, 3) | (1, 0.25) |
| p3 | (3, 3) | (3, 0.25) |
| p4 | (10, 0) | (10, 0) |
| p5 | (3, -3) | (3, -0.25) |
| p6 | (1, -3) | (1, -0.25) |
| EAR | (6 + 6) / 20 = **0.6** | (0.5 + 0.5) / 20 = **0.05** |

Đầu file, thư mục `src/` được thêm vào `sys.path` để import được module.

## 4. Nội dung các test

| Test | Đầu vào | Kỳ vọng |
|---|---|---|
| `test_ear_open_eye` | Cao 6, rộng 10 | EAR = 0.6 và lớn hơn ngưỡng |
| `test_ear_closed_eye` | Cao 1, rộng 10 | EAR = 0.1 và nhỏ hơn ngưỡng |
| `test_ear_zero_width` | p1 trùng p4 | Trả về `0.0`, không lỗi chia cho 0 |
| `test_detect_eyes_none` | `None`, `[]` | Trả về `None` |
| `test_detect_eyes_open_and_closed` | Dữ liệu giả lập ở mục 3 | Mở thì `closed` là `False`, nhắm thì `True`; mỗi mắt đủ 6 điểm |

## 5. Cách chạy và kết quả

Chạy từ thư mục gốc:

```bash
python -m unittest tests/test_eye_detection.py -v
```

Khi viết tài liệu này, **cả 5 test đều đạt**.

## 6. Hạn chế

- **Chưa test lớp `EyeDetector`**, là giao diện mà `main.py` sử dụng.
- **Hai mắt luôn giống nhau**, nên phép lấy trung bình chưa được kiểm chứng.
- **Chưa test giá trị biên** (EAR đúng bằng ngưỡng).
- **Chưa test danh sách điểm quá ngắn**, hiện sẽ gây `IndexError`.
- **Dữ liệu lý tưởng:** không có nhiễu hay đầu quay, nên test đạt không có nghĩa là nhận diện ngoài thực tế chính xác.



