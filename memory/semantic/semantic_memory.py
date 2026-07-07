"""
Semantic Memory Engine.
Subject-fact knowledge store ("Dad likes green tea", "Pravin works in morning").
"""

import time
from typing import Any, Dict, List, Optional
from database.db import DatabaseManager
from database.repositories import MemoryRepository

class SemanticMemory:
    def __init__(self, db: DatabaseManager):
        self.db = db
        self.repo = MemoryRepository(db)

    def store_fact(self, subject: str, fact: str, importance: float = 0.7) -> int:
        return self.repo.store_memory(
            category="semantic",
            subject=subject,
            content=fact,
            importance=importance
        )

    def get_facts_for_subject(self, subject: str) -> List[Dict[str, Any]]:
        all_semantic = self.repo.list_memories(category="semantic", limit=100)
        return [m for m in all_semantic if m.get("subject", "").lower() == subject.lower()]
