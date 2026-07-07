"""
Environment Context Manager.
Tracks time of day, quiet hours, and environmental state.
"""

from datetime import datetime
import time
from typing import Any, Dict
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus

class EnvironmentContext:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self._current_time_of_day = self._calculate_time_of_day()
        self._is_quiet_hours = self._calculate_quiet_hours()

    def _calculate_time_of_day(self) -> str:
        hour = datetime.now().hour
        if 6 <= hour < 12:
            return "morning"
        elif 12 <= hour < 18:
            return "day"
        elif 18 <= hour < 22:
            return "evening"
        else:
            return "night"

    def _calculate_quiet_hours(self) -> bool:
        hour = datetime.now().hour
        return hour >= 22 or hour < 7

    def update(self) -> Dict[str, Any]:
        new_tod = self._calculate_time_of_day()
        new_qh = self._calculate_quiet_hours()

        changed = False
        if new_tod != self._current_time_of_day or new_qh != self._is_quiet_hours:
            self._current_time_of_day = new_tod
            self._is_quiet_hours = new_qh
            changed = True

        state = {
            "time_of_day": self._current_time_of_day,
            "is_quiet_hours": self._is_quiet_hours,
            "timestamp": time.time(),
        }

        if changed:
            self.bus.publish(Event(
                event_type="EnvironmentUpdated",
                payload=state,
                source="context.environment"
            ))

        return state

    @property
    def time_of_day(self) -> str:
        return self._current_time_of_day

    @property
    def is_quiet_hours(self) -> bool:
        return self._is_quiet_hours
