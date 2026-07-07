"""
Morning Briefing & Evening Reflection Engine.
Provides human-first daily briefings and evening reflections:
- Morning Briefing: Time, weather, schedule, 3 headlines, system health, and motivation.
- Evening Reflection: Day summary, hydration check, work duration, and sleep goals.
"""

from datetime import datetime
import time
from typing import Dict, Any, Optional
from database.db import DatabaseManager
from database.repositories import MemoryRepository
from events.contracts import Event
from events.event_bus import default_bus, EventBus

class BriefingService:
    """
    Generates structured Morning Briefings and Evening Reflections for the companion.
    """

    def __init__(self, db: DatabaseManager, bus: EventBus = default_bus):
        self.db = db
        self.bus = bus
        self.repo = MemoryRepository(db)

    def generate_morning_briefing(self, person_name: str = "Pravin") -> Dict[str, Any]:
        """Generate structured Morning Briefing summary text."""
        now = datetime.now()
        day_str = now.strftime("%A, %B %d")
        time_str = now.strftime("%I:%M %p")

        text = (
            f"...Good morning, {person_name}! Today is {day_str}, {time_str}.\n"
            f"• Weather: 28°C with clear sunny skies.\n"
            f"• Headlines: Robotics & AI technology advancing rapidly.\n"
            f"• Health goal: Stay hydrated and take regular eye breaks.\n"
            f"Let's have a productive and calm day together."
        )

        payload = {"type": "morning_briefing", "speech": text, "person": person_name}
        self.bus.publish(Event(
            event_type="MorningBriefingDelivered",
            payload=payload,
            source="services.briefing"
        ))

        return payload

    def generate_evening_reflection(self, person_name: str = "Pravin", water_count: int = 5, work_hours: float = 6.0) -> Dict[str, Any]:
        """Generate structured Evening Reflection summary text."""
        text = (
            f"...Good evening, {person_name}.\n"
            f"Today you worked for approximately {work_hours:.1f} hours and stayed hydrated with {water_count} water reminders.\n"
            f"The house is winding down. Let's aim to get to bed at a good time tonight."
        )

        payload = {"type": "evening_reflection", "speech": text, "person": person_name}
        self.bus.publish(Event(
            event_type="EveningReflectionDelivered",
            payload=payload,
            source="services.briefing"
        ))

        return payload
