# Phát hiện mắt và tính EAR (`eye_detection.py`)

## 1. Tổng quan

Module trả lời câu hỏi: **trong khung hình này, mắt đang mở hay nhắm?** Đầu vào là các điểm mốc khuôn mặt, đầu ra là chỉ số EAR và kết luận nhắm/mở.

```mermaid
flowchart LR
    A[FaceDetector<br>478 điểm] --> B[Chọn 12 điểm mắt] --> C[Tính EAR từng mắt] --> D[Lấy trung bình] --> E[So với ngưỡng]
```

Module chỉ xét **từng khung hình riêng lẻ**. Việc nhắm mắt bao lâu thì là buồn ngủ do `drowsiness.py` quyết định.

## 2. Cơ sở lý thuyết

### 2.1. Điểm mốc mắt

MediaPipe trả về các điểm mốc có chỉ số cố định, nên có thể lấy đúng điểm mắt bằng số thứ tự. Mỗi mắt dùng 6 điểm:

| Điểm | Vị trí | `LEFT_EYE_INDICES` | `RIGHT_EYE_INDICES` |
|---|---|---|---|
| p1 | Khóe mắt | 33 | 362 |
| p2 | Mí trên | 160 | 385 |
| p3 | Mí trên | 158 | 387 |
| p4 | Khóe mắt còn lại | 133 | 263 |
| p5 | Mí dưới | 153 | 373 |
| p6 | Mí dưới | 144 | 380 |

p2 đi cặp với p6, p3 đi cặp với p5.

Tên "trái" và "phải" trong code cần hiểu cẩn thận: theo quy ước của MediaPipe, nhóm bắt đầu từ điểm 33 là **mắt phải của người được quay**, nằm bên trái của ảnh chưa lật gương. Điều này không ảnh hưởng đến EAR trung bình, nhưng quan trọng nếu dùng riêng `left_ear` hay `right_ear`.

### 2.2. Chỉ số EAR

EAR (Eye Aspect Ratio) đo tỉ lệ giữa độ mở dọc và chiều ngang của mắt:

```
EAR = (|p2 - p6| + |p3 - p5|) / (2 × |p1 - p4|)
```

Mỗi `|a - b|` là khoảng cách Euclid giữa hai điểm:

```
d = √((xa - xb)² + (ya - yb)²)
```

- **Tử số** đo độ mở của mí mắt ở hai vị trí, lấy hai đoạn để giảm ảnh hưởng của sai số ở một điểm.
- **Mẫu số** là chiều rộng mắt, gần như không đổi khi chớp. Hệ số 2 bù cho hai đoạn ở tử số.

Do là tỉ lệ, EAR ít phụ thuộc vào khoảng cách đến camera và độ phân giải.

**Ví dụ:** mắt rộng 30 pixel.

| Độ cao hai đoạn dọc | Phép tính | EAR | Kết luận (ngưỡng 0.21) |
|---|---|---|---|
| 9 và 9 pixel | 18 / 60 | 0.30 | Mở |
| 4 và 4 pixel | 8 / 60 | 0.13 | Nhắm |

### 2.3. Trung bình hai mắt

```
EAR = (EAR_trái + EAR_phải) / 2
```

Hai mắt thường chớp cùng lúc, nên lấy trung bình giúp giảm nhiễu. Đổi lại, thông tin riêng của từng mắt bị hòa vào nhau: nháy một mắt có thể được tính là mở hoặc nhắm tùy giá trị hai bên.

### 2.4. Ngưỡng quyết định

Mắt được coi là nhắm khi `EAR < ngưỡng` (mặc định `0.21`). Đây là giá trị chọn theo kinh nghiệm, không đúng cho mọi người.

- **Ngưỡng cao:** dễ coi mắt khép hờ hoặc mắt nhỏ là nhắm (báo nhầm).
- **Ngưỡng thấp:** dễ bỏ sót mắt đang nhắm.

Cách chọn tốt hơn là đo EAR của người dùng khi mở mắt và khi nhắm mắt, rồi đặt ngưỡng ở khoảng giữa.

## 3. Cài đặt trong code

| Thành phần | Chức năng | Kết quả |
|---|---|---|
| `eye_aspect_ratio(points)` | Tính EAR từ 6 điểm theo thứ tự p1 đến p6 | Số thực; `0.0` nếu chiều rộng bằng 0 |
| `detect_eyes(landmarks, threshold)` | Lấy điểm mắt, tính EAR trung bình, so ngưỡng | `dict`, hoặc `None` nếu không có điểm mốc |
| `EyeDetector(threshold)` | Lớp giao diện cho `main.py` | Đối tượng có phương thức `calculate` |

Nếu không truyền ngưỡng, `EyeDetector` lấy `EAR_THRESHOLD` từ `config.py`; không import được thì dùng `0.21`.

Các khóa trong kết quả:

| Khóa | Ý nghĩa | Có ở |
|---|---|---|
| `ear` | EAR trung bình | Cả hai |
| `closed` | `True` nếu mắt nhắm | Cả hai |
| `left_eye`, `right_eye` | 6 điểm của mỗi nhóm mắt | Cả hai |
| `left_ear`, `right_ear` | EAR từng mắt | Chỉ `calculate` |
| `is_closed` | Giống `closed` | Chỉ `calculate` |

Cách dùng:

```python
result = EyeDetector().calculate(landmarks)
if result is not None:
    print(result["ear"], result["is_closed"])
```

## 4. Kiểm thử

`test_eye_detection.py` dùng các điểm giả lập, không cần webcam:

| Test | Kiểm tra |
|---|---|
| `test_ear_open_eye` | Mắt mở cho EAR = 0.6 |
| `test_ear_closed_eye` | Mắt nhắm cho EAR = 0.1 |
| `test_ear_zero_width` | Không lỗi chia cho 0 |
| `test_detect_eyes_none` | Đầu vào rỗng trả về `None` |
| `test_detect_eyes_open_and_closed` | Phân loại đúng mở và nhắm |

Lớp `EyeDetector` chưa có test.

## 5. Hạn chế

### 5.1. Hạn chế của phương pháp

- **Góc đầu:** quay hoặc cúi đầu làm hình chiếu của mắt biến dạng, EAR thay đổi dù độ mở mắt không đổi.
- **Che khuất và ánh sáng:** kính râm, lóa kính hoặc thiếu sáng làm điểm mốc sai.
- **Độ phân giải:** với mắt rộng 30 pixel, chỉ cần mỗi đoạn dọc lệch 1 pixel là EAR đổi khoảng 0.03.
- **Khác biệt cá nhân:** hình dạng mắt mỗi người khác nhau nên một ngưỡng chung khó phù hợp.

### 5.2. Hạn chế của code

- **Chiều rộng bằng 0** cho EAR = `0.0`, tức bị coi là nhắm, dù thực chất là dữ liệu lỗi.
- **Không kiểm tra số điểm mốc:** danh sách không rỗng nhưng quá ngắn sẽ gây `IndexError`.
- **Ngưỡng lệch** với `drowsiness.py` (`0.21` và `0.25`).
- **Chỉ số mắt bị khai báo lặp** ở đây và trong `face_detection.py`, sửa một nơi dễ quên nơi kia.
- **Docstring đầu file** vẫn ghi `To be implemented`.
