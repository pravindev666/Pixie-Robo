from typing import Any
from events.contracts import Event
from events.event_bus import default_bus, EventBus

class ProtocolRouter:
    """
    Listens for 'ProtocolRequested' events and orchestrates global state changes.
    """
    def __init__(self, engine: Any, bus: EventBus = default_bus):
        self.engine = engine
        self.bus = bus
        self.bus.subscribe("ProtocolRequested", self._on_protocol)
        
    def _on_protocol(self, event: Event) -> None:
        protocol = event.payload.get("protocol")
        
        if protocol == "deep_work":
            # 1. Household DND ON
            if hasattr(self.engine, "environment_guardian"):
                self.engine.environment_guardian.is_focus_mode = True
            # 2. Increase predictive engine margin
            if hasattr(self.engine, "predictive_engine"):
                self.engine.predictive_engine.restlessness_window_margin = 15.0 # Pre-empt earlier
                
            # 3. Interruption regret window
            if hasattr(self.engine, "db_writer"):
                import time
                sql = """
                INSERT INTO silence_ledger
                (suppression_reason, suppressed_action_type, suppressed_importance, created_at, status, window_seconds)
                VALUES (?, ?, ?, ?, 'OPEN', 3600)
                """
                self.engine.db_writer.enqueue(sql, ("PROTOCOL_DEEP_WORK", "GLOBAL_NUDGE_SUPPRESSION", 1.0, time.time()))
            
            self.bus.publish(Event(
                event_type="ActionRequested",
                payload={"action": "SPEAK", "text": "Deep work protocol engaged. Do not disturb active. I'll watch your posture."},
                source="behavior.protocols"
            ))
            
        elif protocol == "sentry":
            if hasattr(self.engine, "intruder_sentinel"):
                self.engine.intruder_sentinel.verbosity = "HIGH"
                
            self.bus.publish(Event(
                event_type="ActionRequested",
                payload={"action": "SPEAK", "text": "Sentry mode activated. Logging all unrecognized faces with high priority."},
                source="behavior.protocols"
            ))
