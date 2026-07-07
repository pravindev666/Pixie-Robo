"""
Personality Engine.
Manages numeric drives (energy, sleepiness, mood, curiosity) and maps them to qualitative states.
Emits StateChanged events ONLY when qualitative state transitions occur.
"""

import time
from typing import Any, Dict
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus

class PersonalityEngine:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.energy: float = 80.0
        self.sleepiness: float = 15.0
        self.mood: float = 75.0
        self.curiosity: float = 60.0
        
        self._current_qualitative_state = self._resolve_qualitative_state()

    def _resolve_qualitative_state(self) -> str:
        if self.sleepiness >= 80.0 or self.energy <= 20.0:
            return "sleepy"
        elif self.curiosity >= 75.0:
            return "curious"
        elif self.energy >= 85.0:
            return "excited"
        elif self.mood >= 60.0:
            return "relaxed"
        else:
            return "focused"

    def tick(self, time_of_day: str = "day") -> Dict[str, Any]:
        # Decay rates per tick
        if time_of_day == "night":
            self.sleepiness = min(100.0, self.sleepiness + 0.5)
            self.energy = max(0.0, self.energy - 0.3)
        else:
            self.sleepiness = max(0.0, self.sleepiness - 0.2)
            self.energy = min(100.0, self.energy + 0.1)

        new_state = self._resolve_qualitative_state()
        state_changed = (new_state != self._current_qualitative_state)

        if state_changed:
            self._current_qualitative_state = new_state
            payload = {
                "state": self._current_qualitative_state,
                "energy": round(self.energy, 1),
                "sleepiness": round(self.sleepiness, 1),
                "time_of_day": time_of_day,
            }
            self.bus.publish(Event(
                event_type=EventTypes.STATE_CHANGED,
                payload=payload,
                source="personality.engine"
            ))

        return {
            "state": self._current_qualitative_state,
            "energy": self.energy,
            "sleepiness": self.sleepiness,
            "mood": self.mood,
            "curiosity": self.curiosity,
        }

    @property
    def qualitative_state(self) -> str:
        return self._current_qualitative_state
