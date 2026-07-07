"""
Clock & Time Skill.
Provides current time reports and hourly chimes.
"""

import time
from typing import Dict, Any, Optional
from events.contracts import Event
from skills.base_skill import BaseSkill

class ClockSkill(BaseSkill):
    def __init__(self):
        super().__init__(name="clock", version="1.0.0")

    def get_time_string(self) -> str:
        t = time.strftime("%I:%M %p")
        return f"...The time is {t}."

    def handle_event(self, event: Event) -> Optional[Dict[str, Any]]:
        if event.event_type == "TimeRequested":
            return {
                "skill": self.name,
                "time_str": self.get_time_string(),
                "action": "speak",
            }
        return None
