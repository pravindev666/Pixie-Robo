"""
Prioritized Attention Engine.
Determines what deserves Pixie's attention right now.
Priority chain:
1. Active User Typing (Focused Work -> Respectful Quiet Attention)
2. Mouse Motion Delta (Glance / Track)
3. Ambient Environment (Random Glance)
"""

from typing import Any, Dict
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus

class AttentionEngine:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.current_attention = "ambient"
        self.target_coords = {"x": 0.0, "y": 0.0}

    def evaluate(self, presence: str, is_typing: bool, cursor_pos: Dict[str, float], mouse_active: bool, face_pos: Any = None, is_eye_contact: bool = False) -> Dict[str, Any]:
        previous_target = self.current_attention

        if is_eye_contact and face_pos:
            self.current_attention = "face_contact"
            self.target_coords = {"x": face_pos.get("center_x", 0.0), "y": face_pos.get("center_y", 0.0)}
        elif face_pos:
            self.current_attention = "face_tracking"
            self.target_coords = {"x": face_pos.get("center_x", 0.0), "y": face_pos.get("center_y", 0.0)}
        elif is_typing:
            self.current_attention = "focused_work"
            self.target_coords = {"x": 0.0, "y": 0.2} # Slight downward supportive glance
        elif mouse_active:
            self.current_attention = "cursor"
            self.target_coords = cursor_pos
        else:
            self.current_attention = "ambient"
            self.target_coords = {"x": 0.0, "y": 0.0}

        if self.current_attention != previous_target:
            self.bus.publish(Event(
                event_type="AttentionShifted",
                payload={
                    "attention": self.current_attention,
                    "target": self.target_coords,
                },
                source="social.attention"
            ))

        return {
            "attention": self.current_attention,
            "target": self.target_coords,
        }
