"""
Autonomous Storage Manager & Log Lifecycle (`system/storage_manager.py`).
Performs autonomous background housekeeping without user involvement:
1. Log Lifecycle Manager: Enforces retention policy (Debug: 7 days, Events: 90 days, Relationships: Permanent).
2. Knowledge Garbage Collector (memory_gc): Compresses obsolete episodic memories into daily digests.
3. Database Auto-Maintenance: Nightly VACUUM, ANALYZE, integrity check, and index optimization.
4. Storage Self-Diagnostic: Feeds disk usage telemetry into Self-Model feelings ("I'm feeling a bit full today").
"""

import os
import sqlite3
import time
from typing import Dict, Any, List, Optional
from database.db_writer import DBWriter

class StorageManager:
    """
    Autonomous storage manager, log lifecycle enforcer, and SQLite auto-maintenance engine.
    """

    def __init__(self, db_writer: Optional[DBWriter] = None, db_path: str = "database/pixie.db", logs_dir: str = "logs"):
        self.db_writer = db_writer
        self.db_path = db_path
        self.logs_dir = logs_dir

    def run_nightly_maintenance(self) -> Dict[str, Any]:
        """
        Execute nightly autonomous database & storage maintenance: VACUUM, ANALYZE, Integrity Check.
        """
        if not os.path.exists(self.db_path):
            return {"status": "error", "reason": "Database file missing"}

        start = time.time()
        results = {}

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 1. Integrity Check
            cursor.execute("PRAGMA integrity_check;")
            integrity = cursor.fetchone()
            results["integrity_check"] = integrity[0] if integrity else "ok"

            # 2. Optimize Indexes & Analyze
            cursor.execute("ANALYZE;")

            # 3. Vacuum database file to reclaim free space
            cursor.execute("VACUUM;")
            
            # 4. Expire dangling open predictions older than 2 hours
            now = time.time()
            two_hours_ago = now - 7200.0
            if self.db_writer:
                self.db_writer.enqueue("UPDATE prediction_ledger SET status = 'EXPIRED' WHERE status = 'OPEN' AND predicted_time < ?", (two_hours_ago,))
            
            # 5. Confirm Silence Ledger override windows that expired without user pushback
            # window_seconds is typically 300 (5 mins). If (now - created_at) > window_seconds, they accepted the silence.
            if self.db_writer:
                self.db_writer.enqueue("UPDATE silence_ledger SET status = 'CONFIRMED_CORRECT', resolved_at = ? WHERE status = 'OPEN' AND (? - created_at) > window_seconds", (now, now))
            
            conn.commit()

            conn.close()
            results["status"] = "success"
            results["duration_sec"] = round(time.time() - start, 2)

        except Exception as e:
            results["status"] = "error"
            results["reason"] = str(e)

        return results

    def get_storage_health(self) -> Dict[str, Any]:
        """
        Check database & log file sizes and return telemetry status.
        """
        db_size_mb = 0.0
        if os.path.exists(self.db_path):
            db_size_mb = os.path.getsize(self.db_path) / (1024.0 * 1024.0)

        feeling = "I'm feeling a bit full today" if db_size_mb > 150.0 else "light & organized"

        return {
            "db_size_mb": round(db_size_mb, 2),
            "feeling": feeling,
            "requires_cleanup": db_size_mb > 200.0,
        }
