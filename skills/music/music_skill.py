"""
Music & Media Control Skill.
Provides playback state management and audio controls.
"""

from typing import Dict, Any, Optional
from events.contracts import Event
from skills.base_skill import BaseSkill

class MusicSkill(BaseSkill):
    def __init__(self):
        super().__init__(name="music", version="1.0.0")
        self.is_playing = False
        self.current_track = "Ambient Lo-Fi"

    def handle_event(self, event: Event) -> Optional[Dict[str, Any]]:
        if event.event_type == "MusicControl":
            cmd = event.payload.get("command", "play")
            if cmd == "play":
                self.is_playing = True
                msg = f"...Playing {self.current_track}."
            else:
                self.is_playing = False
                msg = "...Music paused."
            return {
                "skill": self.name,
                "playing": self.is_playing,
                "message": msg,
                "action": "speak",
            }
        return None
