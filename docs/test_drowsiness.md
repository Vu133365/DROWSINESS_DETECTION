# Kiểm thử logic buồn ngủ (`test_drowsiness.py`)

## 1. Tổng quan

File kiểm tra lớp `DrowsinessDetector`: trạng thái có chuyển đúng theo **EAR** và **thời gian** hay không. Test không cần webcam, khuôn mặt hay còi.

## 2. Cơ sở lý thuyết

### 2.1. Unit test

Unit test kiểm tra một đơn vị mã **tách khỏi phần còn lại**. Ưu điểm là chạy nhanh, kết quả lặp lại được và dễ xác định chỗ sai.

### 2.2. Mock (đối tượng giả)

Mock đứng thay một thành phần thật và ghi lại các lần được gọi. Ở đây `alert_system` được thay bằng `mock.Mock()`, nên khi cập nhật trạng thái không có còi nào kêu.

Lưu ý: `AlertSystem` thật **vẫn được khởi tạo** trong `DrowsinessDetector(...)` trước khi bị thay thế.

### 2.3. Giả lập thời gian

Logic phụ thuộc `time.time()`. Thay vì chờ thật, test dùng `mock.patch` để hàm này trả về giá trị chỉ định:

```python
def step(self, ear, now):
    with mock.patch("time.time", return_value=now):
        return self.detector.update(ear)[0]
```

`step(0.1, 11.6)` nghĩa là: tại giây 11.6, EAR bằng 0.1, trạng thái là gì?

## 3. Cấu hình test

| Tham số | Giá trị |
|---|---|
| `ear_threshold` | `0.22` |
| `drowsy_time_threshold` | `1.5` giây |

`setUp` tạo đối tượng mới trước mỗi test, nên các test không ảnh hưởng nhau.

## 4. Nội dung các test

### 4.1. `test_closed_long_enough`

| Thời điểm | EAR | Kỳ vọng | Lý do |
|---|---|---|---|
| 10.0 | 0.1 | `WARNING` | Mới bắt đầu nhắm |
| 11.6 | 0.1 | `DROWSY` | Đã nhắm 1.6 giây, vượt 1.5 |

### 4.2. `test_open_or_no_face_resets`

Chạy lần lượt với `ear = 0.3` (mở mắt) và `ear = None` (mất mặt):

| Thời điểm | EAR | Kỳ vọng |
|---|---|---|
| 10.0 | 0.1 | (bắt đầu đếm) |
| 11.0 | `ear` | `NORMAL` |
| 12.0 | 0.1 | `WARNING` |
| 13.0 | 0.3 | (đặt lại cho lượt sau) |

Bước ở giây 12.0 rất quan trọng: nếu bộ đếm không được đặt lại, thời gian nhắm sẽ tính từ giây 10.0 (2 giây) và kết quả là `DROWSY`, test sẽ phát hiện lỗi.

## 5. Cách chạy và kết quả

Chạy từ thư mục gốc:

```bash
python -m unittest tests/test_drowsiness.py -v
```

Khi viết tài liệu này, **cả 2 test đều đạt** với một `AlertSystem` giả thay cho `alert.py` (file này chưa được cung cấp). Hãy chạy lại trên dự án thật để xác nhận.

## 6. Hạn chế

- **Không kiểm tra còi:** `start_alarm` và `stop_alarm` không được assert.
- **Không kiểm tra giá trị biên:** đúng 1.5 giây, hoặc EAR đúng bằng 0.22.
- **Không kiểm tra `closed_duration`**, vì `step` chỉ lấy trạng thái.
- **Không truyền `frame`**, nên phần vẽ cảnh báo chưa được kiểm tra.
- **Không kiểm tra giá trị mặc định** `0.25` và `2.0`.
