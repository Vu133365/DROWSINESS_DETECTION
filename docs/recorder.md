# Lưu kết quả (`recorder.py`)

## 1. Tổng quan

Module lưu **ảnh, video demo và nhật ký trạng thái** vào thư mục `results/`, dùng làm bằng chứng và để xem lại sau khi chạy.

```
results/
├── images/     ảnh chụp (.jpg)
├── videos/     video demo (.mp4)
└── ket_qua.csv nhật ký trạng thái
```

Module không phát hiện hay đánh giá gì, chỉ ghi lại dữ liệu được truyền vào.

## 2. Cơ sở lý thuyết

### 2.1. Video và FPS

Video là chuỗi ảnh phát liên tiếp. **FPS** là số ảnh mỗi giây; module cố định `20`.

Máy xử lý nhận diện có thể không đạt 20 FPS. Nếu mỗi khung hình chỉ ghi một lần, video sẽ phát **nhanh hơn thực tế**. Ví dụ quay 10 giây ở 10 FPS được 100 khung, phát ở 20 FPS chỉ còn 5 giây.

Module giải quyết bằng cách tính số khung **đáng lẽ phải có** theo thời gian thực:

```
số khung cần có = phần nguyên(thời gian đã quay × 20) + 1
```

- Máy chậm: khung hiện tại được **lặp lại** cho đủ số.
- Máy nhanh: khung dư bị **bỏ qua**.

### 2.2. Định dạng file

| Loại | Định dạng | Lý do |
|---|---|---|
| Ảnh | JPG | Nhẹ, phổ biến |
| Video | MP4, mã `mp4v` | OpenCV hỗ trợ sẵn trên đa số máy |
| Nhật ký | CSV, mã hóa `utf-8-sig` | Mở được bằng Excel, hiển thị đúng tiếng Việt |

`utf-8-sig` thêm dấu BOM ở đầu file để Excel nhận ra UTF-8.

### 2.3. Ghi theo sự kiện

Nhật ký chỉ thêm một dòng khi **trạng thái thay đổi**, không ghi mọi khung hình. File nhờ vậy ngắn và dễ đọc.

### 2.4. Tên file theo thời gian

Tên file chứa ngày giờ đến mili giây, dạng `YYYYmmdd_HHMMSS_mmm`, để tránh ghi đè.

## 3. Cài đặt trong code

### 3.1. Lớp `Recorder`

| Phương thức | Chức năng |
|---|---|
| `Recorder(results_dir)` | Tạo thư mục `images/` và `videos/` |
| `save_image(frame, label)` | Lưu ảnh; trả về đường dẫn, hoặc `None` nếu lỗi |
| `toggle_video(frame)` | Bật quay nếu đang tắt, dừng nếu đang bật |
| `write_video(frame)` | Ghi khung hình khi đang quay |
| `stop_video()` | Đóng file video |
| `log_status(status, ear, frame)` | Ghi nhật ký khi trạng thái đổi |
| `close()` | Dừng video trước khi thoát |

### 3.2. Nhật ký CSV

| Cột | Nội dung |
|---|---|
| `thoi_gian` | Ngày giờ, đến giây |
| `trang_thai` | Trạng thái được truyền vào |
| `EAR` | 3 chữ số thập phân, để trống nếu `None` |
| `anh` | Tên ảnh chụp kèm theo, nếu có |

Khi trạng thái chuyển sang `"BUON_NGU"`, module tự chụp ảnh với tiền tố `buon_ngu`.

### 3.3. Cách dùng

```python
recorder = Recorder()
try:
    # trong vòng lặp camera:
    recorder.log_status(status, ear, frame)
    recorder.write_video(frame)
    # khi người dùng bấm phím quay:
    recorder.toggle_video(frame)
finally:
    recorder.close()
```

Đoạn trên chỉ minh họa thứ tự gọi. Nên gọi `close()` để file video được hoàn tất.

## 4. Kiểm thử

Trong các file được gửi chưa có test cho module này. Nên kiểm tra:

- Ảnh được tạo đúng thư mục.
- Cùng một trạng thái gọi nhiều lần chỉ ghi một dòng.
- Trạng thái buồn ngủ có kèm ảnh.
- Thời lượng video khớp thời gian quay thực.

Có thể truyền `results_dir` là thư mục tạm để không làm bẩn `results/`.

## 5. Hạn chế

### 5.1. Hạn chế của phương pháp

- Lặp khung giữ đúng thời lượng nhưng video bị **giật** khi máy chậm.
- Video và ảnh chứa khuôn mặt, là **dữ liệu cá nhân**; cần được người được quay đồng ý.
- Không có giới hạn dung lượng hay tự xóa file cũ.

### 5.2. Hạn chế của code

- **Tên trạng thái không khớp:** `drowsiness.py` trả về `"DROWSY"`, module này chờ `"BUON_NGU"`. Nếu truyền thẳng, ảnh sẽ không được chụp. Cần đổi điều kiện thành `"DROWSY"` hoặc chuyển đổi tên ở nơi gọi.
- **Mất dòng nhật ký** khi CSV đang mở trong Excel: lỗi được báo nhưng không ghi lại sau.
- **Chỉ bắt `PermissionError`**, lỗi ghi file khác có thể làm chương trình dừng.
- **Kích thước khung hình phải giữ nguyên** khi đang quay, nếu không khung có thể không được ghi.
- **Đường dẫn có dấu tiếng Việt** có thể khiến `cv2.imwrite` thất bại trên Windows.
- **Ghi file trong vòng lặp chính** có thể làm chậm nhận diện.
