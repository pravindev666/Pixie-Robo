"""
Gaze Tracker.
Evaluates gaze alignment and eye contact duration based on face coordinates.
Emits EyeContactStarted and EyeContactEnded events.
"""

from typing import Dict, Any, Optional
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus
from perception.face_state import FaceState

class GazeTracker:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.is_eye_contact_active = False

    def evaluate(self, face: Optional[FaceState]) -> bool:
        if not face:
            if self.is_eye_contact_active:
                self.is_eye_contact_active = False
                self.bus.publish(Event(
                    event_type="EyeContactEnded",
                    payload={},
                    source="perception.gaze_tracker"
                ))
            return False

        # Eye contact alignment check: central coordinate region
        in_zone = abs(face.center_x) < 0.25 and abs(face.center_y) < 0.25
        
        if in_zone and not self.is_eye_contact_active:
            self.is_eye_contact_active = True
            face.is_eye_contact = True
            self.bus.publish(Event(
                event_type="EyeContactStarted",
                payload=face.to_dict(),
                source="perception.gaze_tracker"
            ))
        elif not in_zone and self.is_eye_contact_active:
            self.is_eye_contact_active = False
            face.is_eye_contact = False
            self.bus.publish(Event(
                event_type="EyeContactEnded",
                payload=face.to_dict(),
                source="perception.gaze_tracker"
            ))

        return self.is_eye_contact_active
