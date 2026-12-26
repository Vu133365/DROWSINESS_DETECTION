# Tài liệu phần máy ảnh: tệp `camera.py`

## 1. Mục đích

Tệp `camera.py` điều khiển máy ảnh của máy tính: mở máy ảnh, lấy từng khung hình và đóng máy ảnh khi kết thúc. Đây là bước đầu tiên của hệ thống. Nếu không có hình ảnh thì các bước nhận diện khuôn mặt, phân tích mắt và cảnh báo đều không thực hiện được.

## 2. Cơ sở lý thuyết

- **Khung hình:** một hình ảnh tĩnh. Video là nhiều khung hình nối tiếp nhau.
- **Độ phân giải:** số điểm ảnh theo chiều ngang và chiều dọc. Độ phân giải cao cho nhiều chi tiết hơn nhưng máy tính phải xử lý nhiều hơn.
- **Tốc độ khung hình:** số khung hình trong một giây. Tốc độ càng cao thì hình càng mượt.
- **Thứ tự màu:** thư viện OpenCV lưu màu theo thứ tự xanh dương, xanh lá, đỏ.

## 3. Thư viện và thông số

| Thư viện | Công dụng |
|---|---|
| `cv2` (OpenCV) | Mở máy ảnh, đọc, lật và hiển thị hình |
| `numpy` | Biểu diễn khung hình dưới dạng bảng số |
| `os`, `sys`, `time` | Nhận biết hệ điều hành, thoát chương trình, đo thời gian |

Các thông số mặc định lấy từ `config.py`. Nếu không đọc được tệp này, chương trình dùng giá trị dự phòng.

| Thông số | Giá trị | Ý nghĩa |
|---|---|---|
| `CAMERA_INDEX` | 0 | Máy ảnh đầu tiên của máy tính |
| `FRAME_WIDTH` | 1280 | Chiều rộng khung hình |
| `FRAME_HEIGHT` | 720 | Chiều cao khung hình |
| `CAMERA_FPS` | 30 | Số khung hình mỗi giây được yêu cầu |

Đây là giá trị **được yêu cầu**. Máy ảnh có thể trả về giá trị khác tùy khả năng của thiết bị.

## 4. Lớp `Camera`

Lớp là một khuôn mẫu gom dữ liệu và các chức năng liên quan đến máy ảnh.

### 4.1. Khởi tạo
Nhận số thứ tự máy ảnh, chiều rộng, chiều cao, tốc độ khung hình và tùy chọn lật hình (mặc định là bật). Lúc này máy ảnh chưa được mở.

### 4.2. Mở máy ảnh: `open`
1. Nếu máy ảnh đã mở thì trả về thành công.
2. Trên Windows, thử mở bằng phương thức DirectShow để khởi động nhanh hơn. Nếu không được thì thử cách mặc định.
3. Nếu vẫn không mở được thì trả về `False` (thất bại).
4. Đặt độ phân giải và tốc độ khung hình.
5. Lấy bỏ hai khung hình đầu tiên, vì máy ảnh mới khởi động có thể cho hình đen.
6. Trả về `True` (thành công).

### 4.3. Đọc hình: `read`
Trả về một khung hình. Nếu máy ảnh chưa mở hoặc đọc bị lỗi thì trả về `None` (không có dữ liệu). Khung hình được lật ngang để người dùng nhìn giống như soi gương.

### 4.4. Đóng máy ảnh: `release`
Giải phóng máy ảnh để ứng dụng khác có thể sử dụng.

### 4.5. Các chức năng hỗ trợ
- `is_opened`: cho biết máy ảnh đang mở hay không.
- Hỗ trợ cú pháp `with` của Python: tự mở khi bắt đầu và tự đóng khi kết thúc. Nếu không mở được thì báo lỗi.

## 5. Liên kết với các phần khác

```
Máy ảnh → camera.py → main.py → face_detection.py
```

Chương trình chính `main.py` gọi `open` một lần, gọi `read` liên tục trong vòng lặp và gọi `release` khi thoát.

## 6. Cách chạy riêng và kiểm thử

Xem thử máy ảnh:
```
python src/camera.py
```
Cửa sổ sẽ hiện hình, kích thước khung hình và tốc độ khung hình. Nhấn **Q** hoặc **Esc** để thoát.

Kiểm thử tự động (cần máy ảnh thật):
```
python -m unittest tests/test_camera.py -v
```

Tệp kiểm thử có hai bài:

| Bài kiểm thử | Nội dung |
|---|---|
| Mở, đọc và đóng máy ảnh | Đọc 30 khung hình, kiểm tra khung hình hợp lệ và không đen hoàn toàn, sau khi đóng thì không đọc được nữa |
| Nhận diện khuôn mặt trên máy ảnh | Xử lý 30 khung hình, kiểm tra vị trí các điểm mốc nằm trong khung hình và in ra tốc độ xử lý |

## 7. Lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| Không mở được máy ảnh | Đóng ứng dụng khác đang dùng máy ảnh, kiểm tra quyền truy cập máy ảnh trong Windows |
| Máy có nhiều máy ảnh, mở nhầm | Đổi `CAMERA_INDEX` thành 1 hoặc 2 |
| `No module named 'cv2'` | Chạy `python -m pip install opencv-python` |
| Hình quá tối hoặc ngược sáng | Để ánh sáng chiếu vào mặt, tránh đèn ở sau đầu |

## 8. Hạn chế và hướng cải thiện

- Chỉ đọc trực tiếp từ máy ảnh, chưa hỗ trợ phân tích video có sẵn.
- Khi mất kết nối máy ảnh giữa chừng, chương trình chính sẽ dừng. Có thể bổ sung chức năng tự kết nối lại.
- Chất lượng nhận diện phụ thuộc vào chất lượng máy ảnh và ánh sáng.
