import time
from typing import Dict, Any, List
from datetime import datetime
from events.contracts import Event
from events.event_bus import default_bus, EventBus
from database.db import DatabaseManager
from database.db_writer import DBWriter

class WeeklyDigestEngine:
    """
    Computes a weekly summary of Pixie's helpfulness and generates a templated digest.
    Runs on Sundays after 8:00 PM if it hasn't run yet today.
    """
    
    def __init__(self, db: DatabaseManager, db_writer: DBWriter, bus: EventBus = default_bus):
        self.db = db
        self.db_writer = db_writer
        self.bus = bus
        self.last_checked_day = -1
        
    def check_due(self) -> None:
        """Called repeatedly from the life loop (or daily rhythm)."""
        now = datetime.now()
        
        # Is it Sunday (6) and past 8 PM (20)?
        if now.weekday() == 6 and now.hour >= 20:
            # Did we already run today?
            if self.last_checked_day != now.day:
                self.last_checked_day = now.day
                self._run_digest()

    def _run_digest(self) -> None:
        """Compute the digest and trigger delivery."""
        conn = self.db.get_connection()
        
        # 1. Check if we already ran this week (prevent double fire if restarted)
        now_ts = time.time()
        one_day_ago = now_ts - 86400
        cursor = conn.execute("SELECT id FROM digest_history WHERE generated_at > ?", (one_day_ago,))
        if cursor.fetchone() is not None:
            return  # Already ran recently
            
        # 2. Compute Prediction Accuracy
        cursor = conn.execute("SELECT count(*) as total, sum(case when abs(delta_minutes) <= 10 then 1 else 0 end) as hits FROM prediction_ledger WHERE status = 'CLOSED'")
        row = cursor.fetchone()
        prediction_accuracy = 0.0
        if row and row['total'] > 0:
            prediction_accuracy = row['hits'] / float(row['total'])
            
        # 3. Compute Silence Overrides
        cursor = conn.execute("SELECT count(*) as total, sum(case when status = 'OVERRIDDEN' then 1 else 0 end) as overrides FROM silence_ledger WHERE status IN ('CONFIRMED_CORRECT', 'OVERRIDDEN')")
        row = cursor.fetchone()
        override_rate = 0.0
        if row and row['total'] > 0:
            override_rate = row['overrides'] / float(row['total'])
            
        # Compose templated phrase
        lines = []
        if prediction_accuracy >= 0.7:
            lines.append(f"I predicted your breaks correctly {prediction_accuracy:.0%} of the time this week.")
        elif row and row['total'] > 0:
            lines.append(f"I'm still learning your rhythm — only {prediction_accuracy:.0%} accurate this week.")
            
        if override_rate > 0.3:
            lines.append("I stayed quiet at the wrong moment a few times — I'll speak up more.")
        elif row and row['total'] > 0:
            lines.append("It seems you appreciated my silent presence this week.")
            
        summary_text = " ".join(lines)
        if not summary_text:
            summary_text = "I don't have enough data for a weekly digest yet, but I'm paying attention."
            
        # Persist to DB
        sql = """
        INSERT INTO digest_history 
        (generated_at, summary_text, prediction_accuracy, override_rate)
        VALUES (?, ?, ?, ?)
        """
        self.db_writer.enqueue(sql, (now_ts, summary_text, prediction_accuracy, override_rate))
        
        # Announce
        self.bus.publish(Event(
            event_type="ActionRequested",
            payload={"action": "SPEAK", "text": "Weekly Digest: " + summary_text},
            source="system.weekly_digest"
        ))
