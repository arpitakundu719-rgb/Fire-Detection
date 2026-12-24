
from flask import Flask, render_template, jsonify, Response

import threading

from Backend.fire_detection import (
    start_fire_detection,
    generate_frames,
    get_detection_status
)


app = Flask(
    __name__,
    template_folder="frontend/templates",
    static_folder="frontend/templates/static"
)

detection_thread = None
detection_thread_lock = threading.Lock()
detection_stop_event = None


def start_camera_worker():
    global detection_thread
    global detection_stop_event

    with detection_thread_lock:
        if detection_thread is not None and detection_thread.is_alive():
            return False

        detection_stop_event = threading.Event()
        detection_thread = threading.Thread(
            target=start_fire_detection,
            args=(detection_stop_event,),
            daemon=True
        )
        detection_thread.start()
        return True


def stop_camera_worker():
    with detection_thread_lock:
        if detection_thread is None or not detection_thread.is_alive():
            return True
        detection_stop_event.set()
        worker = detection_thread

    worker.join(timeout=10)
    return not worker.is_alive()


@app.route("/api/camera/start", methods=["POST"])
def start_camera():
    started = start_camera_worker()
    return jsonify({
        "camera_status": "CONNECTING" if started else get_detection_status()["camera_status"],
        "message": "Camera start requested" if started else "Camera is already running"
    })


@app.route("/api/camera/stop", methods=["POST"])
def stop_camera():
    stopped = stop_camera_worker()
    if not stopped:
        return jsonify({"error": "Camera worker did not stop in time"}), 503

    return jsonify({
        "camera_status": get_detection_status()["camera_status"],
        "message": "Camera stopped"
    })


# =====================================
# HOME PAGE
# =====================================

@app.route("/")
def home():

    return render_template("index.html")


# =====================================
# FIRE STATUS API
# =====================================

@app.route("/api/status")
def api_status():

    return jsonify(get_detection_status())


# =====================================
# LIVE VIDEO API
# =====================================

@app.route("/video_feed")
def video_feed():

    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


# =====================================
# START APPLICATION
# =====================================

if __name__ == "__main__":
    print("Starting Flask Fire Detection Dashboard...")

    app.run(
        host="127.0.0.1",
        port=5001,
        debug=False,
        threaded=True
    )