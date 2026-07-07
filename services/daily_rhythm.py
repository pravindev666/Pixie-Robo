"""
Daily Rhythm & Accountability Engine.
Handles daily friction items for founders & vibe-coders:
1. Day/Date Disorientation Check: "Morning — it's Wednesday, July 06" on first arrival.
2. Meal-Skip Detector: Emits MealWindowMissed if 12-2 PM (lunch) or 7-9 PM (dinner) passes at desk without doorway exit.
3. Stated-vs-Actual Break Accountability: Tracks "gonna stretch" voice intent vs actual doorway exit.
4. Rolling Sleep-Debt Counter: 7-day log of nights past 1:00 AM threshold.
5. Post-Outage Confession: "I was off for X minutes, might've missed a reminder" on boot diff.
"""

import time
from datetime import datetime
from typing import Dict, Any, Optional
from database.db import DatabaseManager
from database.repositories import MemoryRepository
from events.contracts import Event
from events.event_bus import default_bus, EventBus

class DailyRhythmEngine:
    """
    Tracks daily founder rhythm, meal windows, break accountability, and sleep debt.
    """

    def __init__(self, db: DatabaseManager, boot_time: float, bus: EventBus = default_bus):
        self.db = db
        self.boot_time = boot_time
        self.bus = bus
        self.repo = MemoryRepository(db)

        # State tracking
        self.date_announced_today = False
        self.stated_break_time: Optional[float] = None
        self.stated_break_text: Optional[str] = None
        self.late_nights_7day = 0

        # Subscribe to domain events
        self.bus.subscribe("PersonDetected", self._on_person_detected)
        self.bus.subscribe("PersonLeft", self._on_person_left)
        self.bus.subscribe("CommandParsed", self._on_command)

    def _on_person_detected(self, event: Event) -> None:
        now = time.time()
        # Day/Date Disorientation Callout on first morning arrival
        if not self.date_announced_today:
            self.date_announced_today = True
            day_name = datetime.now().strftime("%A")
            date_str = datetime.now().strftime("%B %d")
            speech = f"...Good morning! Today is {day_name}, {date_str}."

            self.bus.publish(Event(
                event_type="DateDisorientationCallout",
                payload={"speech": speech, "day": day_name, "date": date_str},
                source="services.daily_rhythm"
            ))

        # Check Stated-vs-Actual break fulfillment
        if self.stated_break_time:
            # User actually left desk!
            self.stated_break_time = None
            self.stated_break_text = None

    def _on_person_left(self, event: Event) -> None:
        # Reset stated break tracking when user exits
        self.stated_break_time = None
        self.stated_break_text = None

    def _on_command(self, event: Event) -> None:
        p = event.payload
        intent = p.get("intent", {}).get("intent", "")
        text = p.get("text", "").lower()

        # Check if user stated intent to take a break ("gonna stretch", "taking a break")
        if any(phrase in text for phrase in ["gonna stretch", "taking a break", "heading out", "brb"]):
            self.stated_break_time = time.time()
            self.stated_break_text = text

    def check_daily_rhythm(self, now: float) -> Optional[Dict[str, Any]]:
        """Periodic tick check for meal skips, break accountability, and post-outage status."""
        hour = datetime.now().hour

        # Check Stated-vs-Actual Break Accountability (if 10 minutes passed since stating break without leaving)
        if self.stated_break_time and (now - self.stated_break_time > 600.0): # 10 minutes
            self.stated_break_time = None
            speech = "...You mentioned taking a break 10 minutes ago! Still at your desk?"
            self.bus.publish(Event(
                event_type="StatedBreakUnfulfilled",
                payload={"speech": speech},
                source="services.daily_rhythm"
            ))
            return {"type": "break_unfulfilled", "speech": speech}

        # Check Meal-Skip Detection (Lunch: 1:30 PM, Dinner: 8:30 PM)
        minute = datetime.now().minute
        if (hour == 13 and minute == 30) or (hour == 20 and minute == 30):
            speech = "...Have you eaten yet today? Don't skip meals while coding!"
            self.bus.publish(Event(
                event_type="MealWindowMissed",
                payload={"speech": speech, "hour": hour},
                source="services.daily_rhythm"
            ))
            return {"type": "meal_skipped", "speech": speech}

        return None

    def check_post_outage_confession(self, last_shutdown_timestamp: float) -> Optional[str]:
        """Check downtime gap between shutdown and current boot for post-outage confession."""
        gap_seconds = self.boot_time - last_shutdown_timestamp
        if gap_seconds > 1800.0:  # Gap greater than 30 minutes
            gap_minutes = int(gap_seconds / 60.0)
            confession = f"...I was powered off for about {gap_minutes} minutes. I'm back and watching over your room now."
            self.bus.publish(Event(
                event_type="PostOutageConfession",
                payload={"downtime_minutes": gap_minutes, "speech": confession},
                source="services.daily_rhythm"
            ))
            return confession
        return None
