"""
Ambient Sound Memory & Quiet Detection (`perception/sound_memory.py`).
Learns the room's normal soundscape over time and notifies when it is unusually quiet
or when a familiar sound changes character (e.g., fan speed shifts, AC becomes louder).

Also classifies voices by familiarity: known, unknown, frequent, rare.
"""

import time
from collections import deque
from typing import Dict, Any, Deque, Optional
from events.contracts import Event
from events.event_bus import default_bus, EventBus


KNOWN_AMBIENT_SOUNDS = [
    "fan", "keyboard", "door", "rain", "thunder", "tv", "ac",
    "pressure_cooker", "music", "vacuum_cleaner", "dog_barking",
]


class SoundMemoryEngine:
    """
    Tracks recurring ambient sounds and learns what "normal quiet" means
    so it can detect when the room is unusually silent.
    """

    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        # Rolling noise level (0.0–1.0) over last 60 minutes
        self._noise_history: Deque[float] = deque(maxlen=120)  # 30-sec intervals
        self._sound_counts: Dict[str, int] = {s: 0 for s in KNOWN_AMBIENT_SOUNDS}
        self._last_sample = time.time()
        bus.subscribe("NoiseLevel",   self._on_noise_level)
        bus.subscribe("SoundDetected",self._on_sound_detected)

    def _on_noise_level(self, event: Event) -> None:
        level = event.payload.get("level", 0.3)
        self._noise_history.append(float(level))
        self._check_unusual_quiet()

    def _on_sound_detected(self, event: Event) -> None:
        sound = event.payload.get("sound", "").lower()
        if sound in self._sound_counts:
            self._sound_counts[sound] += 1

    def _check_unusual_quiet(self) -> None:
        """Publish UnusuallyQuiet if current noise < 50% of running average."""
        if len(self._noise_history) < 20:
            return
        avg = sum(self._noise_history) / len(self._noise_history)
        recent = sum(list(self._noise_history)[-6:]) / 6  # last 3 min
        if avg > 0.25 and recent < avg * 0.45:
            self.bus.publish(Event(
                event_type="UnusuallyQuiet",
                payload={
                    "running_avg": round(avg, 3),
                    "recent_avg":  round(recent, 3),
                    "speech": "...it's unusually quiet today.",
                },
                source="perception.sound_memory"
            ))

    def get_familiar_sounds(self) -> Dict[str, int]:
        """Return sorted map of recurring sounds the room has learned."""
        return dict(sorted(self._sound_counts.items(), key=lambda x: x[1], reverse=True))


class VoiceFamiliarityEngine:
    """
    Classifies heard voices by familiarity before full face recognition completes.
    Levels: known / frequent / unknown / rare.
    """

    FREQUENT_THRESHOLD = 10

    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self._voice_encounters: Dict[str, int] = {}   # voice_id → count
        bus.subscribe("VoiceDetected", self._on_voice)

    def _on_voice(self, event: Event) -> None:
        vid = event.payload.get("voice_id", "unknown")
        self._voice_encounters[vid] = self._voice_encounters.get(vid, 0) + 1
        count = self._voice_encounters[vid]

        familiarity = "known"    if count >= self.FREQUENT_THRESHOLD else \
                      "frequent" if count >= 4  else \
                      "rare"     if count == 1  else \
                      "unknown"

        self.bus.publish(Event(
            event_type="VoiceFamiliarityAssessed",
            payload={"voice_id": vid, "familiarity": familiarity, "count": count},
            source="perception.sound_memory"
        ))
