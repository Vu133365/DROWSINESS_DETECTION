# Tài liệu phần cảnh báo: tệp `alert.py`

## 1. Mục đích

Tệp `alert.py` làm nhiệm vụ cảnh báo người lái khi hệ thống phát hiện buồn ngủ, bằng hai cách:

- **Âm thanh:** phát tiếng còi lặp lại.
- **Hình ảnh:** vẽ viền đỏ và dòng chữ cảnh báo lên khung hình của máy ảnh.

Tệp này **không tự quyết định** người lái có buồn ngủ hay không. Việc đó do `drowsiness.py` thực hiện. `alert.py` chỉ cảnh báo theo yêu cầu.

## 2. Cơ sở lý thuyết

**Vì sao cần cả âm thanh và hình ảnh?** Khi người lái nhắm mắt thì không nhìn thấy màn hình, nên âm thanh là tín hiệu chính để đánh thức. Hình ảnh giúp người lái và người quan sát biết lý do còi kêu.

**Vì sao cần luồng chạy riêng?** Luồng là một dòng công việc trong chương trình. Phát tiếng bíp mất một khoảng thời gian. Nếu phát ngay trong luồng xử lý hình ảnh, máy ảnh sẽ bị đứng trong lúc còi kêu. Vì vậy còi được phát ở một luồng riêng, chạy song song với việc phân tích hình ảnh.

## 3. Thư viện và cài đặt

| Thư viện | Công dụng |
|---|---|
| `cv2` (OpenCV) | Vẽ khung và chữ lên hình |
| `threading` | Tạo luồng phát âm thanh riêng |
| `time` | Tạm nghỉ giữa các tiếng bíp |
| `winsound` | Phát âm thanh trên hệ điều hành Windows |
| `platform` | Có khai báo nhưng hiện chưa được sử dụng |

Thông số `ALERT_SOUND_ENABLED` trong `config.py` dùng để bật hoặc tắt còi. Nếu không đọc được thông số này, chương trình mặc định là **bật**. Khi tắt còi, cảnh báo bằng hình ảnh vẫn hoạt động.

## 4. Cấu trúc tệp

Tệp gồm hai lớp. Có thể hiểu lớp là một khuôn mẫu gom dữ liệu và các chức năng liên quan.

- `AlertSystem`: thực hiện việc phát còi và vẽ cảnh báo.
- `AlertManager`: cầu nối đơn giản để chương trình chính `main.py` gọi đến `AlertSystem`.

## 5. Lớp `AlertSystem`

### 5.1. Khởi tạo
Khi được tạo ra, lớp ghi nhớ ba thông tin: còi đang bật hay tắt (ban đầu là tắt), đường dẫn tệp âm thanh riêng (nếu có) và luồng đang phát âm thanh.

### 5.2. Bật còi: `start_alarm`
1. Nếu âm thanh bị tắt trong cài đặt thì không làm gì.
2. Nếu còi đang bật thì không làm gì thêm, tránh nhiều tiếng còi chồng lên nhau.
3. Nếu luồng cũ vẫn đang chạy thì dùng tiếp luồng đó.
4. Nếu không, tạo một luồng mới để phát âm thanh. Luồng này tự kết thúc khi chương trình đóng.

### 5.3. Phát âm thanh: `_play_sound_thread`
Chức năng này lặp lại liên tục khi còi còn bật:

| Điều kiện | Âm thanh |
|---|---|
| Windows, không có tệp riêng | Tiếng bíp 2500 héc, dài 0,7 giây |
| Windows, có tệp riêng | Phát tệp âm thanh định dạng `.wav` |
| Hệ điều hành khác | Tiếng chuông của cửa sổ dòng lệnh, cách nhau 0,7 giây (có thể không nghe thấy tùy máy) |

Trong chương trình hiện tại không truyền tệp âm thanh riêng, nên trên Windows sẽ nghe tiếng bíp.

### 5.4. Tắt còi: `stop_alarm`
Đánh dấu còi đã tắt. Tiếng bíp đang phát dở sẽ kêu hết rồi mới dừng.

### 5.5. Vẽ cảnh báo: `draw_visual_alert`
Nội dung hiển thị phụ thuộc vào trạng thái:

| Trạng thái | Hiển thị | Màu |
|---|---|---|
| `DROWSY` (buồn ngủ) | Viền quanh màn hình, khung nền và chữ `CANH BAO: BUON NGU!` | Viền và nền đỏ, chữ trắng |
| `WARNING` (đang nhắm mắt) | Chữ `CHU Y: DANG NHAM MAT...` | Vàng |
| `NORMAL` (bình thường) | Không có chữ cảnh báo | Thông số màu xanh lá |

Chữ trên màn hình viết không dấu vì kiểu chữ của OpenCV đang dùng không hiển thị được tiếng Việt có dấu.

Khi tùy chọn `show_info` được bật, góc trên bên trái còn hiện tỉ lệ mở mắt và thời gian nhắm mắt. Chương trình chính tắt tùy chọn này khi vẽ cảnh báo buồn ngủ, vì đã tự hiển thị thông số và cần tránh chữ đè lên nhau.

## 6. Lớp `AlertManager`

| Chức năng | Công việc |
|---|---|
| `update(is_drowsy)` | Nếu đang buồn ngủ thì bật còi, ngược lại thì tắt còi |
| `draw(frame, is_drowsy)` | Nếu đang buồn ngủ thì vẽ cảnh báo lên khung hình, sau đó trả lại khung hình |

Chương trình chính cho `AlertManager` dùng chung một `AlertSystem` với phần phát hiện buồn ngủ, để không có hai còi phát cùng lúc.

## 7. Liên kết với các phần khác

```
eye_detection.py → drowsiness.py → main.py → alert.py → Còi và màn hình
(tỉ lệ mở mắt)     (trạng thái)     (đúng/sai)
```

Ngoài ra, `drowsiness.py` cũng trực tiếp bật và tắt còi thông qua `AlertSystem`.

## 8. Cách kiểm tra

Chạy chương trình bằng lệnh `python src/main.py`, sau đó thử:

| Thao tác | Kết quả mong đợi |
|---|---|
| Mở mắt bình thường | Không có còi |
| Nhắm mắt khoảng 2 đến 3 giây | Còi kêu, có viền đỏ và chữ cảnh báo |
| Mở mắt lại | Còi tắt, viền đỏ biến mất |
| Đặt `ALERT_SOUND_ENABLED` thành `False` | Không có còi, vẫn có cảnh báo trên màn hình |

## 9. Hạn chế và hướng cải thiện

- Còi dạng tệp âm thanh chỉ hỗ trợ tốt trên Windows. Trên hệ điều hành khác có thể bổ sung thư viện phát âm thanh.
- Âm lượng phụ thuộc vào loa và cài đặt của máy tính.
- Viền đỏ hiện đứng yên. Có thể làm nhấp nháy để dễ chú ý hơn.
- Có thể thêm cảnh báo bằng giọng nói tiếng Việt hoặc tăng dần mức cảnh báo.
