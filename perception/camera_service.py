"""
Camera Service — OpenCV-Based Face Detection, Motion Tracking & Environment Sensing.
Runs in a background thread. Captures from /dev/video0 (front camera on LT777).
Publishes FaceDetected, MotionDetected, BrightnessChanged events to the bus.

Optimized for Intel Atom x5: Haar cascades, 320x240 @ 5fps, < 80MB RAM.
"""

import os
import threading
import time
from typing import Dict, Any, Optional, List

from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus

# OpenCV is optional — gracefully degrade
try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False


class CameraService:
    """
    Dedicated camera service for face detection, motion tracking, and environment monitoring.
    Runs in a background thread at ~5 fps to keep CPU usage low on Atom.
    """

    def __init__(
        self,
        bus: EventBus = default_bus,
        camera_index: int = 0,
        frame_width: int = 320,
        frame_height: int = 240,
        target_fps: float = 5.0,
    ):
        self.bus = bus
        self.camera_index = camera_index
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.target_fps = target_fps
        self.frame_interval = 1.0 / target_fps

        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._cap = None
        self._face_cascade = None
        self._qr_detector = None
        self._prev_gray: Optional[Any] = None

        # State tracking
        self._last_face_time = 0.0
        self._last_brightness = -1.0
        self._face_present = False
        self._person_present = False
        self._last_person_left_time = 0.0
        self._current_face_box: Optional[Dict[str, float]] = None

        # Face capture for registration
        self._capture_face_flag = False
        self._captured_face: Optional[Any] = None
        self._capture_name: str = ""

    def start(self) -> bool:
        """Start the camera service. Returns False if OpenCV not available."""
        if not CV2_AVAILABLE:
            print("[Pixie.Camera] OpenCV not installed. Camera disabled.")
            print("  Install with: pip install opencv-python-headless")
            return False

        # Load Haar cascade for face detection
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        fallback_path = "/usr/share/opencv4/haarcascades/haarcascade_frontalface_default.xml"
        
        if not os.path.isfile(cascade_path):
            if os.path.isfile(fallback_path):
                cascade_path = fallback_path
            else:
                print(f"[Pixie.Camera] Haar cascade not found at {cascade_path} or {fallback_path}")
                return False

        self._face_cascade = cv2.CascadeClassifier(cascade_path)
        if self._face_cascade.empty():
            print("[Pixie.Camera] Failed to load Haar cascade classifier.")
            return False

        self._qr_detector = cv2.QRCodeDetector()

        # Open camera
        try:
            self._cap = cv2.VideoCapture(self.camera_index)
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
            self._cap.set(cv2.CAP_PROP_FPS, self.target_fps)

            if not self._cap.isOpened():
                print(f"[Pixie.Camera] Cannot open camera {self.camera_index}")
                return False
        except Exception as e:
            print(f"[Pixie.Camera] Camera open error: {e}")
            return False

        self._running = True
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()
        print(f"[Pixie.Camera] Camera service ONLINE at {self.target_fps} fps.")
        return True

    def stop(self) -> None:
        """Stop the camera service."""
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=3.0)
        if self._cap:
            self._cap.release()
        print("[Pixie.Camera] Camera service stopped.")

    def request_face_capture(self, name: str) -> None:
        """Request a face capture for person registration."""
        self._capture_face_flag = True
        self._capture_name = name
        print(f"[Pixie.Camera] Face capture requested for '{name}'")

    def get_last_face_position(self) -> Optional[Dict[str, float]]:
        """Get the last detected face position (normalized -1 to 1)."""
        return self._current_face_box

    def _capture_loop(self) -> None:
        """Main camera processing loop at target_fps."""
        while self._running:
            loop_start = time.time()

            try:
                ret, frame = self._cap.read()
                if not ret or frame is None:
                    time.sleep(0.1)
                    continue

                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

                # --- Face Detection ---
                self._detect_faces(gray, frame)

                # --- QR Code Detection ---
                self._detect_qr_codes(frame)

                # --- Motion Detection ---
                self._detect_motion(gray)

                # --- Brightness Monitoring ---
                self._check_brightness(gray)

                # --- Face Capture for Registration ---
                if self._capture_face_flag and self._current_face_box:
                    self._do_face_capture(gray)

                self._prev_gray = gray.copy()

            except Exception as e:
                print(f"[Pixie.Camera] Frame processing error: {e}")

            # Throttle to target FPS
            elapsed = time.time() - loop_start
            sleep_time = self.frame_interval - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

    def _detect_faces(self, gray: Any, frame: Any) -> None:
        """Detect faces using Haar cascade and publish events."""
        faces = self._face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.3,
            minNeighbors=4,
            minSize=(60, 60),
            flags=cv2.CASCADE_SCALE_IMAGE,
        )

        now = time.time()

        if len(faces) > 0:
            if len(faces) > 1:
                self.bus.publish(Event(
                    event_type="MultipleFacesDetected",
                    payload={"count": len(faces)},
                    source="perception.camera"
                ))

            # Take the largest face (closest person)
            largest = max(faces, key=lambda f: f[2] * f[3])
            x, y, w, h = largest

            # Normalize to -1.0 to 1.0 range
            center_x = ((x + w / 2) / self.frame_width) * 2.0 - 1.0
            center_y = ((y + h / 2) / self.frame_height) * 2.0 - 1.0
            # Mirror X axis (front camera is mirrored)
            center_x = -center_x

            face_size = (w * h) / (self.frame_width * self.frame_height)

            self._current_face_box = {
                "center_x": round(center_x, 3),
                "center_y": round(center_y, 3),
                "size": round(face_size, 4),
                "x": int(x), "y": int(y), "w": int(w), "h": int(h),
            }
            self._last_face_time = now

            if not self._face_present:
                self._face_present = True
                self._person_present = True
                self.bus.publish(Event(
                    event_type=EventTypes.PERSON_DETECTED,
                    payload={
                        "face": self._current_face_box,
                        "timestamp": now,
                    },
                    source="perception.camera"
                ))

            # Always publish face position for gaze tracking
            self.bus.publish(Event(
                event_type="FacePosition",
                payload=self._current_face_box,
                source="perception.camera"
            ))

        else:
            self._current_face_box = None

            # Face lost timeout (3 seconds)
            if self._face_present and (now - self._last_face_time > 3.0):
                self._face_present = False

            # Person left timeout (30 seconds of no face)
            if self._person_present and (now - self._last_face_time > 30.0):
                self._person_present = False
                self.bus.publish(Event(
                    event_type=EventTypes.PERSON_LEFT,
                    payload={"timestamp": now},
                    source="perception.camera"
                ))

    def _detect_qr_codes(self, frame: Any) -> None:
        """Scan frame for QR codes."""
        if not self._qr_detector:
            return
        try:
            data, bbox, _ = self._qr_detector.detectAndDecode(frame)
            if data:
                # Basic validation for JSON-like string
                if "wifi_ssid" in data and "wifi_pass" in data:
                    self.bus.publish(Event(
                        event_type="QrCodeConfigEvent",
                        payload={"data": data},
                        source="perception.camera"
                    ))
                    print(f"[Pixie.Camera] Valid QR Configuration Detected!")
        except Exception as e:
            pass

    def _detect_motion(self, gray: Any) -> None:
        """Detect motion via frame differencing."""
        if self._prev_gray is None:
            return

        diff = cv2.absdiff(self._prev_gray, gray)
        _, thresh = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)
        motion_pixels = np.sum(thresh > 0)
        total_pixels = gray.shape[0] * gray.shape[1]
        motion_ratio = motion_pixels / total_pixels

        if motion_ratio > 0.02:  # More than 2% of pixels changed
            self.bus.publish(Event(
                event_type=EventTypes.MOTION_DETECTED,
                payload={"delta": round(motion_ratio, 4)},
                source="perception.camera"
            ))

    def _check_brightness(self, gray: Any) -> None:
        """Monitor room brightness from average frame luminance."""
        avg_brightness = float(np.mean(gray))  # 0-255
        normalized = round(avg_brightness / 255.0, 2)  # 0.0-1.0

        # Classify
        if normalized < 0.15:
            level = "dark"
            # If a face is present but room is dark, we are coding in the dark!
            if self._face_present:
                self.bus.publish(Event(
                    event_type="DarkRoomCodingDetected",
                    payload={"brightness": normalized},
                    source="perception.camera"
                ))
        elif normalized < 0.35:
            level = "dim"
        elif normalized < 0.7:
            level = "normal"
        else:
            level = "bright"

        # Only publish on significant changes
        if abs(normalized - self._last_brightness) > 0.1:
            self._last_brightness = normalized
            self.bus.publish(Event(
                event_type="BrightnessChanged",
                payload={
                    "brightness": normalized,
                    "level": level,
                },
                source="perception.camera"
            ))

    def _do_face_capture(self, gray: Any) -> None:
        """Capture current face region for person registration."""
        if self._current_face_box:
            x = self._current_face_box["x"]
            y = self._current_face_box["y"]
            w = self._current_face_box["w"]
            h = self._current_face_box["h"]

            face_roi = gray[y:y+h, x:x+w]
            # Resize to standard 128x128 for embedding
            face_resized = cv2.resize(face_roi, (128, 128))

            # Create a simple histogram-based embedding (lightweight, no DNN needed)
            # LBP-like feature: divide into 8x8 grid, compute histogram per cell
            embedding = self._compute_face_embedding(face_resized)

            self.bus.publish(Event(
                event_type="FaceCaptured",
                payload={
                    "name": self._capture_name,
                    "embedding": embedding,
                    "face_box": self._current_face_box,
                },
                source="perception.camera"
            ))

            self._capture_face_flag = False
            self._captured_face = face_resized
            print(f"[Pixie.Camera] Face captured for '{self._capture_name}' (embedding: {len(embedding)} dims)")

    @staticmethod
    def _compute_face_embedding(face_img: Any) -> List[float]:
        """
        Compute a lightweight face embedding using Local Binary Pattern histograms.
        No deep learning needed — works on Atom CPU.
        Produces a 128-dimensional feature vector.
        """
        # Divide 128x128 face into an 8x8 grid of 16x16 cells
        cell_size = 16
        grid = 8
        histograms = []

        for row in range(grid):
            for col in range(grid):
                cell = face_img[
                    row * cell_size : (row + 1) * cell_size,
                    col * cell_size : (col + 1) * cell_size,
                ]
                # Compute normalized intensity histogram (2 bins: light/dark split)
                mean_val = float(np.mean(cell))
                std_val = float(np.std(cell))
                histograms.append(mean_val / 255.0)
                histograms.append(std_val / 128.0)

        # Normalize to unit vector for cosine similarity matching
        magnitude = sum(x * x for x in histograms) ** 0.5
        if magnitude > 0:
            histograms = [x / magnitude for x in histograms]

        return histograms
