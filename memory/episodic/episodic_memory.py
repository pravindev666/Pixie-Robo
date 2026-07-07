"""
Episodic Memory Engine.
SQLite repository persisting notable event timeline summaries ("Dad visited at 09:21, stayed 18 minutes").
"""

import time
from typing import Any, Dict, List, Optional
from database.db import DatabaseManager
from database.repositories import MemoryRepository

class EpisodicMemory:
    def __init__(self, db: DatabaseManager):
        self.db = db
        self.repo = MemoryRepository(db)

    def log_episode(self, subject: str, summary: str, importance: float = 0.5) -> int:
        return self.repo.store_memory(
            category="episodic",
            subject=subject,
            content=summary,
            importance=importance
        )

    def list_episodes(self, limit: int = 20) -> List[Dict[str, Any]]:
        return self.repo.list_memories(category="episodic", limit=limit)
