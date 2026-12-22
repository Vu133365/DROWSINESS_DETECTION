import cv2
import threading
import platform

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

    def _play_sound_thread(self):
        """Phát âm thanh trong luồng riêng để tránh làm đứng hình camera."""
        while self.is_alarm_on:
            if HAS_WINSOUND and not self.sound_file:
                # Phát tiếng bíp tần số 2500Hz trong 700ms (Windows)
                winsound.Beep(2500, 700)
            else:
                # Nếu dùng Linux/macOS hoặc có file .wav/.mp3 riêng, có thể dùng thư viện pygame
                # Ví dụ: pygame.mixer.Sound(self.sound_file).play()
                print("\a")  # Tiếng bíp mặc định của hệ thống terminal
                cv2.waitKey(700)

    def start_alarm(self):
        """Kích hoạt âm thanh cảnh báo."""
        if not self.is_alarm_on:
            self.is_alarm_on = True
            t = threading.Thread(target=self._play_sound_thread, daemon=True)
            t.start()

    def stop_alarm(self):
        """Tắt âm thanh cảnh báo."""
        self.is_alarm_on = False

    def draw_visual_alert(self, frame, ear_value, closed_duration, status="DROWSY"):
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

