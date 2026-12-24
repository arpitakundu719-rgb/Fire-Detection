# 🔥 Fire Detection and Monitoring System

## 1. Project Overview

The Fire Detection and Monitoring System is a computer vision-based project that detects fire using a trained YOLO model.

The system processes video footage or live CCTV camera streams through RTSP. When fire is detected, the system identifies its location, calculates the confidence score, and updates the fire event count.

Detection information is stored in a JSON file and an SQLite database. A Flask-based web dashboard displays the fire detection status and live camera feed.

## 2. Project Objectives

- Detect fire using YOLO object detection.
- Connect CCTV cameras using RTSP.
- Support video-based fire detection.
- Identify different fire locations.
- Count new fire locations.
- Avoid increasing the event count for repeated detections at the same location.
- Store fire detection information in JSON.
- Store fire events and status in SQLite.
- Display real-time detection information on a Flask dashboard.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| YOLO | Fire detection model |
| OpenCV | Video processing |
| Flask | Web application and dashboard |
| SQLite | Database management |
| JSON | Detection data storage |
| HTML | Dashboard structure |
| CSS | Dashboard styling |
| JavaScript | Dashboard updates |
| RTSP | Live CCTV camera connection |

## 4. Project Folder Structure

```text
Fire_Detection_Project/
│
├── config.py
├── README.md
├── requirements.txt
│
├── Models/
│   └── best.pt
│
├── Database/
│   ├── fire_detection.json
│   ├── fire_detection.db
│   └── db_manager.py
│
├── Backend/
│   ├── __init__.py
│   └── fire_detection.py
│
├── Frontend/
│   ├── app.py
│   │
│   ├── templates/
│   │   └── index.html
│   │
│   └── static/
│       ├── css/
│       │   └── style.css
│       │
│       ├── js/
│       │   └── script.js
│       │
│       └── images/
│
└── Logs/
    └── application.log
```

## 5. Project Modules

### A. Configuration Module (`config.py`)

Stores the main project configuration.

- YOLO model path
- Video source type
- Video file path
- RTSP camera URL
- Confidence threshold
- Image size
- Video display settings

### B. Fire Detection Module (`fire_detection.py`)

Performs fire detection using the trained YOLO model.

Main operations:

- Open video or RTSP camera.
- Read video frames using OpenCV.
- Perform YOLO predictions.
- Detect fire objects.
- Extract bounding box coordinates.
- Calculate confidence scores.
- Identify new fire locations.
- Update fire detection information.

### C. Database Module (`db_manager.py`)

Manages the SQLite database.

Main operations:

- Create database tables.
- Insert new fire events.
- Update existing fire event records.
- Update the latest fire detection status.

### D. JSON Storage (`fire_detection.json`)

Stores the latest fire detection information.

The JSON file contains:

- Fire status
- Camera status
- Total fire events
- Confidence score
- Last detection time
- Fire location details
- First and last detection times

### E. Frontend Module (`Frontend/`)

Provides a web-based monitoring dashboard using Flask.

Dashboard features:

- Fire detection status
- Confidence score
- Total fire events
- Camera connection status
- Live CCTV camera feed
- Last fire detection time

The dashboard shows the processed camera feed on the left and fire status,
summary metrics, and recent detections on the right. The feed is served in the
browser; `DISPLAY_VIDEO` is disabled by default so detection does not open an
OpenCV window.

## 6. Fire Event Counting Logic

The system uses location-based counting.

1. YOLO detects fire in a video frame.
2. The bounding box centre coordinates are calculated.
3. The current location is compared with previously recorded fire locations.
4. If the location is already recorded, its latest confidence and detection time are updated.
5. If a new location is detected, a new fire event is added.
6. The total fire event count increases by one.

**Important:** Repeated detections at the same location do not increase the event count.

## 7. Data Storage

The project uses two storage systems.

### JSON File

Stores the latest fire detection information in:

`Database/fire_detection.json`

### SQLite Database

Database file:

`Database/fire_detection.db`

Database tables:

| Table Name | Description |
|---|---|
| fire_events | Stores individual fire location records |
| fire_status | Stores the latest fire and camera status |

The database can be viewed using DB Browser for SQLite.

## 8. Installation and Setup

### Step 1: Install Python

Install Python and verify the installation:

```bash
python --version
```

### Step 2: Install Required Libraries

Open the terminal in the project directory.

```bash
pip install -r requirements.txt
```

### Step 3: Configure the Project

Open `config.py` and configure the following:

- Model path
- Video source type
- Video file path
- RTSP URL
- Confidence threshold
- Image size

### Step 4: Configure Video Source

For video-based detection:

```python
SOURCE_TYPE = "video"
```

For live CCTV detection:

```python
SOURCE_TYPE = "rtsp"
```

Enter your actual CCTV RTSP URL in `config.py`.

### Step 5: Check the YOLO Model

Place your trained model inside:

`Models/best.pt`

Make sure the model contains the correct fire class.

### Step 6: Run the Application

From the project root directory, execute:

```bash
python app.py
```

### Step 7: Open the Dashboard

Open your browser and visit:

```text
http://127.0.0.1:5001
```

Use **Start Camera** and **Stop Camera** in the dashboard to control the
detection worker.

## 9. Expected Output

After successfully running the project:

- The camera connects to the system.
- YOLO detects fire in the video stream.
- Bounding boxes appear around detected fire.
- Fire confidence scores are calculated.
- New fire locations are counted.
- JSON data is updated.
- SQLite database records are updated.
- The Flask dashboard displays the latest information.

## 10. Database Verification

To verify the stored data:

1. Open DB Browser for SQLite.
2. Open `Database/fire_detection.db`.
3. Select the `fire_events` table.
4. Check the detected fire locations.
5. Select the `fire_status` table.
6. Check the latest fire and camera status.
7. Click Refresh to view updated records.

## 11. Future Improvements

- Add email or SMS fire alerts.
- Add multiple CCTV camera support.
- Add fire detection history and reports.
- Add automatic incident screenshots.
- Improve fire location tracking.
- Add downloadable detection reports.
- Deploy the dashboard on a server.

## 12. Conclusion

The Fire Detection and Monitoring System provides an automated approach to detecting fire using computer vision"# Fire-Detection" 
