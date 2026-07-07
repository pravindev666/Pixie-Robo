"""
Timer & Countdown Skill.
Manages user countdown timers and alerts.
"""

from typing import Dict, Any, Optional
from events.contracts import Event
from skills.base_skill import BaseSkill

class TimerSkill(BaseSkill):
    def __init__(self):
        super().__init__(name="timer", version="1.0.0")
        self.active_timers: Dict[str, float] = {}

    def set_timer(self, label: str, duration_sec: float) -> str:
        self.active_timers[label] = duration_sec
        return f"...Timer set for {int(duration_sec)} seconds."

    def handle_event(self, event: Event) -> Optional[Dict[str, Any]]:
        if event.event_type == "TimerRequested":
            duration = event.payload.get("duration", 60.0)
            label = event.payload.get("label", "timer")
            msg = self.set_timer(label, duration)
            return {
                "skill": self.name,
                "message": msg,
                "action": "speak",
            }
        return None
