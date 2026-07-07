"""
Vision Perception Adapter.
Provides light-weight motion and physical workspace presence detection.
Emits MotionDetected, PersonEntered, and PersonLeft domain events.
"""

import time
from typing import Dict, Any, Optional
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus

class VisionPerception:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.person_present = False
        self.last_motion_time = 0.0
        self.motion_threshold = 0.15

    def process_frame_delta(self, motion_delta: float) -> Dict[str, Any]:
        now = time.time()
        motion_detected = motion_delta >= self.motion_threshold

        if motion_detected:
            self.last_motion_time = now
            self.bus.publish(Event(
                event_type="MotionDetected",
                payload={"delta": round(motion_delta, 3)},
                source="perception.vision"
            ))

            if not self.person_present:
                self.person_present = True
                self.bus.publish(Event(
                    event_type="PersonEntered",
                    payload={"timestamp": now},
                    source="perception.vision"
                ))
        else:
            # Person left if no motion detected for > 30 seconds
            if self.person_present and (now - self.last_motion_time > 30.0):
                self.person_present = False
                self.bus.publish(Event(
                    event_type="PersonLeft",
                    payload={"timestamp": now},
                    source="perception.vision"
                ))

        return {
            "motion_detected": motion_detected,
            "person_present": self.person_present,
            "motion_delta": round(motion_delta, 3),
            "timestamp": now,
        }
