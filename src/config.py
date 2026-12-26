"""Shared configuration values."""

"""
CONFIGURATION
Hệ thống phát hiện và cảnh báo người lái xe buồn ngủ
"""

# ==================================
# 1. CAMERA CONFIGURATION
# ==================================

CAMERA_INDEX = 0

FRAME_WIDTH = 1280
FRAME_HEIGHT = 720

CAMERA_FPS = 30


# ==================================
# 2. FACE DETECTION CONFIGURATION
# ==================================

MIN_DETECTION_CONFIDENCE = 0.5
MIN_TRACKING_CONFIDENCE = 0.5

MAX_NUM_FACES = 1


# ==================================
# 3. EYE DETECTION CONFIGURATION
# ==================================

EAR_THRESHOLD = 0.22

# Thời gian nhắm mắt liên tục để kích hoạt cảnh báo
CLOSED_EYE_SECONDS = 1.5
CAMERA_INDEX = 0

# Bật/tắt hiển thị các điểm landmark
SHOW_LANDMARKS = True


# ==================================
# 4. DROWSINESS CONFIGURATION
# ==================================

ENABLE_DROWSINESS_DETECTION = True

# Khoảng thời gian mất dữ liệu mắt trước khi reset
NO_FACE_RESET_SECONDS = 1.0


# ==================================
# 5. ALERT CONFIGURATION
# ==================================

ALERT_SOUND_ENABLED = True

ALERT_REPEAT_SECONDS = 2.0

ALERT_MESSAGE = "WARNING: DRIVER DROWSINESS DETECTED!"


# ==================================
# 6. DISPLAY CONFIGURATION
# ==================================

WINDOW_NAME = "Driver Drowsiness Detection"

SHOW_FPS = True
SHOW_EAR = True
SHOW_STATUS = True

# Màu hiển thị theo định dạng BGR của OpenCV
COLOR_NORMAL = (0, 255, 0)
COLOR_WARNING = (0, 0, 255)
COLOR_TEXT = (255, 255, 255)


# ==================================
# 7. SYSTEM CONFIGURATION
# ==================================

EXIT_KEYS = (ord("q"), 27)

DEBUG_MODE = False