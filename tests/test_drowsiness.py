import time
import numpy as np
import cv2
from src.drowsiness import DrowsinessDetector

def run_simulation_test():
    # Khởi tạo bộ phát hiện: ngưỡng EAR = 0.25, nhắm mắt quá 2.0 giây sẽ báo động
    detector = DrowsinessDetector(ear_threshold=0.25, drowsy_time_threshold=2.0)
    
    # Tạo một khung hình giả lập màu đen để test hiển thị hình ảnh
    dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)

    print("--- TÌNH HUỐNG 1: Chớp mắt bình thường (0.3 giây) ---")
    for _ in range(3):
        status, duration, _ = detector.update(ear_value=0.18) # Mắt nhắm
        print(f"Trạng thái: {status} | Thời gian nhắm: {duration:.2f}s")
        time.sleep(0.1)
    
    # Mở mắt lại
    status, duration, _ = detector.update(ear_value=0.32)
    print(f"Sau khi mở mắt -> Trạng thái: {status} | Thời gian nhắm: {duration:.2f}s\n")

    print("--- TÌNH HUỐNG 2: Ngủ gật (Nhắm mắt liên tục 2.5 giây) ---")
    for _ in range(25):
        frame_copy = dummy_frame.copy()
        status, duration, out_frame = detector.update(ear_value=0.15, frame=frame_copy)
        print(f"Trạng thái: {status} | Thời gian nhắm: {duration:.2f}s")
        
        cv2.imshow("Test Canh Bao Buon Ngu", out_frame)
        if cv2.waitKey(100) & 0xFF == ord('q'):
            break

    print("\n--- TÌNH HUỐNG 3: Tỉnh giấc sau cảnh báo ---")
    status, duration, out_frame = detector.update(ear_value=0.35, frame=dummy_frame.copy())
    print(f"Trạng thái: {status} | Còi đã tắt: {not detector.alert_system.is_alarm_on}")
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_simulation_test()

