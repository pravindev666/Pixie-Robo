"""
Adaptation Engine.
Evolves trust scores, comfort metrics, and adaptive greeting styles for recognized individuals.
"""

from typing import Dict, Any, Optional
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus

class AdaptationEngine:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus

    def resolve_greeting(self, name: str, relationship_role: str, confidence: float, preferred_greeting: Optional[str] = None) -> str:
        if preferred_greeting:
            return preferred_greeting

        if confidence < 0.60:
            return "...Hello there."
        elif confidence < 0.85:
            return "...Welcome back."
        else:
            if relationship_role and relationship_role != "guest":
                return f"...Welcome back, {name}."
            return f"...Good to see you, {name}."

    def update_trust(self, current_trust: float, interaction_quality: float = 1.0) -> float:
        """
        Gradually updates trust score (0.0 to 100.0).
        """
        delta = 1.5 * interaction_quality
        new_trust = min(100.0, max(0.0, current_trust + delta))
        return round(new_trust, 1)
