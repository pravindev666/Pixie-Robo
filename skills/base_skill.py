"""
Base Skill Abstract Class.
All skills must inherit from BaseSkill and handle events cleanly.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from events.contracts import Event
from events.event_bus import EventBus

class BaseSkill(ABC):
    def __init__(self, name: str, version: str = "1.0.0", bus: Optional[EventBus] = None):
        self.name = name
        self.version = version
        self.bus = bus
        self.enabled = True

    @abstractmethod
    def handle_event(self, event: Event) -> Optional[Dict[str, Any]]:
        """Process an incoming event if relevant to this skill."""
        pass

    def get_manifest(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "version": self.version,
            "enabled": self.enabled,
        }
