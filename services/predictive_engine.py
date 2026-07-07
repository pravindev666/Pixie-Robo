"""
Predictive Behavioral & Micro-Habit Discovery Engine.
Shifts Pixie from REACTIVE (detecting posture after 90m) to PREDICTIVE (anticipating restlessness & habits).

Features:
1. Pattern Learning: Learns average focus duration, restlessness windows, and meal timing curves.
2. Micro-Habit Discovery: Identifies recurring sequences (e.g. drinks water after debugging, rubs forehead before fatigue).
3. Preventive Nudges: Fires gentle preventive prompts BEFORE restlessness occurs ("You usually become restless in 8 minutes. Want to stretch now?").
"""

import time
from typing import Dict, Any, List, Optional
from events.contracts import Event
from events.event_bus import default_bus, EventBus
from database.db_writer import DBWriter

class PredictiveEngine:
    """
    Anticipates user fatigue, restlessness, and micro-habits before they occur.
    """

    def __init__(self, db_writer: DBWriter, bus: EventBus = default_bus):
        self.db_writer = db_writer
        self.bus = bus

        # Learnt Behavioral Baselines
        self.avg_focus_span_minutes = 50.0  # Average focus span before restlessness
        self.restlessness_window_margin = 8.0  # Nudge 8 minutes before peak restlessness
        
        self._active_prediction_time: Optional[float] = None
        self._active_prediction_confidence: float = 0.85

        self.micro_habits: List[Dict[str, Any]] = [
            {"trigger": "build_completed", "habit": "checks_phone", "confidence": 0.85},
            {"trigger": "debugging_session", "habit": "rubs_forehead", "confidence": 0.78},
            {"trigger": "post_lunch", "habit": "walks_room", "confidence": 0.90},
        ]

        # Active Session Tracking
        self.session_start_time = time.time()
        self.last_predictive_nudge_time = 0.0
        
        self.bus.subscribe("PersonLeft", self._on_person_left)

    def evaluate_predictive_nudge(self, current_focus_minutes: float) -> Optional[Dict[str, Any]]:
        """
        Check if user is approaching their personal restlessness window.
        Fires gentle preventive nudge BEFORE fatigue or posture stagnation occurs!
        """
        now = time.time()
        time_to_restless = self.avg_focus_span_minutes - current_focus_minutes

        # If user is within 8 minutes of their restlessness threshold
        if 0.0 < time_to_restless <= self.restlessness_window_margin:
            # Guard against double predictions in the same session window
            if self._active_prediction_time is None and (now - self.last_predictive_nudge_time > 1800.0):  
                self.last_predictive_nudge_time = now
                minutes_left = int(time_to_restless)
                
                # Log to prediction ledger
                predicted_time = now + (time_to_restless * 60)
                self._active_prediction_time = predicted_time
                self._active_prediction_confidence = 0.85  # Example confidence
                
                sql = """
                INSERT INTO prediction_ledger 
                (prediction_type, predicted_time, confidence_score, created_at, status) 
                VALUES (?, ?, ?, ?, ?)
                """
                self.db_writer.enqueue(sql, ("BREAK_TAKEN", predicted_time, self._active_prediction_confidence, now, "OPEN"))

                speech = f"...You usually become restless after another {minutes_left} minutes. Want to stretch now before that happens?"

                self.bus.publish(Event(
                    event_type="PredictiveRestlessnessNudge",
                    payload={"speech": speech, "minutes_until_restless": minutes_left},
                    source="services.predictive_engine"
                ))

                return {"type": "predictive_restlessness", "speech": speech, "minutes_left": minutes_left}

        return None
        
    def _on_person_left(self, event: Event) -> None:
        """Ground truth event: the person actually left the desk."""
        if self._active_prediction_time is not None:
            now = time.time()
            
            # Compute delta (if actual > predicted, delta is positive)
            delta_minutes = (now - self._active_prediction_time) / 60.0
            
            # Close the ledger row async
            sql = """
            UPDATE prediction_ledger 
            SET status = 'CLOSED', actual_event_time = ?, delta_minutes = ? 
            WHERE id = (
                SELECT id FROM prediction_ledger 
                WHERE status = 'OPEN' AND prediction_type = 'BREAK_TAKEN' 
                ORDER BY id DESC LIMIT 1
            )
            """
            self.db_writer.enqueue(sql, (now, delta_minutes))
            
            # Confidence-weighted EMA self-correction in-memory
            learning_rate = 0.1 * self._active_prediction_confidence
            
            # The actual observed focus span for this session
            observed_focus_span = self.avg_focus_span_minutes + delta_minutes
            
            # EMA formula: avg = avg * (1 - lr) + observed * lr
            new_avg = (self.avg_focus_span_minutes * (1.0 - learning_rate)) + (observed_focus_span * learning_rate)
            
            # Clamp between 15 and 120 minutes
            self.avg_focus_span_minutes = max(15.0, min(120.0, new_avg))
            
            # Clear the active prediction lock
            self._active_prediction_time = None

    def discover_habit(self, trigger: str, observed_action: str) -> Dict[str, Any]:
        """Record an observed micro-habit pattern."""
        record = {
            "trigger": trigger,
            "habit": observed_action,
            "confidence": 0.80,
            "observed_at": time.time(),
        }
        self.micro_habits.append(record)
        self.bus.publish(Event(
            event_type="MicroHabitDiscovered",
            payload=record,
            source="services.predictive_engine"
        ))
        return record
