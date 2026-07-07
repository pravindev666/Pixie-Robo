"""
Memory Consolidation & Episodic Dream Replay Engine.
1. MemoryConsolidator: Condenses raw daily events into a single daily summary digest (biological memory consolidation).
2. DreamEngine: Replays compressed fragments of real Episodic Memory during sleep state ("...remember when Pravin worked...", "...Dad visited at 6 PM...").
"""

import random
import time
from typing import Dict, Any, List, Optional
from database.db import DatabaseManager
from database.repositories import MemoryRepository
from events.contracts import Event
from events.event_bus import default_bus, EventBus

class MemoryConsolidator:
    """
    Nightly memory consolidation — summarizes raw daily episodes into persistent semantic memories.
    """

    def __init__(self, db: DatabaseManager, bus: EventBus = default_bus):
        self.db = db
        self.bus = bus
        self.repo = MemoryRepository(db)

    def consolidate_day(self, date_str: Optional[str] = None) -> Dict[str, Any]:
        """Summarize daily memories into a high-level daily digest."""
        memories = self.repo.list_memories(category="episode", limit=100)

        # Count event subjects and themes
        subjects = [m.get("subject", "") for m in memories]
        water_count = sum(1 for m in memories if "water" in m.get("content", "").lower())

        summary_content = (
            f"Daily Digest: Recorded {len(memories)} events. "
            f"Hydration reminders: {water_count}. Key interactions: {set(subjects)}."
        )

        # Store consolidated daily digest memory
        digest_id = self.repo.store_memory(
            category="daily_digest",
            subject="daily_summary",
            content=summary_content,
            importance=0.9
        )

        self.bus.publish(Event(
            event_type="MemoryConsolidated",
            payload={"digest_id": digest_id, "summary": summary_content},
            source="memory.consolidation"
        ))

        return {"digest_id": digest_id, "summary": summary_content}


class DreamEngine:
    """
    Dream Mode Engine — active when Pixie is in 'Sleeping' state.
    Replays real episodic memory fragments from SQLite database.
    """

    DEFAULT_DREAM_PHRASES: List[str] = [
        "...stars in the sky...",
        "...running in green grass...",
        "...sunny day in the room...",
        "...flying high...",
        "...warm evening light...",
        "...soft quiet rain...",
    ]

    def __init__(self, db: Optional[DatabaseManager] = None, bus: EventBus = default_bus):
        self.db = db
        self.bus = bus
        self.repo = MemoryRepository(db) if db else None
        self._last_dream_time = 0.0

    def tick_dream(self, current_state: str) -> Optional[Dict[str, Any]]:
        """If Pixie is sleeping, randomly trigger an episodic memory dream bubble or twitch every 45-90s."""
        if current_state.lower() not in ("sleeping", "sleepy"):
            return None

        now = time.time()
        if now - self._last_dream_time < 45.0:
            return None

        if random.random() < 0.35:
            self._last_dream_time = now

            # Fetch real episodic memory fragment from database
            phrase = None
            if self.repo:
                memories = self.repo.list_memories(category="episode", limit=10)
                if memories:
                    mem = random.choice(memories)
                    content = mem.get("content", "")
                    if content:
                        phrase = f"...{content.lower()}..."

            if not phrase:
                phrase = random.choice(self.DEFAULT_DREAM_PHRASES)

            payload = {
                "dream_phrase": phrase,
                "animation": random.choice(["twitch_left", "twitch_right", "blink"]),
            }

            self.bus.publish(Event(
                event_type="DreamOccurred",
                payload=payload,
                source="memory.dream"
            ))

            return payload

        return None
