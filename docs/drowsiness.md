# Phát hiện buồn ngủ (`drowsiness.py`)

## 1. Tổng quan

Buồn ngủ làm người lái phản ứng chậm, giảm chú ý và có thể dẫn đến **giấc ngủ ngắn** (microsleep), tức là thiếp đi trong vài giây mà đôi khi không nhận ra. Ở tốc độ 60 km/h, chỉ 2 giây nhắm mắt xe đã đi được khoảng 33 mét.

Có ba hướng phát hiện buồn ngủ thường gặp:

| Hướng tiếp cận | Dữ liệu | Ưu điểm | Nhược điểm |
|---|---|---|---|
| Sinh lý | Sóng não (EEG), nhịp tim | Phản ánh trực tiếp cơ thể | Phải đeo cảm biến |
| Hành vi lái | Vô lăng, độ lệch làn | Không cần theo dõi người lái | Phụ thuộc đường và cách lái |
| Thị giác máy tính | Mắt, miệng, tư thế đầu | Chỉ cần camera | Phụ thuộc ánh sáng, góc nhìn |

Dự án dùng hướng thứ ba và chỉ xét **mắt**. `drowsiness.py` là khâu cuối: nhận chỉ số mở mắt và quyết định có cảnh báo hay không.

```mermaid
flowchart LR
    A[Hình ảnh] --> B[Điểm mốc khuôn mặt] --> C[EAR] --> D[Quyết định] --> E[Cảnh báo]
```

## 2. Cơ sở lý thuyết

### 2.1. Điểm mốc khuôn mặt

Điểm mốc (landmark) là các điểm ứng với vị trí cố định trên mặt như khóe mắt, mí mắt. MediaPipe cho 478 điểm; dự án chọn **6 điểm cho mỗi mắt**: hai điểm ở khóe (p1, p4), hai điểm mí trên (p2, p3) và hai điểm mí dưới (p6, p5).

### 2.2. Chỉ số EAR

EAR (Eye Aspect Ratio) là tỉ lệ giữa chiều cao và chiều rộng của mắt, được Soukupová và Čech sử dụng năm 2016 để phát hiện chớp mắt:

```
EAR = (|p2 - p6| + |p3 - p5|) / (2 × |p1 - p4|)
```

- **Tử số** là hai khoảng cách dọc giữa mí trên và mí dưới, giảm mạnh khi mắt khép.
- **Mẫu số** là chiều rộng mắt, gần như không đổi khi chớp. Số 2 để cân bằng với hai đoạn ở tử số.

Vì là một **tỉ lệ**, EAR ít bị ảnh hưởng khi người lái ngồi gần hay xa camera. Tuy vậy, nó vẫn thay đổi khi đầu quay hoặc cúi nhiều.

### 2.3. Ngưỡng EAR

Ngưỡng chia mắt thành hai lớp: nhắm (EAR dưới ngưỡng) và mở. Giá trị phù hợp khác nhau tùy người, kính và vị trí camera.

- **Ngưỡng quá cao:** mắt nhỏ hoặc đang nhìn xuống bị coi là nhắm, gây **báo động giả**.
- **Ngưỡng quá thấp:** mắt khép hờ vẫn được coi là mở, gây **bỏ sót**.

### 2.4. Yếu tố thời gian

Một khung hình nhắm mắt chưa nói lên điều gì, vì con người chớp mắt liên tục. Một cái chớp thường chỉ kéo dài khoảng 0,1 đến 0,4 giây, còn nhắm mắt do buồn ngủ kéo dài hơn. Vì vậy module chỉ báo động khi mắt nhắm **liên tục** đủ lâu (mặc định 2 giây).

Thời gian chờ là một sự đánh đổi: ngắn thì cảnh báo sớm nhưng dễ báo nhầm, dài thì chắc chắn hơn nhưng phản ứng muộn.

Module đo bằng **giây** thay vì đếm số khung hình, nên thời gian chờ không đổi theo tốc độ máy.

### 2.5. Mô hình trạng thái

Logic quyết định là một **máy trạng thái** gồm ba trạng thái:

| Trạng thái | Ý nghĩa | Còi |
|---|---|---|
| `NORMAL` | Mắt mở hoặc không thấy mặt | Tắt |
| `WARNING` | Mắt đang nhắm, chưa đủ lâu | Không đổi |
| `DROWSY` | Mắt nhắm đủ lâu | Bật |

```mermaid
stateDiagram-v2
    [*] --> NORMAL
    NORMAL --> WARNING: mắt nhắm
    WARNING --> DROWSY: đủ thời gian
    WARNING --> NORMAL: mở mắt hoặc mất mặt
    DROWSY --> NORMAL: mở mắt hoặc mất mặt
```

`WARNING` là vùng đệm giữa chớp mắt bình thường và buồn ngủ thật.

## 3. Cài đặt trong code

Toàn bộ logic nằm trong lớp `DrowsinessDetector`. Phương thức `update(ear_value, frame)` được gọi mỗi khung hình và trả về `(status, closed_duration, frame)`. Phần cốt lõi, đã rút gọn:

```python
if ear_value < self.ear_threshold:          # mắt nhắm
    if self.eye_closed_start_time is None:  # bắt đầu đếm
        self.eye_closed_start_time = current_time
    self.closed_duration = current_time - self.eye_closed_start_time
```

Khi `closed_duration` đạt `drowsy_time_threshold` thì bật còi. Khi mắt mở hoặc `ear_value` là `None`, bộ đếm về 0 và còi tắt. Còi và hình ảnh cảnh báo do `AlertSystem` xử lý.

## 4. Hạn chế

### 4.1. Hạn chế của phương pháp

- **Chỉ dựa vào mắt.** Ngáp, gật đầu hay ánh nhìn đờ đẫn không được xét, dù có thể xuất hiện trước khi mắt nhắm lâu.
- **Phát hiện muộn.** Khi mắt đã nhắm 2 giây thì tình huống nguy hiểm đã xảy ra. Hệ thống không nhận ra giai đoạn mệt dần.
- **Phụ thuộc điều kiện quan sát.** Thiếu sáng, ngược sáng, kính râm hoặc mặt quay nghiêng làm điểm mốc kém chính xác.
- **Không đo độ mệt tích lũy.** Một chỉ số hay dùng hơn là PERCLOS, tỉ lệ thời gian mắt nhắm phần lớn (thường từ 80%) trong một khoảng thời gian. Module hiện chỉ xét từng lần nhắm liên tục.

### 4.2. Hạn chế của code

- **Ngưỡng không thống nhất:** ở đây là `0.25`, trong `eye_detection.py` là `0.21`.
- **Tên trạng thái không khớp:** `recorder.py` chờ `"BUON_NGU"` để chụp ảnh, module trả về `"DROWSY"`.
- **Dễ bị đặt lại:** chỉ một khung hình đo sai là bộ đếm về 0.
- **Mất mặt thì tắt còi:** người lái gục đầu khỏi khung hình có thể làm cảnh báo dừng.

## 5. Hướng cải tiến

- Hiệu chỉnh ngưỡng theo từng người lúc khởi động.
- Làm mượt EAR qua vài khung hình và dùng hai ngưỡng bật, tắt khác nhau (hysteresis).
- Kết hợp PERCLOS, ngáp và tư thế đầu.
- Giữ cảnh báo nếu mất mặt khi đang `DROWSY`.
- Dùng camera hồng ngoại khi lái ban đêm.
