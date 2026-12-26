"""Visual and audio alert utilities. To be implemented."""
import cv2
import threading
import platform
import time

try:
    from config import ALERT_SOUND_ENABLED
except ImportError:
    ALERT_SOUND_ENABLED = True

# Sử dụng winsound nếu chạy trên Windows, hoặc pygame/playsound nếu dùng đa nền tảng
try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False

class AlertSystem:
    def __init__(self, sound_file=None):
        self.is_alarm_on = False
        self.sound_file = sound_file
        self._thread = None

    def _play_sound_thread(self):
        """Phát âm thanh trong luồng riêng để tránh làm đứng hình camera."""
        while self.is_alarm_on:
            if HAS_WINSOUND and not self.sound_file:
                # Phát tiếng bíp tần số 2500Hz trong 700ms (Windows)
                winsound.Beep(2500, 700)
            elif HAS_WINSOUND:
                # Phát file .wav riêng trên Windows
                winsound.PlaySound(self.sound_file, winsound.SND_FILENAME)
            else:
                # Nếu dùng Linux/macOS hoặc có file .wav/.mp3 riêng, có thể dùng thư viện pygame
                # Ví dụ: pygame.mixer.Sound(self.sound_file).play()
                print("\a")  # Tiếng bíp mặc định của hệ thống terminal
                # cv2.waitKey(700)  # không dùng được ổn định trong luồng phụ
                time.sleep(0.7)

    def start_alarm(self):
        """Kích hoạt âm thanh cảnh báo."""
        if not ALERT_SOUND_ENABLED:
            return
        if not self.is_alarm_on:
            self.is_alarm_on = True
            if self._thread is not None and self._thread.is_alive():
                return  # luồng cũ chưa dừng, dùng tiếp
            t = threading.Thread(target=self._play_sound_thread, daemon=True)
            self._thread = t
            t.start()

    def stop_alarm(self):
        """Tắt âm thanh cảnh báo."""
        self.is_alarm_on = False

    def draw_visual_alert(self, frame, ear_value, closed_duration, status="DROWSY", show_info=True):
        """Vẽ cảnh báo hình ảnh lên khung hình (frame)."""
        h, w, _ = frame.shape

        if status == "DROWSY":
            # Vẽ viền đỏ nhấp nháy xung quanh màn hình
            cv2.rectangle(frame, (0, 0), (w, h), (0, 0, 255), 10)

            # Vẽ khung nền đỏ cho dòng chữ cảnh báo
            cv2.rectangle(frame, (w // 2 - 220, 20), (w // 2 + 220, 80), (0, 0, 255), -1)
            cv2.putText(
                frame, "CANH BAO: BUON NGU!", (w // 2 - 200, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 3
            )
            status_color = (0, 0, 255)
        elif status == "WARNING":
            cv2.putText(
                frame, "CHU Y: DANG NHAM MAT...", (w // 2 - 180, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2
            )
            status_color = (0, 255, 255)
        else:
            status_color = (0, 255, 0)

        if not show_info:  # main.py đã tự hiển thị thông số
            return frame

        # Hiển thị thông số EAR và thời gian nhắm mắt ở góc trên bên trái
        cv2.putText(
            frame, f"EAR: {ear_value:.2f}", (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2
        )
        cv2.putText(
            frame, f"Thoi gian nham mat: {closed_duration:.1f}s", (20, 75),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2
        )

        return frame


class AlertManager:
    """Giao diện mà main.py yêu cầu, dùng lại AlertSystem."""

    def __init__(self, alert_system=None):
        self.alert_system = alert_system or AlertSystem()

    def update(self, is_drowsy: bool) -> None:
        if is_drowsy:
            self.alert_system.start_alarm()
        else:
            self.alert_system.stop_alarm()

    def draw(self, frame, is_drowsy: bool):
        if is_drowsy:
            frame = self.alert_system.draw_visual_alert(
                frame, 0.0, 0.0, "DROWSY", show_info=False
            )
        return frame
