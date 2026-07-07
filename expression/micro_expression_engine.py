"""
Micro-Expression Engine (`expression/micro_expression_engine.py`).
Generates tiny, involuntary body movements every 2–15 seconds to make Pixie feel alive.
Movements are NOT random — they are driven by:
- Room activity level (quiet / busy)
- User presence & attention target
- Personality drives (curiosity, energy, sleepiness)
- Silence Philosophy state
- Room brightness → pupil size
- Mood → blink rate, breathing pace, ear posture

This is the layer that turns a static 2D canvas character into a living companion.
"""

import time
import random
from typing import Dict, Any, Optional
from events.contracts import Event
from events.event_bus import default_bus, EventBus


# Ear posture constants
EAR_POSTURE = {
    "relaxed":   {"angle": 0,    "droop": 0.0},
    "curious":   {"angle": 15,   "droop": 0.0},
    "concerned": {"angle": 8,    "droop": 0.1},
    "sleeping":  {"angle": -20,  "droop": 0.6},
    "alert":     {"angle": 25,   "droop": 0.0},
    "happy":     {"angle": 10,   "droop": 0.0},
}

# Blink rate (seconds between blinks)
BLINK_RATES = {
    "idle":        4.5,
    "relaxed":     5.0,
    "thinking":    4.0,
    "eye_contact": 8.0,     # blink less during eye contact
    "surprise":    12.0,    # barely blink during surprise
    "curious":     7.0,
    "sleeping":    0.0,     # closed, no blink needed
}

# Breathing pace (seconds per full inhale-exhale cycle)
BREATHING_PACE = {
    "calm":    4.0,
    "excited": 2.5,
    "sleeping":6.0,
    "idle":    4.0,
}


class MicroExpressionEngine:
    """
    Generates continuous, contextual micro-movements for Pixie's canvas body.
    Called on every life loop tick to decide whether a micro-event should fire.
    """

    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self._last_blink = 0.0
        self._last_saccade = 0.0
        self._last_ear_flick = 0.0
        self._last_weight_shift = 0.0
        self._last_breath_phase = 0.0
        self._breath_phase = 0.0  # 0.0 → 1.0 inhale, 1.0 → 0.0 exhale
        self._pupil_size = 0.5    # 0.0 (fully contracted) → 1.0 (fully dilated)

    # ──────────────────────────────────────────────────────────────────────────
    # Public tick API — call once per life loop
    # ──────────────────────────────────────────────────────────────────────────

    def tick(
        self,
        now: float,
        qualitative_state: str = "idle",
        room_brightness: str = "normal",    # dark / dim / normal / bright
        user_present: bool = True,
        user_in_flow: bool = False,
        curiosity: float = 50.0,
        energy: float = 80.0,
        sleepiness: float = 10.0,
        sound_event: Optional[str] = None,  # "left" / "right" / "behind" / None
    ) -> Dict[str, Any]:
        """
        Evaluate and fire any micro-expressions that are due.
        Returns a dict of all micro-events that fired this tick for the frontend.
        """
        events_fired = {}

        # 1. Pupil update (brightness-driven, near-instant)
        events_fired["pupil"] = self._update_pupil(room_brightness, qualitative_state)

        # 2. Breathing (continuous sine-wave simulation)
        events_fired["breath"] = self._update_breath(now, qualitative_state, sleepiness)

        # 3. Intelligent blink
        blink = self._check_blink(now, qualitative_state, user_present)
        if blink:
            events_fired["blink"] = blink

        # 4. Eye saccade (subtle gaze dart)
        saccade = self._check_saccade(now, qualitative_state, user_present, curiosity)
        if saccade:
            events_fired["saccade"] = saccade

        # 5. Ear posture & directional hearing
        ear = self._update_ear(qualitative_state, sound_event, curiosity, sleepiness)
        events_fired["ear"] = ear

        # 6. Ear curiosity flick on unknown sound
        if sound_event and now - self._last_ear_flick > 3.0:
            self._last_ear_flick = now
            events_fired["ear_flick"] = {"direction": sound_event, "duration_ms": 400}

        # 7. Weight shift (idle body sway every few minutes)
        shift = self._check_weight_shift(now, qualitative_state, energy)
        if shift:
            events_fired["weight_shift"] = shift

        # 8. Publish all micro-expression events to bus
        if events_fired:
            self.bus.publish(Event(
                event_type="MicroExpressionTick",
                payload=events_fired,
                source="expression.micro_expression_engine"
            ))

        return events_fired

    # ──────────────────────────────────────────────────────────────────────────
    # Private helpers
    # ──────────────────────────────────────────────────────────────────────────

    def _update_pupil(self, room_brightness: str, state: str) -> Dict[str, Any]:
        """Adjust pupil dilation based on ambient room brightness and excitement."""
        target = {
            "bright": 0.2,
            "normal": 0.5,
            "dim":    0.7,
            "dark":   0.9,
        }.get(room_brightness, 0.5)

        # Excitement/curiosity dilates slightly
        if state in ("excited", "curious", "happy"):
            target = min(1.0, target + 0.1)

        # Smoothly drift toward target (lerp 20% per tick)
        self._pupil_size = self._pupil_size + (target - self._pupil_size) * 0.2
        return {"size": round(self._pupil_size, 3)}

    def _update_breath(self, now: float, state: str, sleepiness: float) -> Dict[str, Any]:
        """Simulate a continuous breathing sine-wave cycle."""
        pace = BREATHING_PACE.get("sleeping" if sleepiness > 80 else
                                  "excited"  if state in ("excited", "happy") else
                                  "calm", 4.0)
        # Advance phase
        elapsed = now - self._last_breath_phase
        self._last_breath_phase = now
        self._breath_phase = (self._breath_phase + elapsed / pace) % 1.0
        amplitude = 0.04 if sleepiness > 80 else 0.08 if state == "excited" else 0.06
        import math
        value = math.sin(self._breath_phase * 2 * math.pi) * amplitude
        return {"phase": round(self._breath_phase, 3), "value": round(value, 4)}

    def _check_blink(self, now: float, state: str, user_present: bool) -> Optional[Dict]:
        """Fire a blink if enough time has passed according to state-adjusted blink rate."""
        rate_key = "eye_contact" if user_present else state
        rate = BLINK_RATES.get(rate_key, BLINK_RATES.get(state, 5.0))
        if rate == 0.0:
            return None
        # Add small jitter
        jitter = random.uniform(-0.5, 0.5)
        if now - self._last_blink >= rate + jitter:
            self._last_blink = now
            return {"type": "full_blink", "duration_ms": random.randint(120, 200)}
        return None

    def _check_saccade(self, now: float, state: str, user_present: bool, curiosity: float) -> Optional[Dict]:
        """Fire a subtle eye dart every 5–25 seconds, more frequent when curious."""
        base_interval = max(5.0, 25.0 - (curiosity / 100.0) * 15.0)
        if not user_present:
            base_interval *= 0.5   # glance around more when alone
        if now - self._last_saccade >= base_interval + random.uniform(-1.0, 2.0):
            self._last_saccade = now
            direction = random.choice(["left", "right", "up", "down", "center"])
            magnitude = round(random.uniform(0.02, 0.08), 3)
            return {"direction": direction, "magnitude": magnitude, "return_ms": 600}
        return None

    def _update_ear(self, state: str, sound_event: Optional[str], curiosity: float, sleepiness: float) -> Dict[str, Any]:
        """Select ear posture based on mood and incoming sound direction."""
        posture_key = "sleeping" if sleepiness > 80 else \
                      "curious"  if curiosity > 65 else \
                      "alert"    if sound_event else \
                      "relaxed"
        posture = EAR_POSTURE.get(posture_key, EAR_POSTURE["relaxed"])
        result = dict(posture)
        if sound_event:
            result["lean"] = sound_event   # "left", "right", "behind"
        return result

    def _check_weight_shift(self, now: float, state: str, energy: float) -> Optional[Dict]:
        """Occasionally shift body weight to avoid statue-like stillness."""
        interval = 240.0 if state == "idle" else 480.0
        if energy < 30:
            interval = 120.0   # tired → shift more often
        if now - self._last_weight_shift >= interval + random.uniform(-20.0, 20.0):
            self._last_weight_shift = now
            direction = random.choice(["left", "right", "forward", "settle"])
            return {"direction": direction, "duration_ms": 1200}
        return None
