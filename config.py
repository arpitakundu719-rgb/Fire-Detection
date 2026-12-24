
from pathlib import Path


# =====================================
# 1. PROJECT DIRECTORY
# =====================================

BASE_DIR = Path(__file__).resolve().parent


# =====================================
# 2. YOLO MODEL CONFIGURATION
# =====================================

MODEL_PATH = r"D:\\Fire_Detection_Project\\Models\\fire_smoke_best.pt"

DATABASE_PATH = r"D:\\Fire_Detection_Project\\database\\fire_detection.db"


# =====================================
# 3. VIDEO SOURCE CONFIGURATION
# =====================================

# Select input source: "video" or "rtsp"

SOURCE_TYPE = "video"


# Video footage path
VIDEO_PATH =r"C:\Users\Arpita Kundu\Downloads\4116863-hd_1920_1080_30fps.mp4"

# RTSP CCTV camera URL
RTSP_URL = "rtsp://username:password@camera_ip:554/stream"


# =====================================
# 4. FIRE DETECTION SETTINGS
# =====================================

CONFIDENCE_THRESHOLD = 0.50

IMAGE_SIZE = 640


# =====================================
# 5. DISPLAY CONFIGURATION
# =====================================

DISPLAY_VIDEO = False
