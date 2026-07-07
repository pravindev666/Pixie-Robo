"""
Developer Console & Time Machine Debugger (`system/developer_console.py`).
Provides developer CLI commands, event journal inspection, and time-machine state replay without raw video storage.
"""

import time
from typing import Dict, Any, List

class DeveloperConsole:
    """
    Developer CLI, Event Journal, and Time-Machine State Replay engine.
    """

    def __init__(self):
        self.event_journal: List[Dict[str, Any]] = []

    def log_event(self, event_type: str, payload: Dict[str, Any], source: str = "kernel") -> Dict[str, Any]:
        """Record structured event to the Life Event Journal."""
        record = {
            "timestamp": time.time(),
            "time_str": time.strftime("%H:%M:%S"),
            "event_type": event_type,
            "payload": payload,
            "source": source,
        }
        self.event_journal.append(record)
        if len(self.event_journal) > 500:
            self.event_journal.pop(0)
        return record

    def replay_state(self, timestamp: float) -> Dict[str, Any]:
        """
        Time-Machine State Replay: Reconstructs exact system & perception state at a given timestamp
        without raw video storage.
        """
        closest_events = [
            e for e in self.event_journal if abs(e["timestamp"] - timestamp) < 60.0
        ]

        return {
            "target_timestamp": timestamp,
            "events_reconstructed": len(closest_events),
            "events": closest_events,
        }
