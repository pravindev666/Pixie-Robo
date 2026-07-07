"""
Desktop Context Manager.
Fuses desktop perception signals into unified context and manages event updates.
"""

from typing import Any, Dict
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus
from perception.desktop import DesktopPerception

class DesktopContext:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.perception = DesktopPerception()
        self.current_state: Dict[str, Any] = {}

    def update(self) -> Dict[str, Any]:
        state = self.perception.poll()
        changed = False

        if state.get("is_typing") != self.current_state.get("is_typing") or \
           state.get("is_system_idle") != self.current_state.get("is_system_idle"):
            changed = True

        self.current_state = state

        if changed:
            self.bus.publish(Event(
                event_type="DesktopContextUpdated",
                payload=state,
                source="context.desktop"
            ))

        return self.current_state
