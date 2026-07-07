"""
Autonomous Routine Scheduler.
Monitors time and triggers anticipatory companion actions throughout the day.
"""

import time
from datetime import datetime
from typing import Dict, Any, Optional, List
from events.contracts import Event
from events.event_bus import default_bus, EventBus

class RoutineScheduler:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self._triggered_today: set = set()
        self._last_check_minute: str = ""

        # Daily scheduled routines with speech and emotion
        self.routines: List[Dict[str, Any]] = [
            {"time": "07:00", "id": "morning_wake",    "emotion": "happy",    "speech": "...Good morning! Rise and shine. Let's have a great day."},
            {"time": "08:00", "id": "dad_arrival",     "emotion": "excited",  "speech": "...Dad should be arriving soon. Getting ready!"},
            {"time": "10:30", "id": "mid_morning",     "emotion": "relaxed",  "speech": "...Mid-morning check. How are you feeling?"},
            {"time": "12:00", "id": "lunch_break",     "emotion": "happy",    "speech": "...It's noon! Time for lunch. Don't skip meals."},
            {"time": "15:00", "id": "afternoon_check",  "emotion": "thinking", "speech": "...Afternoon already. You're doing great, keep going."},
            {"time": "17:00", "id": "evening_wind",    "emotion": "relaxed",  "speech": "...The day is winding down. Start wrapping things up."},
            {"time": "19:00", "id": "dinner_time",     "emotion": "happy",    "speech": "...Dinner time! Make sure you eat something."},
            {"time": "21:00", "id": "night_routine",   "emotion": "sleepy",   "speech": "...It's getting late. Maybe start your bedtime routine."},
            {"time": "23:00", "id": "sleep_warning",   "emotion": "sleepy",   "speech": "...It's 11 PM. You really should be heading to bed now."},
        ]

    def check_schedule(self, current_time_str: Optional[str] = None) -> Optional[Dict[str, Any]]:
        if not current_time_str:
            current_time_str = datetime.now().strftime("%H:%M")

        # Only check once per minute to avoid duplicate triggers
        if current_time_str == self._last_check_minute:
            return None
        self._last_check_minute = current_time_str

        # Reset triggered set at midnight
        if current_time_str == "00:00":
            self._triggered_today.clear()

        for routine in self.routines:
            if routine["time"] == current_time_str and routine["id"] not in self._triggered_today:
                self._triggered_today.add(routine["id"])

                payload = {
                    "routine": routine["id"],
                    "time": current_time_str,
                    "emotion": routine["emotion"],
                    "speech": routine["speech"],
                }
                self.bus.publish(Event(
                    event_type="RoutineTriggered",
                    payload=payload,
                    source="scheduler.routine"
                ))
                return payload

        return None

    def start(self) -> None:
        """Start the routine scheduler."""
        pass
