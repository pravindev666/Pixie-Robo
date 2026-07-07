"""
Event definitions and contracts.
Standard envelope format for all published events across Pixie-Robo OS.
"""

import time
from dataclasses import dataclass, field
from typing import Any, Dict

@dataclass
class Event:
    event_type: str
    payload: Dict[str, Any] = field(default_factory=dict)
    source: str = "system"
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_type": self.event_type,
            "payload": self.payload,
            "source": self.source,
            "timestamp": self.timestamp,
        }

# Predefined Event Types
class EventTypes:
    PERSON_DETECTED = "PersonDetected"
    PERSON_LEFT = "PersonLeft"
    WAKE_WORD_DETECTED = "WakeWordDetected"
    MOTION_DETECTED = "MotionDetected"
    EMOTION_CHANGED = "EmotionChanged"
    STATE_CHANGED = "StateChanged"
    ACTION_REQUESTED = "ActionRequested"
    WATER_REMINDER = "WaterReminder"
    MEMORY_STORED = "MemoryStored"
    PHONE_CONNECTED = "PhoneConnected"
    TICK = "KernelTick"
