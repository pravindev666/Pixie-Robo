"""
Repository abstraction classes for clean database access across Pixie-Robo subsystems.
"""

import json
import time
from typing import Any, Dict, List, Optional
from database.db import DatabaseManager

class PeopleRepository:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def add_person(self, name: str, relationship: str = "guest", preferred_greeting: Optional[str] = None) -> int:
        now = time.time()
        conn = self.db.get_connection()
        with conn:
            cursor = conn.execute(
                "INSERT INTO people (name, relationship, preferred_greeting, created_at, last_seen_at) VALUES (?, ?, ?, ?, ?)",
                (name, relationship, preferred_greeting, now, now)
            )
            person_id = cursor.lastrowid
            conn.execute(
                "INSERT INTO relationships (person_id, trust_score, familiarity, updated_at) VALUES (?, ?, ?, ?)",
                (person_id, 50.0, 0.1, now)
            )
            return person_id

    def get_person(self, person_id: int) -> Optional[Dict[str, Any]]:
        conn = self.db.get_connection()
        cursor = conn.execute("SELECT * FROM people WHERE id = ?", (person_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_person_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        conn = self.db.get_connection()
        cursor = conn.execute("SELECT * FROM people WHERE LOWER(name) = LOWER(?)", (name,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def delete_person_by_name(self, name: str) -> bool:
        person = self.get_person_by_name(name)
        if not person:
            return False
        conn = self.db.get_connection()
        with conn:
            conn.execute("DELETE FROM people WHERE id = ?", (person["id"],))
            conn.execute("DELETE FROM relationships WHERE person_id = ?", (person["id"],))
        return True

    def list_people(self) -> List[Dict[str, Any]]:
        conn = self.db.get_connection()
        cursor = conn.execute("SELECT * FROM people ORDER BY id ASC")
        return [dict(r) for r in cursor.fetchall()]

    def record_visit(self, person_id: int) -> None:
        now = time.time()
        conn = self.db.get_connection()
        with conn:
            conn.execute(
                "UPDATE people SET visit_count = visit_count + 1, last_seen_at = ? WHERE id = ?",
                (now, person_id)
            )

class MemoryRepository:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def store_memory(self, category: str, subject: str, content: str, importance: float = 0.5) -> int:
        now = time.time()
        conn = self.db.get_connection()
        with conn:
            cursor = conn.execute(
                "INSERT INTO memories (category, subject, content, importance, created_at) VALUES (?, ?, ?, ?, ?)",
                (category, subject, content, importance, now)
            )
            return cursor.lastrowid

    def list_memories(self, category: Optional[str] = None, limit: int = 20) -> List[Dict[str, Any]]:
        conn = self.db.get_connection()
        if category:
            cursor = conn.execute(
                "SELECT * FROM memories WHERE category = ? ORDER BY id DESC LIMIT ?",
                (category, limit)
            )
        else:
            cursor = conn.execute("SELECT * FROM memories ORDER BY id DESC LIMIT ?", (limit,))
        return [dict(r) for r in cursor.fetchall()]

class SettingsRepository:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def get(self, key: str, default: Optional[str] = None) -> Optional[str]:
        conn = self.db.get_connection()
        cursor = conn.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row["value"] if row else default

    def set(self, key: str, value: str) -> None:
        now = time.time()
        conn = self.db.get_connection()
        with conn:
            conn.execute(
                "INSERT INTO settings (key, value, updated_at) VALUES (?, ?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at",
                (key, value, now)
            )

class PluginsRepository:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def set_status(self, name: str, enabled: bool, version: str = "1.0.0") -> None:
        now = time.time()
        conn = self.db.get_connection()
        with conn:
            conn.execute(
                "INSERT INTO plugins (name, enabled, version, updated_at) VALUES (?, ?, ?, ?) "
                "ON CONFLICT(name) DO UPDATE SET enabled = excluded.enabled, version = excluded.version, updated_at = excluded.updated_at",
                (name, 1 if enabled else 0, version, now)
            )

    def is_enabled(self, name: str) -> bool:
        conn = self.db.get_connection()
        cursor = conn.execute("SELECT enabled FROM plugins WHERE name = ?", (name,))
        row = cursor.fetchone()
        return bool(row["enabled"]) if row else False
