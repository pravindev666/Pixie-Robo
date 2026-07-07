"""
Unified Room World Model (Digital Pet Home Architecture).
Fuses camera vision, microphone audio, room territory (doorway, window, desk), time of day,
personality drives, room soundscape, and house mood into a single coherent state.

Pixie does not understand computers — Pixie understands ITS ROOM.
All subsystems (Behavior, Expression, Scheduler, Skills) read from this World Model.
"""

import time
from typing import Dict, Any, Optional
from events.contracts import Event
from events.event_bus import default_bus, EventBus
from context.room_world import RoomWorld

class WorldModel:
    """
    Centralized World Model representing Pixie's perception of its room and home environment.
    """

    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.room_world = RoomWorld(bus)

        # Fused World State
        self.state: Dict[str, Any] = {
            # User & Social Context
            "user_present": False,
            "current_person": "Unknown",
            "person_relationship": "none",
            "relationship_confidence": 0.0,
            "last_seen_timestamp": 0.0,

            # Room & Environment Context
            "home_identity": "My Room",
            "room_brightness": "normal",       # dark, dim, normal, bright
            "ambient_noise_level": "quiet",    # quiet, talking, noisy
            "soundscape": "ambient",           # birds, rain, fan, traffic, night_insects, silence
            "house_mood": "peaceful",          # quiet, peaceful, busy, stormy, relaxed
            "is_house_sleeping": False,
            "time_of_day": "morning",
            "is_quiet_hours": False,

            # Territory State
            "doorway_status": "clear",
            "window_status": "bright",
            "desk_status": "occupied",

            # Health & Companion Care State
            "hydration_level": 100.0,
            "eye_fatigue": 0.0,
            "wellness_score": 100.0,

            # System & Hardware State
            "system_online": True,
            "last_updated": time.time(),
        }

        # Subscribe to domain events to keep World Model updated
        self.bus.subscribe("*", self._on_event)

    def _on_event(self, event: Event) -> None:
        """Update fused World Model state based on published domain events."""
        t = event.event_type
        p = event.payload

        if t == "PersonDetected":
            self.state["user_present"] = True
            self.state["last_seen_timestamp"] = event.timestamp

        elif t == "PersonLeft":
            self.state["user_present"] = False

        elif t == "RelationshipUpdated":
            self.state["current_person"] = p.get("name", "Unknown")
            self.state["person_relationship"] = p.get("relationship", "guest")
            self.state["relationship_confidence"] = p.get("confidence", 0.0)

        elif t == "BrightnessChanged":
            self.state["room_brightness"] = p.get("level", "normal")

        elif t == "EnvironmentUpdated":
            self.state["time_of_day"] = p.get("time_of_day", "morning")
            self.state["is_quiet_hours"] = p.get("is_quiet_hours", False)

        elif t == "HouseSleeping":
            self.state["is_house_sleeping"] = True
            self.state["house_mood"] = "peaceful"

        self.state["last_updated"] = time.time()
        # Merge RoomWorld summary
        room_summary = self.room_world.get_summary()
        self.state["house_mood"] = room_summary["house_mood"]
        self.state["soundscape"] = room_summary["soundscape"]
        self.state["is_house_sleeping"] = room_summary["is_house_sleeping"]

        self._recalculate_wellness_score()

    def _recalculate_wellness_score(self) -> float:
        """Calculate aggregate user wellness score (0-100%)."""
        hydration = self.state["hydration_level"]
        fatigue_penalty = self.state["eye_fatigue"] * 0.3
        score = max(0.0, min(100.0, hydration - fatigue_penalty))
        self.state["wellness_score"] = round(score, 1)
        return self.state["wellness_score"]

    def get_summary(self) -> Dict[str, Any]:
        """Return a clean snapshot of current world state including Life Timeline."""
        summary = self.state.copy()
        summary["recent_timeline"] = self.room_world.get_timeline_summary(limit=5)
        return summary
