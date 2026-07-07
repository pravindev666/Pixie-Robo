"""
Behavior State Machine.
Coordinates high-level behavioral states: Waking, Idle, Observing, Sleepy, Sleeping.
"""

from typing import Any, Dict
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus

class BehaviorStateMachine:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.current_behavior = "Waking"
        self._booted = False

    def update(self, qualitative_state: str, time_of_day: str, presence: str = "user_active", attention: str = "ambient") -> str:
        previous = self.current_behavior

        if not self._booted:
            self.current_behavior = "Waking"
            self._booted = True
        elif time_of_day == "night" or qualitative_state == "sleepy":
            self.current_behavior = "Sleeping"
        elif presence == "focused_work":
            self.current_behavior = "FocusedWork"
        elif attention == "cursor" or qualitative_state == "curious":
            self.current_behavior = "Observing"
        else:
            self.current_behavior = "Idle"

        if self.current_behavior != previous:
            self.bus.publish(Event(
                event_type=EventTypes.STATE_CHANGED,
                payload={
                    "behavior": self.current_behavior,
                    "qualitative_state": qualitative_state,
                    "time_of_day": time_of_day,
                },
                source="behavior.state_machine"
            ))

        return self.current_behavior

    def get_state(self) -> str:
        return self.current_behavior
