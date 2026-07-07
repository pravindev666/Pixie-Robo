"""
Competing Goal Engine (Embodied Companion Architecture).
Drives emergent companion behaviors from 7 competing internal goal scores:
- OBSERVE: Spikes on motion or ambient curiosity
- REST: Spikes when energy is low or during late night
- HELP: Spikes when user needs health/hydration reminders
- PROTECT_BODY: Spikes on static posture, screen creep, or unbroken focus
- LEARN: Spikes when unknown faces or new facts are encountered
- SOCIALIZE: Spikes when a recognized friend is present
- PROTECT: Spikes during quiet hours / night watch
"""

from typing import Dict, Any
from events.event_bus import default_bus, EventBus

class GoalEngine:
    """
    Evaluates 7 competing goal scores and selects the dominant active goal.
    This creates organic, non-scripted emergent behavior.
    """

    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.goal_scores: Dict[str, float] = {
            "OBSERVE": 50.0,
            "REST": 10.0,
            "HELP": 20.0,
            "PROTECT_BODY": 15.0,
            "LEARN": 30.0,
            "SOCIALIZE": 40.0,
            "PROTECT": 10.0,
        }

    def evaluate_goals(
        self,
        energy: float,
        sleepiness: float,
        curiosity: float,
        user_present: bool,
        is_quiet_hours: bool,
        wellness_score: float,
        protect_body_score: float = 0.0,
    ) -> Dict[str, Any]:
        """
        Recalculate goal scores dynamically based on world state & personality drives.
        Returns the dominant winning goal.
        """
        # 1. REST goal — driven by sleepiness and low energy
        self.goal_scores["REST"] = (sleepiness * 0.7) + (max(0.0, 100.0 - energy) * 0.3)

        # 2. OBSERVE goal — driven by curiosity & visual motion
        self.goal_scores["OBSERVE"] = curiosity * 0.9

        # 3. HELP goal — spikes when user wellness score drops
        self.goal_scores["HELP"] = (100.0 - wellness_score) * 0.8

        # 4. PROTECT_BODY goal — spikes on posture stagnation & screen creep
        self.goal_scores["PROTECT_BODY"] = protect_body_score

        # 5. SOCIALIZE goal — spikes when user is present
        self.goal_scores["SOCIALIZE"] = 70.0 if user_present else 15.0

        # 6. LEARN goal — moderate baseline, spikes on new encounters
        self.goal_scores["LEARN"] = 35.0 if user_present else 10.0

        # 7. PROTECT goal — spikes during quiet night hours
        self.goal_scores["PROTECT"] = 80.0 if is_quiet_hours else 10.0

        # Find dominant goal
        dominant_goal = max(self.goal_scores, key=self.goal_scores.get)

        return {
            "dominant_goal": dominant_goal,
            "scores": self.goal_scores.copy(),
        }
