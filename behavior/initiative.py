"""
Ambient Initiative Engine (Consideration, Priority Tier Arbitration & Nudge Batching).
Prevents nudge stacking, arbitrates priorities, and respects focus mode while letting SAFETY overrides punch through.

Priority Tiers:
- Tier 1: SAFETY (Hard-ceiling posture override, 3x hydration ceiling, emergency) -> Punches through DND!
- Tier 2: HEALTH (Standard hydration, 20-20-20 eye strain, break prompts)
- Tier 3: HOUSEHOLD_SOCIAL (DND mode toggles, greetings, friend visits)
- Tier 4: INFORMATIONAL (Morning briefing, day disorientation callout, trivia)
"""

import time
from typing import Dict, Any, Optional
from events.event_bus import default_bus, EventBus

class PriorityTier:
    SAFETY = 1         # Hard-ceiling posture override, emergency
    HEALTH = 2         # Water, eye strain, stretch
    HOUSEHOLD_SOCIAL = 3  # Greetings, friend visits, DND toggle
    INFORMATIONAL = 4  # Morning briefing, date callout, trivia

class InitiativeEngine:
    """
    Evaluates Action Importance vs Interruption Cost with Priority Tiers & Inter-Nudge Cooldown.
    """

    def __init__(self, inter_nudge_cooldown_sec: float = 600.0, bus: EventBus = default_bus):
        self.bus = bus
        self.inter_nudge_cooldown_sec = inter_nudge_cooldown_sec  # 10 minutes default
        self.last_nudge_timestamp = 0.0

    def should_speak(
        self,
        action_importance: float,
        priority_tier: int = PriorityTier.HEALTH,
        is_typing: bool = False,
        user_speaking: bool = False,
        user_idle_seconds: float = 0.0,
        is_quiet_hours: bool = False,
        is_dnd_active: bool = False,
    ) -> Dict[str, Any]:
        """
        Calculate Interruption Cost and evaluate if Action is approved.
        Tier 1 (SAFETY) ALWAYS punches through DND and inter-nudge cooldown!
        """
        now = time.time()

        # 1. Tier 1 (SAFETY) Hard-Ceiling Override
        if priority_tier == PriorityTier.SAFETY:
            self.last_nudge_timestamp = now
            return {
                "should_speak": True,
                "priority_tier": "SAFETY",
                "action_importance": 100.0,
                "interruption_cost": 0.0,
                "reason": "SAFETY Tier Override (Punches through DND & Cooldown)",
            }

        # 2. Inter-Nudge Cooldown Check (10-minute spacing between nudges)
        if (now - self.last_nudge_timestamp) < self.inter_nudge_cooldown_sec:
            return {
                "should_speak": False,
                "priority_tier": priority_tier,
                "action_importance": action_importance,
                "interruption_cost": 100.0,
                "reason": f"Inter-nudge cooldown active ({int(self.inter_nudge_cooldown_sec - (now - self.last_nudge_timestamp))}s remaining)",
            }

        # 3. Calculate Interruption Cost for Health/Social/Informational tiers
        cost = 30.0

        if is_dnd_active:
            cost += 50.0  # DND Focus Mode raises cost sharply
        if user_speaking:
            cost += 40.0  # User is talking
        if is_typing:
            cost += 30.0  # User is actively typing
        if is_quiet_hours:
            cost += 25.0  # Quiet hours penalty

        if user_idle_seconds > 180.0:
            cost = max(10.0, cost - 30.0)

        cost = max(0.0, min(100.0, cost))
        allowed = action_importance > cost

        if allowed:
            self.last_nudge_timestamp = now

        return {
            "should_speak": allowed,
            "priority_tier": priority_tier,
            "action_importance": round(action_importance, 1),
            "interruption_cost": round(cost, 1),
            "reason": "Importance exceeds cost" if allowed else "Interruption cost too high; waiting for natural pause",
        }
