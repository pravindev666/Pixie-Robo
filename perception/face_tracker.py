"""
Face Tracking Engine.
Detects face position, tracks coordinates, handles lost targets naturally, and publishes events.
Does NOT manipulate frontend rendering directly.
Emits FaceDetected, FaceMoved, FaceLost events.
"""

import time
from typing import Dict, Any, Optional
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus
from perception.face_state import FaceState
from perception.gaze_tracker import GazeTracker

class FaceTracker:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.gaze_tracker = GazeTracker(bus)
        self.current_face: Optional[FaceState] = None
        self.last_seen_time: float = 0.0

    def update_face(self, norm_x: float, norm_y: float, width: float = 0.2, height: float = 0.2, confidence: float = 0.9) -> FaceState:
        now = time.time()
        dist = round(1.0 - (width * height), 2)
        
        is_new = self.current_face is None
        
        face = FaceState(
            face_id="face_session_01",
            center_x=max(-1.0, min(1.0, norm_x)),
            center_y=max(-1.0, min(1.0, norm_y)),
            width=width,
            height=height,
            distance=dist,
            confidence=confidence,
            timestamp=now,
        )

        self.gaze_tracker.evaluate(face)
        self.current_face = face
        self.last_seen_time = now

        payload = face.to_dict()

        if is_new:
            self.bus.publish(Event(
                event_type="FaceDetected",
                payload=payload,
                source="perception.face_tracker"
            ))
        else:
            self.bus.publish(Event(
                event_type="FaceMoved",
                payload=payload,
                source="perception.face_tracker"
            ))

        return face

    def check_face_lost(self) -> bool:
        now = time.time()
        if self.current_face and (now - self.last_seen_time > 1.5):
            self.bus.publish(Event(
                event_type="FaceLost",
                payload={"last_face_id": self.current_face.face_id},
                source="perception.face_tracker"
            ))
            self.current_face = None
            self.gaze_tracker.evaluate(None)
            return True
        return False
