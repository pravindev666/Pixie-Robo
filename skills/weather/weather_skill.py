"""
Weather Skill.
Provides local weather reports and temperature summaries without LLM overhead.
"""

from typing import Dict, Any, Optional
from events.contracts import Event
from skills.base_skill import BaseSkill

class WeatherSkill(BaseSkill):
    def __init__(self, location: str = "Local Workspace"):
        super().__init__(name="weather", version="1.0.0")
        self.location = location

    def get_weather_summary(self, temp_c: int = 28, condition: str = "sunny") -> str:
        return f"...It's {temp_c}°C today with {condition} skies in {self.location}."

    def handle_event(self, event: Event) -> Optional[Dict[str, Any]]:
        if event.event_type == "WeatherRequested":
            summary = self.get_weather_summary()
            return {
                "skill": self.name,
                "summary": summary,
                "action": "speak",
            }
        return None
