"""Drowsiness decision logic. To be implemented."""
import time
try:
    from src.alert import AlertSystem
except ImportError:
    from alert import AlertSystem  # khi chạy: python src/main.py

class DrowsinessDetector:
    def __init__(self, ear_threshold=0.25, drowsy_time_threshold=2.0, sound_file=None):
        """
        :param ear_threshold: Ngưỡng tỉ lệ mở mắt (EAR). Dưới ngưỡng này coi là nhắm mắt.
        :param drowsy_time_threshold: Thời gian nhắm mắt liên tục (giây) để kích hoạt cảnh báo.
        """
        self.ear_threshold = ear_threshold
        self.drowsy_time_threshold = drowsy_time_threshold

        self.eye_closed_start_time = None
        self.closed_duration = 0.0
        self.status = "NORMAL"  # Các trạng thái: NORMAL, WARNING, DROWSY

        self.alert_system = AlertSystem(sound_file=sound_file)

    def update(self, ear_value, frame=None):
        """
        Cập nhật chỉ số EAR mỗi khung hình để kiểm tra trạng thái buồn ngủ.
        :param ear_value: Giá trị EAR trung bình của 2 mắt (từ module nhận diện khuôn mặt).
        :param frame: Khung hình hiện tại từ camera (nếu muốn vẽ cảnh báo trực tiếp).
        :return: (status, closed_duration, processed_frame)
        """
        current_time = time.time()

        # Không thấy mặt/mắt: reset bộ đếm và tắt còi
        if ear_value is None:
            self.eye_closed_start_time = None
            self.closed_duration = 0.0
            self.status = "NORMAL"
            self.alert_system.stop_alarm()
            return self.status, self.closed_duration, frame

        # Kiểm tra nếu mắt đang nhắm (EAR nhỏ hơn ngưỡng)
        if ear_value < self.ear_threshold:
            if self.eye_closed_start_time is None:
                self.eye_closed_start_time = current_time

            # Tính thời gian đã nhắm mắt liên tục
            self.closed_duration = current_time - self.eye_closed_start_time

            if self.closed_duration >= self.drowsy_time_threshold:
                self.status = "DROWSY"
                self.alert_system.start_alarm()
            else:
                self.status = "WARNING"
        else:
            # Người lái đã mở mắt -> Reset bộ đếm và tắt còi
            self.eye_closed_start_time = None
            self.closed_duration = 0.0
            self.status = "NORMAL"
            self.alert_system.stop_alarm()

        # Vẽ giao diện cảnh báo nếu có truyền frame vào
        if frame is not None:
            frame = self.alert_system.draw_visual_alert(
                frame, ear_value, self.closed_duration, self.status
            )

        return self.status, self.closed_duration, frame