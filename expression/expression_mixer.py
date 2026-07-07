"""
Expression Mixer.
Blends multiple emotional states using fractional weights (e.g. 70% Relaxed + 30% Curious)
and linearly interpolates physical Action Units across ears, eyes, pupils, head tilts, and mouth.
"""

from typing import Dict, Any
from expression.animation_contracts import EXPRESSION_CONTRACTS, get_expression_contract

class ExpressionMixer:
    @staticmethod
    def mix(weights: Dict[str, float]) -> Dict[str, Any]:
        """
        Mixes expression contracts based on normalized weights.
        Example: weights = {"relaxed": 0.7, "curious": 0.3}
        """
        if not weights:
            return get_expression_contract("relaxed")

        # Normalize weights so sum equals 1.0
        total_weight = sum(weights.values())
        if total_weight <= 0:
            return get_expression_contract("relaxed")

        norm_weights = {k: v / total_weight for k, v in weights.items()}

        blended: Dict[str, float] = {
            "ear_left_angle": 0.0,
            "ear_right_angle": 0.0,
            "pupil_dilation": 0.0,
            "head_tilt": 0.0,
            "eyebrow_raise": 0.0,
            "squint": 0.0,
        }

        for exp_name, w in norm_weights.items():
            contract = get_expression_contract(exp_name)
            for param, val in contract.items():
                if param in blended and isinstance(val, (int, float)):
                    blended[param] += val * w

        # Round blended parameters for clean transmission
        return {k: round(v, 3) for k, v in blended.items()}
