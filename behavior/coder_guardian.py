"""
Coder Guardian Subsystem (Vibe-Coder Health & Posture Protection).
Designed for dedicated hardware (LT777) overlooking the user at their main workstation.

Tracks:
1. Static Posture Timer: Face bounding box center_x/center_y barely moving for N minutes -> PostureStagnant.
2. Forward Head Creep: Face bounding box size growing over a session (leaning into screen) -> ScreenCreepDetected.
3. Flow-State Health Override: Overrides Ambient Initiative filter past a hard ceiling (90 min unbroken focus).
4. Hydration Hard Ceiling: Gentle reminder -> Pixie thirsty mirror -> 120 min forced SAFETY override.
5. Occlusion-Aware Timers: Pauses stillness & focus timers when camera lens is occluded/covered.
6. Micro-Break & Stretch Coaching: Embodied "copy me" animated stretch prompts.
"""

import time
from typing import Dict, Any, Optional
from events.contracts import Event
from events.event_bus import default_bus, EventBus
from perception.gaze_utility import GazeUtility

class CoderGuardian:
    """
    Monitors posture, head stillness, forward creep, and flow-state durations
    from the overlooking camera, publishing health events and stretch prompts.
    """

    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus

        # Posture & Motion State
        self.last_face_pos: Optional[Dict[str, float]] = None
        self.stillness_start_time = time.time()
        self.initial_face_size: Optional[float] = None
        self.continuous_focus_start = time.time()

        # Escalation Levels & Occlusion State
        self.hydration_skips = 0
        self.is_occluded = False

        # Subscribe to domain events
        self.bus.subscribe("FacePosition", self._on_face_position)
        self.bus.subscribe("PersonDetected", self._on_person_detected)
        self.bus.subscribe("PersonLeft", self._on_person_left)
        self.bus.subscribe("DarkRoomCodingDetected", self._on_dark_room)

    def _on_person_detected(self, event: Event) -> None:
        now = time.time()
        self.stillness_start_time = now
        self.continuous_focus_start = now
        self.initial_face_size = None

    def _on_person_left(self, event: Event) -> None:
        now = time.time()
        self.stillness_start_time = now
        self.continuous_focus_start = now
        self.initial_face_size = None
        self.hydration_skips = 0

    def _on_dark_room(self, event: Event) -> None:
        """Nudge the user if they are coding in a pitch black room."""
        now = time.time()
        if not hasattr(self, 'last_dark_nudge'):
            self.last_dark_nudge = 0.0
        
        # Cooldown of 4 hours
        if (now - self.last_dark_nudge) > 14400.0:
            self.last_dark_nudge = now
            self.bus.publish(Event(
                event_type=EventTypes.ACTION_REQUESTED if hasattr(EventTypes, 'ACTION_REQUESTED') else "ActionRequested",
                payload={
                    "speech": "Your monitor is the only light in the room. Turn on a desk lamp to save your eyes.",
                    "animation": "look_around"
                },
                source="behavior.coder_guardian"
            ))

    def _on_face_position(self, event: Event) -> None:
        p = event.payload
        now = time.time()
        cx = p.get("center_x", 0.0)
        cy = p.get("center_y", 0.0)
        size = p.get("size", 0.0)

        # Occlusion check: pause timers if camera lens is covered
        gaze = GazeUtility.evaluate_gaze(cx, cy, size)
        if gaze["is_occluded"]:
            self.is_occluded = True
            # Advance start times so occlusion window is excluded from timers
            self.stillness_start_time = now
            self.continuous_focus_start = now
            return

        self.is_occluded = False

        # Track initial face size for forward-head creep detection
        if self.initial_face_size is None and size > 0:
            self.initial_face_size = size

        # Check for static posture (head stillness)
        if self.last_face_pos:
            dx = abs(cx - self.last_face_pos["center_x"])
            dy = abs(cy - self.last_face_pos["center_y"])
            if dx > 0.05 or dy > 0.05:
                # Head moved — reset stillness timer
                self.stillness_start_time = now

        self.last_face_pos = {"center_x": cx, "center_y": cy, "size": size}

        # Check forward-head creep (face size grown by > 35% compared to start)
        if self.initial_face_size and size > (self.initial_face_size * 1.35):
            self.bus.publish(Event(
                event_type="ForwardHeadCreepDetected",
                payload={"ratio": round(size / self.initial_face_size, 2)},
                source="behavior.coder_guardian"
            ))

        # Check static posture duration (still for > 45 minutes)
        still_duration = (now - self.stillness_start_time) / 60.0
        if still_duration >= 45.0:
            self.bus.publish(Event(
                event_type="PostureStagnant",
                payload={"duration_minutes": round(still_duration, 1)},
                source="behavior.coder_guardian"
            ))

    def evaluate_protect_body_goal(self, now: float) -> float:
        """
        Calculate PROTECT_BODY goal score (0-100) based on posture stillness & focus duration.
        """
        if self.is_occluded:
            return 0.0

        still_min = (now - self.stillness_start_time) / 60.0
        focus_min = (now - self.continuous_focus_start) / 60.0

        score = (still_min * 1.2) + (focus_min * 0.8)
        if self.hydration_skips > 0:
            score += self.hydration_skips * 25.0

        # Hard ceiling force override at >= 90 min focus or 3 hydration skips
        if focus_min >= 90.0 or self.hydration_skips >= 3:
            return 100.0

        return max(0.0, min(100.0, round(score, 1)))

    def record_hydration_skip(self) -> Dict[str, Any]:
        """Record a skipped hydration reminder for escalation curve."""
        self.hydration_skips += 1
        if self.hydration_skips >= 2:
            self.bus.publish(Event(
                event_type="PixieThirstyMirrored",
                payload={"skips": self.hydration_skips},
                source="behavior.coder_guardian"
            ))
        return {"skips": self.hydration_skips}

    def get_stretch_demo(self) -> Dict[str, Any]:
        """Return an embodied 'copy me' micro-break stretch coaching exercise."""
        demos = [
            {
                "title": "Wrist Flexor Stretch",
                "instruction": "...Copy me! Extend your arm and gently pull your fingers back for 15 seconds.",
                "animation": "wrist_stretch",
            },
            {
                "title": "Finger Tendon Glides",
                "instruction": "...Follow my lead! Make a fist, then open wide and spread your fingers.",
                "animation": "finger_spread",
            },
            {
                "title": "Shoulder Rolls",
                "instruction": "...Let's roll our shoulders back 5 times together.",
                "animation": "ear_twitch_both",
            },
        ]
        import random
        return random.choice(demos)
