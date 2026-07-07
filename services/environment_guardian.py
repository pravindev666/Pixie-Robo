"""
Environment Guardian & TV/Movie Audio Overlap Protection.
Features:
1. Household DND Focus Mode (FOCUS_MODE_ON / OFF): Swaps Expression Engine to an occupied/DND visual pose for family/flatmates.
2. Auto-Expiry on Sleep: Automatically clears Focus DND mode when HouseSleeping event fires.
3. TV & Movie Audio Suppression: Silences all responses if no direct eye contact or face is detected.
4. Gaze-Gated Rubber-Duck Listener: Non-verbal ear perking is gated behind direct eye contact (0 reaction to background TV dialogue).
5. Glare / Luminance Correlation Nudge: Detects afternoon glare spikes and suggests closing blinds.
"""

import time
from datetime import datetime
from typing import Dict, Any, Optional
from events.contracts import Event
from events.event_bus import default_bus, EventBus
from perception.gaze_utility import GazeUtility

class EnvironmentGuardian:
    """
    Manages focus mode DND signals, glare correlation, and TV/movie audio overlap protection.
    """

    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus

        # Focus Mode & TV Protection State
        self.is_focus_mode = False
        self.face_eye_contact = False
        self.is_camera_occluded = False
        self.last_glare_nudge_time = 0.0

        # Subscribe to domain events
        self.bus.subscribe("BrightnessChanged", self._on_brightness)
        self.bus.subscribe("FacePosition", self._on_face_position)
        self.bus.subscribe("CommandParsed", self._on_command)
        self.bus.subscribe("HouseSleeping", self._on_house_sleeping)

    def _on_house_sleeping(self, event: Event) -> None:
        """Auto-clear Focus DND mode when the house falls asleep."""
        if self.is_focus_mode:
            self.is_focus_mode = False
            self.bus.publish(Event(
                event_type="FocusModeChanged",
                payload={"active": False, "speech": "...Focus mode auto-cleared for night rest."},
                source="services.environment_guardian"
            ))

    def _on_face_position(self, event: Event) -> None:
        p = event.payload
        cx = p.get("center_x", 1.0)
        cy = p.get("center_y", 1.0)
        size = p.get("size", 0.0)

        gaze = GazeUtility.evaluate_gaze(cx, cy, size)
        self.face_eye_contact = gaze["has_eye_contact"]
        self.is_camera_occluded = gaze["is_occluded"]

    def _on_command(self, event: Event) -> None:
        p = event.payload
        intent = p.get("intent", {}).get("intent", "")

        if intent == "FOCUS_MODE_ON":
            self.is_focus_mode = True
            self.bus.publish(Event(
                event_type="FocusModeChanged",
                payload={"active": True, "speech": "...Focus mode enabled. Household DND signal active."},
                source="services.environment_guardian"
            ))

        elif intent == "FOCUS_MODE_OFF":
            self.is_focus_mode = False
            self.bus.publish(Event(
                event_type="FocusModeChanged",
                payload={"active": False, "speech": "...Focus mode disabled. Available now."},
                source="services.environment_guardian"
            ))

    def _on_brightness(self, event: Event) -> None:
        p = event.payload
        brightness = p.get("brightness", 0.5)
        now = time.time()
        hour = datetime.now().hour

        # Afternoon glare correlation nudge (2 PM - 5 PM, bright glare > 0.85)
        if 14 <= hour <= 17 and brightness > 0.85:
            if now - self.last_glare_nudge_time > 14400:  # 4 hours cooldown
                self.last_glare_nudge_time = now
                self.bus.publish(Event(
                    event_type="GlareNudgeTriggered",
                    payload={"speech": "...Sun's coming in strong from the window. Would you like to adjust the blinds?"},
                    source="services.environment_guardian"
                ))

    def is_speech_allowed_without_tv_overlap(self, has_wake_word: bool) -> bool:
        """
        TV & Movie Overlap Protection:
        Speech is ONLY allowed if:
        1. Wake word ('Hey Pixie') was explicitly spoken, OR
        2. Direct eye contact is verified.
        Otherwise, it is classified as background TV/movie audio and silenced!
        """
        if has_wake_word:
            return True
        if self.face_eye_contact:
            return True
        return False
