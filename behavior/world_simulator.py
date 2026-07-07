"""
Tiny World Simulator (Lightweight Decision Outcome Simulation).
Simulates expected outcomes before acting:
- Simulation A: User annoyed (-5.0 utility)
- Simulation B: User drinks water / stretches (+10.0 utility)
- Simulation C: User ignores (0.0 utility)

Chooses the action with the highest expected benefit without using heavy LLMs.
"""

from typing import Dict, Any, List

class TinyWorldSimulator:
    """
    Lightweight decision outcome simulator evaluating expected utility of candidate actions.
    """

    def simulate_outcomes(
        self,
        action_name: str,
        user_in_flow: bool = False,
        is_dnd: bool = False,
        user_hydration_skips: int = 0
    ) -> Dict[str, Any]:
        """
        Simulate outcome probabilities & expected utility for an action.
        """
        if is_dnd and action_name != "SAFETY_OVERRIDE":
            # Simulation A (User annoyed) dominates during DND
            return {
                "best_action": "SUPPRESS",
                "expected_utility": -5.0,
                "reason": "DND Active — high annoyance probability",
            }

        if user_in_flow:
            if user_hydration_skips >= 3 or action_name == "SAFETY_OVERRIDE":
                return {
                    "best_action": action_name,
                    "expected_utility": +8.5,
                    "reason": "Safety override beats flow-state cost",
                }
            else:
                return {
                    "best_action": "QUEUE",
                    "expected_utility": +2.0,
                    "reason": "Flow state active — queue action for natural pause",
                }

        return {
            "best_action": action_name,
            "expected_utility": +9.0,
            "reason": "Optimal window — high expected benefit",
        }
