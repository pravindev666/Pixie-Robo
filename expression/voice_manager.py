"""
Voice Manager.
Handles soft, calm speech generation with short, warm situational phrases.
Phrases are styled with gentle pauses (e.g. "...Good morning").
"""

from typing import Dict, Any, Optional
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus

class VoiceManager:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.current_voice_profile = "pixie_soft"
        self.is_dark_mode = False
        self.bus.subscribe("BrightnessChanged", self._on_brightness)
        
    def _on_brightness(self, event: Event) -> None:
        """Environment Synchronization: Whisper/lower volume in dark settings."""
        brightness = event.payload.get("brightness", 1.0)
        if brightness < 0.2 and not self.is_dark_mode:
            self.is_dark_mode = True
            self.current_voice_profile = "pixie_whisper"
        elif brightness >= 0.2 and self.is_dark_mode:
            self.is_dark_mode = False
            self.current_voice_profile = "pixie_soft"

    def format_phrase(self, text: str) -> str:
        text = text.strip()
        if not text.startswith("..."):
            text = f"...{text}"
        return text

    def speak(self, text: str, emotion: Optional[str] = None) -> Dict[str, Any]:
        formatted_text = self.format_phrase(text)
        payload = {
            "speech": formatted_text,
            "voice_profile": self.current_voice_profile,
            "emotion": emotion or "relaxed",
        }
        self.bus.publish(Event(
            event_type=EventTypes.ACTION_REQUESTED,
            payload=payload,
            source="expression.voice"
        ))
        return payload

    def get_greeting(self, time_of_day: str) -> str:
        greetings = {
            "morning": "...Good morning.",
            "day": "...Hello there.",
            "evening": "...Good evening.",
            "night": "...Rest well tonight.",
        }
        return greetings.get(time_of_day, "...Hello.")
