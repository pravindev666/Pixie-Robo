"""
Character Ambient Sound Effects Engine.
Triggers warm, non-speech vocalizations and ambient sound cues:
- soft_chime
- hmm_curious
- soft_sigh
- gentle_yawn
- wolf_huff
"""

from typing import Dict, Any
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus

class SoundEffectsEngine:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus

    def trigger_sound(self, sound_name: str) -> Dict[str, Any]:
        payload = {
            "sound": sound_name,
            "category": "character_audio",
        }
        self.bus.publish(Event(
            event_type="SoundTriggered",
            payload=payload,
            source="expression.sound_effects"
        ))
        return payload

    def get_sound_for_emotion(self, emotion: str) -> str:
        mapping = {
            "happy": "soft_chime",
            "curious": "hmm_curious",
            "relaxed": "soft_sigh",
            "sleepy": "gentle_yawn",
            "excited": "wolf_huff",
        }
        return mapping.get(emotion, "soft_chime")
