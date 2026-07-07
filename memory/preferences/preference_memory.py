"""
Preference Memory Engine.
User settings & interaction preference store.
"""

import time
from typing import Any, Dict, List, Optional
from database.db import DatabaseManager
from database.repositories import MemoryRepository

class PreferenceMemory:
    def __init__(self, db: DatabaseManager):
        self.db = db
        self.repo = MemoryRepository(db)

    def set_preference(self, preference_name: str, value: str) -> int:
        content = f"Preference {preference_name}={value}"
        return self.repo.store_memory(
            category="preference",
            subject=preference_name,
            content=content,
            importance=0.8
        )

    def get_preferences(self) -> List[Dict[str, Any]]:
        return self.repo.list_memories(category="preference", limit=50)
