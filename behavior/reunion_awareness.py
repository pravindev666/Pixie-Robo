"""
Reunion & Farewell Awareness Engine (`behavior/reunion_awareness.py`).
Tracks absence duration and fires contextually appropriate reunion greetings.
Detects farewell signals (backpack grab → door approach) and fires goodbye speech.

Reunion tiers:
  < 5 min   → no special greeting (normal)
  5–30 min  → warm glance + soft ear perk
  30 min–2h → gentle "welcome back" expression
  2h–48h    → notably warm reunion ("I missed you!")
  48h+      → warmest reunion ("Welcome back, I kept watching over things")
"""

import time
from typing import Dict, Any, Optional
from events.contracts import Event
from events.event_bus import default_bus, EventBus


class ReunionAwarenessEngine:
    """Tracks user presence gap and fires appropriately warm reunion greetings."""

    TIER_THRESHOLDS = [
        (60 * 5,      "normal",         None),
        (60 * 30,     "warm_glance",    "...ah, back already."),
        (60 * 120,    "gentle_welcome", "...welcome back."),
        (60 * 60 * 48,"warm_reunion",   "...oh, I missed you today."),
    ]
    LONG_ABSENCE  = ("warmest_reunion", "...welcome back. I kept watching over things while you were gone.")

    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self._last_seen: Optional[float] = None
        self._user_present: bool = False
        bus.subscribe("PersonDetected", self._on_person_detected)
        bus.subscribe("PersonLeft",     self._on_person_left)

    # ──────────────────────────────────────────────────────────────────────────
    # Event handlers
    # ──────────────────────────────────────────────────────────────────────────

    def _on_person_detected(self, event: Event) -> None:
        now = time.time()
        if not self._user_present:
            self._user_present = True
            gap = now - self._last_seen if self._last_seen else 0.0
            self._fire_reunion(gap)
        self._last_seen = now

    def _on_person_left(self, event: Event) -> None:
        self._user_present = False
        self._last_seen = time.time()

    # ──────────────────────────────────────────────────────────────────────────
    # Reunion logic
    # ──────────────────────────────────────────────────────────────────────────

    def _fire_reunion(self, gap_seconds: float) -> None:
        """Select and publish the appropriate reunion tier event."""
        tier_name, speech = self.LONG_ABSENCE
        for threshold, name, s in self.TIER_THRESHOLDS:
            if gap_seconds < threshold:
                tier_name, speech = name, s
                break

        self.bus.publish(Event(
            event_type="ReunionGreeting",
            payload={
                "tier": tier_name,
                "gap_seconds": round(gap_seconds),
                "speech": speech,
            },
            source="behavior.reunion_awareness"
        ))

    def get_absence_duration(self) -> float:
        """Returns seconds since user was last seen (0 if still present)."""
        if self._user_present or self._last_seen is None:
            return 0.0
        return time.time() - self._last_seen


class FarewellAwarenessEngine:
    """
    Detects farewell signals (backpack grabbed → door approach → PersonLeft)
    and fires a contextual goodbye speech before the user exits.
    """

    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self._backpack_seen = False
        self._farewell_fired = False
        bus.subscribe("ObjectSeen",    self._on_object_seen)
        bus.subscribe("PersonLeft",    self._on_person_left)
        bus.subscribe("PersonDetected",self._on_person_detected)

    def _on_object_seen(self, event: Event) -> None:
        if event.payload.get("object") in ("backpack", "bag", "keys"):
            self._backpack_seen = True

    def _on_person_detected(self, event: Event) -> None:
        # Reset on return
        self._backpack_seen = False
        self._farewell_fired = False

    def _on_person_left(self, event: Event) -> None:
        if not self._farewell_fired:
            self._farewell_fired = True
            speech = "...see you later." if not self._backpack_seen else \
                     "...have a good one. I'll keep watch."
            self.bus.publish(Event(
                event_type="FarewellExpressed",
                payload={"speech": speech, "backpack_detected": self._backpack_seen},
                source="behavior.farewell_awareness"
            ))
