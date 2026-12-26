# Tài liệu phần cài đặt: tệp `config.py`

## 1. Mục đích

Tệp `config.py` là nơi tập trung các thông số cài đặt của hệ thống, ví dụ máy ảnh nào được dùng hay nhắm mắt bao lâu thì cảnh báo. Tệp chỉ chứa giá trị, không có chức năng xử lý. Các tệp khác đọc giá trị từ đây.

## 2. Lợi ích của việc tách riêng phần cài đặt

- Thay đổi thông số mà không phải sửa phần xử lý.
- Các thành viên dùng chung một giá trị, tránh mỗi tệp một số khác nhau.
- Dễ thử nghiệm và điều chỉnh cho từng người, từng máy.

## 3. Các thông số đang được sử dụng

### 3.1. Máy ảnh

| Thông số | Giá trị | Ý nghĩa |
|---|---|---|
| `CAMERA_INDEX` | 0 | Số thứ tự máy ảnh, 0 là máy ảnh đầu tiên |
| `FRAME_WIDTH` | 1280 | Chiều rộng khung hình được yêu cầu |
| `FRAME_HEIGHT` | 720 | Chiều cao khung hình được yêu cầu |
| `CAMERA_FPS` | 30 | Số khung hình mỗi giây được yêu cầu |

### 3.2. Nhận diện khuôn mặt

| Thông số | Giá trị | Ý nghĩa |
|---|---|---|
| `MIN_DETECTION_CONFIDENCE` | 0,5 | Độ tin cậy tối thiểu để công nhận có khuôn mặt |
| `MIN_TRACKING_CONFIDENCE` | 0,5 | Độ tin cậy tối thiểu khi bám theo khuôn mặt giữa các khung hình |
| `MAX_NUM_FACES` | 1 | Số khuôn mặt tối đa được nhận diện |

Độ tin cậy nằm trong khoảng từ 0 đến 1. Đặt cao thì hệ thống khắt khe hơn, dễ bỏ sót khuôn mặt. Đặt thấp thì dễ nhận nhầm. Với phiên bản MediaPipe mới, chương trình xử lý từng khung hình riêng lẻ nên độ tin cậy bám theo hầu như không có tác dụng.

### 3.3. Mắt và buồn ngủ

| Thông số | Giá trị | Ý nghĩa |
|---|---|---|
| `EAR_THRESHOLD` | 0,22 | Tỉ lệ mở mắt thấp hơn mức này được xem là nhắm mắt |
| `CLOSED_EYE_SECONDS` | 1,5 | Số giây nhắm mắt liên tục để cảnh báo |
| `NO_FACE_RESET_SECONDS` | 1,0 | Số giây mất khuôn mặt trước khi báo lỗi trên màn hình |

Khi mất khuôn mặt, bộ đếm thời gian nhắm mắt được đặt lại **ngay**, không chờ hết 1 giây.

### 3.4. Cảnh báo và hiển thị

| Thông số | Giá trị | Ý nghĩa |
|---|---|---|
| `ALERT_SOUND_ENABLED` | `True` | Bật còi |
| `SHOW_LANDMARKS` | `True` | Vẽ các điểm mốc trên khuôn mặt |
| `SHOW_FPS` | `True` | Hiển thị tốc độ khung hình |
| `WINDOW_NAME` | `Driver Drowsiness Detection` | Tên cửa sổ chương trình |
| `EXIT_KEYS` | phím `q` và phím Esc | Các phím thoát chương trình |

`True` nghĩa là bật, `False` nghĩa là tắt. Phím thoát là chữ `q` viết thường, nên khi đang bật phím Caps Lock thì hãy dùng Esc.

## 4. Các thông số đã khai báo nhưng chưa được sử dụng

Thay đổi những thông số sau hiện **không làm chương trình khác đi**:

| Thông số | Dự định sử dụng |
|---|---|
| `ENABLE_DROWSINESS_DETECTION` | Bật hoặc tắt phát hiện buồn ngủ |
| `ALERT_REPEAT_SECONDS` | Khoảng cách giữa các lần cảnh báo |
| `ALERT_MESSAGE` | Nội dung câu cảnh báo |
| `SHOW_EAR`, `SHOW_STATUS` | Ẩn hoặc hiện tỉ lệ mở mắt và trạng thái |
| `COLOR_NORMAL`, `COLOR_WARNING`, `COLOR_TEXT` | Màu chữ trên màn hình |
| `DEBUG_MODE` | Chế độ tìm lỗi |

## 5. Lưu ý quan trọng

- **`CAMERA_INDEX` được khai báo hai lần.** Python lấy giá trị ở dòng khai báo sau, nằm trong mục cài đặt mắt. Muốn đổi máy ảnh phải sửa cả hai dòng, hoặc xóa dòng thứ hai.
- **Một số thông số nằm ở tệp khác:** ngưỡng kính râm (`SUNGLASSES_RATIO`, `SUNGLASSES_CONTRAST`) nằm trong `main.py`, tốc độ video (`VIDEO_FPS`) nằm trong `recorder.py`.
- **Khi chạy riêng `eye_detection.py`,** chương trình xem thử dùng ngưỡng 0,21 của tệp đó, không dùng 0,22 trong `config.py`.
- Trong mã nguồn, số thập phân viết bằng dấu chấm, ví dụ `0.22`.

## 6. Cách thay đổi thông số

1. Mở `src/config.py`.
2. Sửa giá trị nằm sau dấu `=`, giữ nguyên tên thông số.
3. Lưu tệp.
4. Thoát chương trình rồi chạy lại bằng lệnh `python src/main.py`.

| Nhu cầu | Cách chỉnh |
|---|---|
| Nhắm mắt nhưng vẫn hiện mắt mở | Tăng `EAR_THRESHOLD`, ví dụ 0,25 |
| Mở mắt nhưng bị coi là nhắm | Giảm `EAR_THRESHOLD`, ví dụ 0,19 |
| Muốn cảnh báo sớm hơn | Giảm `CLOSED_EYE_SECONDS` |
| Muốn tắt còi khi thử nghiệm | Đặt `ALERT_SOUND_ENABLED` thành `False` |

## 7. Hướng cải thiện

- Xóa dòng `CAMERA_INDEX` bị lặp.
- Chuyển ngưỡng kính râm và tốc độ video vào `config.py`.
- Sử dụng hoặc loại bỏ các thông số chưa dùng.
