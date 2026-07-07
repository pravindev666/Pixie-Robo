"""
Biological Time & Nightly Reflection Journal Engine.
Features:
1. Biological Human Time Tagging: Tags events naturally ("before lunch", "after sunset", "during rain", "while coding", "late night").
2. Nightly Reflection Journal: Writes a daily reflection journal entry ("Today I learned...", "I was uncertain about...", "Tomorrow I'll watch for...").
"""

import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from events.contracts import Event
from events.event_bus import default_bus, EventBus

class BiologicalTimeEngine:
    """
    Tags time biologically like humans and generates a nightly reflection journal.
    """

    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus

    def get_biological_time_tag(self, is_raining: bool = False, user_coding: bool = True) -> str:
        """Return human-like biological time tag."""
        hour = datetime.now().hour

        tags = []
        if 6 <= hour < 12:
            tags.append("morning")
        elif 12 <= hour < 14:
            tags.append("lunchtime")
        elif 14 <= hour < 18:
            tags.append("afternoon")
        elif 18 <= hour < 22:
            tags.append("after sunset")
        else:
            tags.append("late night")

        if is_raining:
            tags.append("during rain")
        if user_coding:
            tags.append("while coding")

        return " & ".join(tags)

    def write_nightly_journal(self, memories_count: int, self_doubt_count: int) -> Dict[str, Any]:
        """Generate structured nightly reflection journal."""
        date_str = datetime.now().strftime("%B %d, %Y")
        journal_entry = {
            "date": date_str,
            "today_i_learned": f"Recorded {memories_count} room interactions and habit events.",
            "uncertain_about": f"Encountered {self_doubt_count} low-confidence events today.",
            "tomorrow_watch_for": "Watch for morning posture creep and afternoon glare spikes.",
            "created_at": time.time(),
        }

        self.bus.publish(Event(
            event_type="NightlyJournalCreated",
            payload=journal_entry,
            source="memory.biological_time"
        ))

        return journal_entry
