
import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent / "fire_detection.db"


# ==========================================
# 1. CONNECT TO DATABASE
# ==========================================

def get_connection():

    return sqlite3.connect(DATABASE_PATH)


# ==========================================
# 2. CREATE DATABASE TABLES
# ==========================================

def create_tables():

    connection = get_connection()
    cursor = connection.cursor()

    # Store individual fire events
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fire_events (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            location_id INTEGER UNIQUE,

            center_x REAL,
            center_y REAL,

            confidence REAL,

            first_detection_time TEXT,
            last_detection_time TEXT

        )
    """)

    # Store latest dashboard status
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fire_status (

            id INTEGER PRIMARY KEY,

            fire_status TEXT,

            camera_status TEXT,

            total_fire_events INTEGER,

            confidence REAL,

            last_detection TEXT,

            updated_at TEXT

        )
    """)

    connection.commit()
    connection.close()

    print("Database tables created successfully")


# ==========================================
# 3. INSERT OR UPDATE FIRE EVENT
# ==========================================

def save_fire_event(location):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO fire_events (
            location_id,
            center_x,
            center_y,
            confidence,
            first_detection_time,
            last_detection_time
        )
        VALUES (?, ?, ?, ?, ?, ?)

        ON CONFLICT(location_id)
        DO UPDATE SET

            center_x = excluded.center_x,
            center_y = excluded.center_y,
            confidence = excluded.confidence,
            last_detection_time = excluded.last_detection_time
    """, (
        location["location_id"],
        location["center_x"],
        location["center_y"],
        location["confidence"],
        location["first_detection_time"],
        location["last_detection_time"]
    ))

    connection.commit()
    connection.close()


# ==========================================
# 4. UPDATE LATEST FIRE STATUS
# ==========================================

def update_fire_status(data):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO fire_status (
            id,
            fire_status,
            camera_status,
            total_fire_events,
            confidence,
            last_detection,
            updated_at
        )
        VALUES (1, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)

        ON CONFLICT(id)
        DO UPDATE SET

            fire_status = excluded.fire_status,
            camera_status = excluded.camera_status,
            total_fire_events = excluded.total_fire_events,
            confidence = excluded.confidence,
            last_detection = excluded.last_detection,
            updated_at = CURRENT_TIMESTAMP
    """, (
        data["fire_status"],
        data["camera_status"],
        data["total_fire_events"],
        data["confidence"],
        data["last_detection"]
    ))

    connection.commit()
    connection.close()
