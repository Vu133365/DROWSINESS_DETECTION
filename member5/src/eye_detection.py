"""Eye landmark detection and EAR calculation. To be implemented."""

from math import dist

LEFT_EYE_INDICES = [33, 160, 158, 133, 153, 144]
RIGHT_EYE_INDICES = [362, 385, 387, 263, 373, 380]

EAR_THRESHOLD = 0.21


def eye_aspect_ratio(points):
    """EAR = (|p2-p6| + |p3-p5|) / (2 * |p1-p4|)."""
    p1, p2, p3, p4, p5, p6 = points
    width = dist(p1, p4)
    if width == 0:
        return 0.0
    return (dist(p2, p6) + dist(p3, p5)) / (2.0 * width)


def detect_eyes(landmarks, threshold=EAR_THRESHOLD):
    """landmarks: kết quả FaceDetector.process (pixel) hoặc None."""
    if not landmarks:
        return None

    left = [landmarks[i] for i in LEFT_EYE_INDICES]
    right = [landmarks[i] for i in RIGHT_EYE_INDICES]
    ear = (eye_aspect_ratio(left) + eye_aspect_ratio(right)) / 2.0

    return {
        "ear": ear,
        "closed": ear < threshold,
        "left_eye": left,
        "right_eye": right,
    }


class EyeDetector:
    """Giao diện mà main.py yêu cầu (dùng lại eye_aspect_ratio và detect_eyes)."""

    def __init__(self, threshold=None):
        if threshold is None:
            try:
                from config import EAR_THRESHOLD as threshold
            except ImportError:
                threshold = EAR_THRESHOLD
        self.threshold = threshold

    def calculate(self, landmarks):
        result = detect_eyes(landmarks, self.threshold)
        if result is None:
            return None
        result["left_ear"] = eye_aspect_ratio(result["left_eye"])
        result["right_ear"] = eye_aspect_ratio(result["right_eye"])
        result["is_closed"] = result["closed"]
        return result


if __name__ == "__main__":
    import cv2
    from camera import Camera
    from face_detection import FaceDetector

    cam = Camera()
    if not cam.open():
        raise SystemExit("Không mở được webcam")
    detector = FaceDetector()
    try:
        while True:
            frame = cam.read()
            if frame is None:
                break
            result = detect_eyes(detector.process(frame))
            if result:
                for point in result["left_eye"] + result["right_eye"]:
                    cv2.circle(frame, point, 2, (0, 255, 0), -1)
                state = "CLOSED" if result["closed"] else "OPEN"
                cv2.putText(frame, f"EAR: {result['ear']:.2f} {state}",
                            (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1,
                            (0, 255, 0), 2)
            cv2.imshow("EAR test", frame)
            if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                break
    finally:
        detector.close()
        cam.release()
        cv2.destroyAllWindows()