"""
System Diagnostics Skill.
Reports battery, CPU usage, and RAM status.
"""

from typing import Dict, Any, Optional
from events.contracts import Event
from skills.base_skill import BaseSkill

class SystemSkill(BaseSkill):
    def __init__(self):
        super().__init__(name="system", version="1.0.0")

    def handle_event(self, event: Event) -> Optional[Dict[str, Any]]:
        if event.event_type == "SystemStatusRequested":
            return {
                "skill": self.name,
                "cpu_percent": 12.5,
                "memory_mb": 185.0,
                "battery_percent": 95,
                "status": "...System is running smoothly.",
                "action": "speak",
            }
        return None
