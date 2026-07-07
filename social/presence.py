"""
Social Presence Meter.
Tracks user presence state: nobody_nearby, user_active, eye_contact, engaged, focused_work.
"""

import time
from typing import Any, Dict
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus

class PresenceMeter:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.current_presence = "user_active"
        self.last_activity_time = time.time()

    def update(self, is_typing: bool, is_system_idle: bool, mouse_active: bool) -> str:
        previous = self.current_presence
        now = time.time()

        if is_typing:
            self.current_presence = "focused_work"
            self.last_activity_time = now
        elif mouse_active:
            self.current_presence = "user_active"
            self.last_activity_time = now
        elif is_system_idle or (now - self.last_activity_time > 120):
            self.current_presence = "nobody_nearby"
        else:
            self.current_presence = "user_active"

        if self.current_presence != previous:
            self.bus.publish(Event(
                event_type="PresenceChanged",
                payload={"presence": self.current_presence},
                source="social.presence"
            ))

        return self.current_presence
