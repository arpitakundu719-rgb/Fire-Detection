const cameraFeed = document.getElementById("cameraFeed");
const cameraFrame = document.getElementById("cameraFrame");
const cameraBadge = document.getElementById("cameraBadge");
const startCameraButton = document.getElementById("startCamera");
const stopCameraButton = document.getElementById("stopCamera");
const cameraActionStatus = document.getElementById("cameraActionStatus");

cameraFeed.addEventListener("load", () => {
    cameraFrame.classList.add("has-frame");
});

function updateCameraControls(status) {
    const active = status === "CONNECTING" || status === "ONLINE";
    startCameraButton.disabled = active;
    stopCameraButton.disabled = !active;
    cameraActionStatus.textContent =
        status === "ONLINE" ? "Camera is running" :
        status === "CONNECTING" ? "Camera is starting" :
        status === "OFFLINE" ? "Camera is offline" : "Camera is stopped";
}

async function sendCameraAction(action) {
    startCameraButton.disabled = true;
    stopCameraButton.disabled = true;
    cameraActionStatus.textContent =
        action === "start" ? "Starting camera..." : "Stopping camera...";

    try {
        const response = await fetch(`/api/camera/${action}`, {
            method: "POST"
        });
        const result = await response.json();
        if (!response.ok) {
            throw new Error(result.error || `Camera request failed: ${response.status}`);
        }
        await updateDashboard();
    } catch (error) {
        cameraActionStatus.textContent = error.message;
        console.error("Camera action error:", error);
        await updateDashboard();
    }
}

startCameraButton.addEventListener("click", () => sendCameraAction("start"));
stopCameraButton.addEventListener("click", () => sendCameraAction("stop"));

async function updateDashboard() {
    try {
        const response = await fetch("/api/status", { cache: "no-store" });
        if (!response.ok) {
            throw new Error(`Status request failed: ${response.status}`);
        }

        const data = await response.json();
        const fireStatus = data.fire_status || "UNKNOWN";
        const cameraStatus = data.camera_status || "UNKNOWN";
        const locations = Array.isArray(data.fire_locations)
            ? data.fire_locations.slice(-20).reverse()
            : [];

        document.getElementById("fireStatus").textContent = fireStatus;
        document.getElementById("cameraStatus").textContent = cameraStatus;
        cameraBadge.className =
            `camera-status status-${cameraStatus.toLowerCase()}`;
        cameraFrame.classList.toggle("has-frame", cameraStatus === "ONLINE");
        updateCameraControls(cameraStatus);

        document.getElementById("confidence").textContent =
            `${(Number(data.confidence) * 100).toFixed(2)}%`;
        document.getElementById("totalEvents").textContent =
            Number(data.total_events) || 0;
        document.getElementById("lastDetection").textContent =
            data.last_detection || "No fire detected yet";

        document.getElementById("fireAlert").classList.toggle(
            "is-active",
            fireStatus === "FIRE DETECTED"
        );

        const eventList = document.getElementById("fireEventList");
        eventList.replaceChildren();
        document.getElementById("eventCount").textContent = locations.length;

        if (locations.length === 0) {
            const row = eventList.insertRow();
            const cell = row.insertCell();
            cell.colSpan = 3;
            cell.className = "empty-state";
            cell.textContent = "No fire events yet.";
            return;
        }

        locations.forEach((location) => {
            const row = eventList.insertRow();
            const values = [
                location.location_id ?? "",
                location.last_detection_time || location.first_detection_time || "",
                `${(Number(location.confidence) * 100).toFixed(1)}%`
            ];

            values.forEach((value) => {
                row.insertCell().textContent = value;
            });
        });
    } catch (error) {
        console.error("Dashboard update error:", error);
    }
}

updateDashboard();
window.setInterval(updateDashboard, 1500);
