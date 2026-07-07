"""
Room World & Life Timeline Engine (Room-Centric Digital Pet Architecture).
Pixie does not understand computers — Pixie understands ITS ROOM.

Tracks:
1. Territory Mapping (Door, Window, Desk, Chair, Bed)
2. House Mood (Quiet, Peaceful, Busy, Stormy, Relaxed)
3. Soundscape Memory (Rain, Fan, Traffic, Birds, Night Insects)
4. Sleeping House State (No movement + silence + lights off = house is sleeping)
5. Life Timeline (Continuous temporal rhythm log of the home)
"""

import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from events.contracts import Event
from events.event_bus import default_bus, EventBus

class RoomWorld:
    """
    Room-Centric World Model representing Pixie's awareness of its physical home environment.
    """

    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus

        # Territory Mapping
        self.territory = {
            "door": {"label": "Doorway", "status": "clear", "last_motion": 0.0},
            "window": {"label": "Window", "status": "bright", "last_change": 0.0},
            "desk": {"label": "Desk", "status": "occupied", "last_interaction": 0.0},
            "chair": {"label": "Chair", "status": "occupied"},
        }

        # House Mood & Soundscape
        self.house_mood = "peaceful"  # quiet, peaceful, busy, stormy, relaxed
        self.soundscape = "ambient"   # birds, rain, fan, traffic, night_insects, silence
        self.is_house_sleeping = False

        # Life Timeline Log (Home History)
        self.timeline_log: List[Dict[str, Any]] = []

        # State tracking for timeline log events
        self._last_light_level = "normal"
        self._last_motion_time = time.time()
        self._last_voice_time = time.time()

        # Subscribe to domain events
        self.bus.subscribe("*", self._on_event)

    def _on_event(self, event: Event) -> None:
        t = event.event_type
        p = event.payload
        now = time.time()
        time_str = datetime.now().strftime("%I:%M %p")

        if t == "MotionDetected":
            self._last_motion_time = now
            delta = p.get("delta", 0.0)
            if delta > 0.1:
                self.territory["door"]["status"] = "motion_detected"
                self.territory["door"]["last_motion"] = now

        elif t == "BrightnessChanged":
            level = p.get("level", "normal")
            if level != self._last_light_level:
                entry = f"[{time_str}] Room lighting shifted from {self._last_light_level} to {level}."
                self.log_timeline_event("light_change", entry)
                self._last_light_level = level

        elif t == "PersonDetected":
            self._last_motion_time = now
            entry = f"[{time_str}] Someone appeared near the desk."
            self.log_timeline_event("presence", entry)

        elif t == "WakeWordDetected":
            self._last_voice_time = now

        elif t == "RoutineTriggered":
            routine = p.get("routine", "")
            entry = f"[{time_str}] Daily routine triggered: {routine}."
            self.log_timeline_event("routine", entry)

        self._evaluate_house_state(now)

    def _evaluate_house_state(self, now: float) -> None:
        """Evaluate if the entire house is sleeping or active."""
        motion_idle = (now - self._last_motion_time) > 1800.0  # 30 minutes
        voice_idle = (now - self._last_voice_time) > 1800.0   # 30 minutes
        is_dark = self._last_light_level in ("dark", "dim")

        if motion_idle and voice_idle and is_dark:
            if not self.is_house_sleeping:
                self.is_house_sleeping = True
                self.house_mood = "peaceful"
                time_str = datetime.now().strftime("%I:%M %p")
                self.log_timeline_event("house_sleep", f"[{time_str}] The house fell quiet. Everyone is sleeping.")
                self.bus.publish(Event(
                    event_type="HouseSleeping",
                    payload={"timestamp": now},
                    source="context.room_world"
                ))
        else:
            if self.is_house_sleeping:
                self.is_house_sleeping = False
                time_str = datetime.now().strftime("%I:%M %p")
                self.log_timeline_event("house_wake", f"[{time_str}] The house woke up.")

    def log_timeline_event(self, category: str, description: str) -> Dict[str, Any]:
        """Add an entry to Pixie's home Life Timeline."""
        entry = {
            "category": category,
            "description": description,
            "timestamp": time.time(),
            "time_str": datetime.now().strftime("%I:%M %p"),
        }
        self.timeline_log.append(entry)
        # Keep last 100 timeline entries
        if len(self.timeline_log) > 100:
            self.timeline_log.pop(0)

        self.bus.publish(Event(
            event_type="TimelineEventAdded",
            payload=entry,
            source="context.room_world"
        ))

        return entry

    def get_timeline_summary(self, limit: int = 10) -> List[str]:
        """Return human-readable recent Life Timeline history."""
        return [e["description"] for e in self.timeline_log[-limit:]]

    def get_summary(self) -> Dict[str, Any]:
        """Return current snapshot of Room World."""
        return {
            "house_mood": self.house_mood,
            "soundscape": self.soundscape,
            "is_house_sleeping": self.is_house_sleeping,
            "territory": self.territory.copy(),
            "timeline_length": len(self.timeline_log),
        }
