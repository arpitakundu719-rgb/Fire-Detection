
import cv2
import time
import threading
import sys
import json

from datetime import datetime
from pathlib import Path
from ultralytics import YOLO


# ==========================================
# 1. PROJECT PATH
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

JSON_FILE = Path("D:/Fire_Detection_Project/database/fire_detection.json")


# ==========================================
# 2. IMPORT CONFIGURATION
# ==========================================

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config import (
    MODEL_PATH,
    SOURCE_TYPE,
    VIDEO_PATH,
    RTSP_URL,
    CONFIDENCE_THRESHOLD,
    IMAGE_SIZE,
    DISPLAY_VIDEO
)


# ==========================================
# 3. IMPORT DATABASE FUNCTIONS
# ==========================================

from database.db_manager import (
    create_tables,
    save_fire_event,
    update_fire_status
)


# Create database tables
create_tables()


# ==========================================
# 4. SHARED DASHBOARD DATA
# ==========================================

lock = threading.Lock()

latest_frame = None

fire_status = "NO FIRE"
camera_status = "STOPPED"

confidence = 0.0
total_events = 0

last_detection = "No fire detected yet"


# ==========================================
# 5. LOCATION-BASED FIRE COUNTING
# ==========================================

counted_fire_locations = []

LOCATION_THRESHOLD = 0.12


# ==========================================
# 6. SAVE JSON AND DATABASE DATA
# ==========================================

def save_fire_data():

    with lock:

        data = {
            "fire_status": fire_status,
            "camera_status": camera_status,
            "total_fire_events": total_events,
            "confidence": round(confidence, 2),
            "last_detection": last_detection,
            "fire_locations": [
                dict(location)
                for location in counted_fire_locations
            ]
        }

    # Update JSON file
    try:

        with JSON_FILE.open("w", encoding="utf-8") as file:

            json.dump(data, file, indent=4)

    except Exception as e:

        print("JSON Update Error:", e)

    # Update SQLite status table
    try:

        update_fire_status(data)

    except Exception as e:

        print("Database Status Update Error:", e)


# ==========================================
# 7. LOAD YOLO MODEL
# ==========================================

print("Loading Fire Detection Model...")

model = YOLO(str(MODEL_PATH))

print("YOLO Model Loaded Successfully")
print("Model Classes:", model.names)


# ==========================================
# 8. OPEN VIDEO SOURCE
# ==========================================

def open_video_source():

    if SOURCE_TYPE == "video":

        cap = cv2.VideoCapture(str(VIDEO_PATH))

    elif SOURCE_TYPE == "rtsp":

        cap = cv2.VideoCapture(RTSP_URL)

    else:

        raise ValueError("Invalid video source")

    return cap


# ==========================================
# 9. START FIRE DETECTION
# ==========================================

def start_fire_detection(stop_event=None):

    global latest_frame
    global fire_status
    global camera_status
    global confidence
    global total_events
    global last_detection

    if stop_event is None:
        stop_event = threading.Event()

    with lock:
        camera_status = "CONNECTING"
        latest_frame = None

    cap = None
    show_window = DISPLAY_VIDEO and __name__ == "__main__"

    try:
        cap = open_video_source()

        if not cap.isOpened():

            with lock:

                camera_status = "OFFLINE"
                fire_status = "NO FIRE"

            print("Error: Unable to connect to video source")

            return

        with lock:

            camera_status = "ONLINE"

        save_fire_data()

        print("Camera Connected Successfully")
        print("Fire Detection Started")

        if show_window:

            cv2.namedWindow("Fire Detection", cv2.WINDOW_NORMAL)
            cv2.resizeWindow("Fire Detection", 1280, 720)

        while not stop_event.is_set():

            # ==================================
            # READ VIDEO FRAME
            # ==================================

            ret, frame = cap.read()

            if not ret:

                print("Unable to read video frame")

                with lock:

                    camera_status = "OFFLINE"

                break

            height, width = frame.shape[:2]


            # ==================================
            # YOLO PREDICTION
            # ==================================

            results = model.predict(
                frame,
                conf=CONFIDENCE_THRESHOLD,
                imgsz=IMAGE_SIZE,
                verbose=False
            )


            # ==================================
            # FIRE DETECTION
            # ==================================

            fire_detected = False

            frame_confidence = 0.0

            fire_centers = []

            for result in results:

                if result.boxes is None:
                    continue

                for box in result.boxes:

                    class_id = int(box.cls[0])

                    conf = float(box.conf[0])

                    class_name = model.names[class_id]

                    if str(class_name).lower() == "fire":

                        fire_detected = True

                        frame_confidence = max(
                            frame_confidence,
                            conf
                        )

                        # Bounding box coordinates
                        x1, y1, x2, y2 = box.xyxy[0].tolist()

                        # Bounding box center
                        center_x = (x1 + x2) / 2
                        center_y = (y1 + y2) / 2

                        # Normalize coordinates
                        normalized_x = center_x / width
                        normalized_y = center_y / height

                        fire_centers.append({

                            "center_x": round(center_x, 2),

                            "center_y": round(center_y, 2),

                            "normalized_x": normalized_x,

                            "normalized_y": normalized_y,

                            "confidence": round(conf, 4)

                        })


            # ==========================================
            # LOCATION-BASED FIRE EVENT COUNTING
            # ==========================================

            detection_time = datetime.now().strftime(
                "%d-%m-%Y %H:%M:%S"
            )

            if fire_detected:

                for current_location in fire_centers:

                    new_location = True

                    with lock:

                        # Compare with previous locations
                        for old_location in counted_fire_locations:

                            distance = (

                                (
                                    current_location["normalized_x"]
                                    - old_location["normalized_x"]
                                ) ** 2

                                +

                                (
                                    current_location["normalized_y"]
                                    - old_location["normalized_y"]
                                ) ** 2

                            ) ** 0.5

                            # Same location detected again
                            if distance < LOCATION_THRESHOLD:

                                new_location = False

                                old_location["center_x"] = (
                                    current_location["center_x"]
                                )

                                old_location["center_y"] = (
                                    current_location["center_y"]
                                )

                                old_location["normalized_x"] = (
                                    current_location["normalized_x"]
                                )

                                old_location["normalized_y"] = (
                                    current_location["normalized_y"]
                                )

                                old_location["confidence"] = (
                                    current_location["confidence"]
                                )

                                old_location["last_detection_time"] = (
                                    detection_time
                                )

                                break


                        # ==================================
                        # NEW FIRE LOCATION
                        # ==================================

                        if new_location:

                            location_id = (
                                len(counted_fire_locations) + 1
                            )

                            new_fire_location = {

                                "location_id": location_id,

                                "center_x": current_location["center_x"],

                                "center_y": current_location["center_y"],

                                "normalized_x": current_location["normalized_x"],

                                "normalized_y": current_location["normalized_y"],

                                "confidence": current_location["confidence"],

                                "first_detection_time": detection_time,

                                "last_detection_time": detection_time

                            }

                            counted_fire_locations.append(
                                new_fire_location
                            )

                            total_events += 1

                            # Save new event to SQLite
                            save_fire_event(new_fire_location)

                            print("--------------------------------")

                            print("NEW FIRE LOCATION DETECTED!")

                            print("Location ID:", location_id)

                            print("Total Fire Events:", total_events)

                            print("--------------------------------")


                # ==================================
                # UPDATE FIRE STATUS
                # ==================================

                with lock:

                    fire_status = "FIRE DETECTED"

                    confidence = frame_confidence

                    last_detection = detection_time

            else:

                with lock:

                    fire_status = "NO FIRE"

                    confidence = 0.0


            # ==================================
            # UPDATE JSON AND SQLITE STATUS
            # ==================================

            # Updated every frame
            save_fire_data()


            # ==================================
            # DRAW BOUNDING BOXES
            # ==================================

            annotated_frame = results[0].plot()

            if fire_detected:

                label = "FIRE DETECTED"

                color = (0, 0, 255)

            else:

                label = "NO FIRE"

                color = (0, 255, 0)

            cv2.putText(
                annotated_frame,
                label,
                (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                color,
                3
            )


            # ==================================
            # DISPLAY TOTAL FIRE EVENTS
            # ==================================

            with lock:

                current_total = total_events

            cv2.putText(
                annotated_frame,
                f"Total Fire Events: {current_total}",
                (30, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 0),
                2
            )


            if show_window:

                cv2.imshow("Fire Detection", annotated_frame)

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break


            # ==================================
            # ENCODE FRAME FOR FLASK
            # ==================================

            success, buffer = cv2.imencode(
                ".jpg",
                annotated_frame
            )

            if success:

                with lock:

                    latest_frame = buffer.tobytes()


    except Exception as e:

        print("Fire Detection Error:", e)


    finally:

        if cap is not None:
            cap.release()

        with lock:

            camera_status = "STOPPED" if stop_event.is_set() else "OFFLINE"

            fire_status = "NO FIRE"

            confidence = 0.0

            latest_frame = None

        # Final JSON and database update
        save_fire_data()

        print("Camera Disconnected")
        print("Fire Detection Stopped")

        if show_window:

            cv2.destroyAllWindows()


# ==========================================
# 10. GENERATE LIVE VIDEO FRAMES
# ==========================================

def generate_frames():

    while True:

        with lock:

            frame = latest_frame

        if frame is None:

            time.sleep(0.05)

            continue

        yield (

            b"--frame\r\n"

            b"Content-Type: image/jpeg\r\n\r\n"

            + frame +

            b"\r\n"

        )


# ==========================================
# 11. GET DASHBOARD STATUS
# ==========================================

def get_detection_status():

    with lock:

        return {

            "fire_status": fire_status,

            "camera_status": camera_status,

            "confidence": confidence,

            "total_events": total_events,

            "last_detection": last_detection,

            "fire_locations": [
                dict(location)
                for location in counted_fire_locations[-20:]
            ]

        }


# ==========================================
# 12. RUN DIRECTLY
# ==========================================

if __name__ == "__main__":

    start_fire_detection()
