"""
Habit Memory Engine.
Pattern detection engine for recurring events and routine predictions.
"""

import time
from typing import Any, Dict, List, Optional
from database.db import DatabaseManager
from database.repositories import MemoryRepository

class HabitMemory:
    def __init__(self, db: DatabaseManager):
        self.db = db
        self.repo = MemoryRepository(db)

    def record_habit(self, habit_type: str, typical_time: str, confidence: float = 0.5) -> int:
        content = f"Habit: {habit_type} at {typical_time}"
        return self.repo.store_memory(
            category="habit",
            subject=habit_type,
            content=content,
            importance=confidence
        )

    def list_habits(self) -> List[Dict[str, Any]]:
        return self.repo.list_memories(category="habit", limit=50)
