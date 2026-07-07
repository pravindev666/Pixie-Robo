"""
Working Memory Engine.
In-memory ring buffer tracking short-term context (last 5 minutes of events, active gaze, recent interactions).
"""

from collections import deque
import time
from typing import Any, Dict, List, Optional
from events.contracts import Event

class WorkingMemory:
    def __init__(self, time_window_sec: float = 300.0, max_items: int = 50):
        self.time_window_sec = time_window_sec
        self.buffer: deque[Dict[str, Any]] = deque(maxlen=max_items)

    def add_event(self, event: Event) -> None:
        self.buffer.append(event.to_dict())
        self._prune_old_events()

    def get_recent_events(self, limit: int = 10) -> List[Dict[str, Any]]:
        self._prune_old_events()
        items = list(self.buffer)
        return items[-limit:]

    def _prune_old_events(self) -> None:
        now = time.time()
        while self.buffer and (now - self.buffer[0]["timestamp"] > self.time_window_sec):
            self.buffer.popleft()
