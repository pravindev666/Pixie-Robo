"""
Confidence Engine.
Calculates non-binary recognition confidence scores (0.0 to 1.0) for individuals based on visit count,
feature match score, and interaction history.
"""

from typing import Dict, Any

class ConfidenceEngine:
    @staticmethod
    def calculate_confidence(visit_count: int, feature_match_score: float = 0.8) -> float:
        """
        Calculates confidence score as a percentage between 0.5 (initial match) and 0.99 (high certainty).
        """
        # Base confidence from feature match
        base = max(0.5, min(0.95, feature_match_score))
        
        # Incremental growth based on visit frequency
        frequency_boost = min(0.2, visit_count * 0.02)
        
        confidence = min(0.99, base + frequency_boost)
        return round(confidence, 3)

    @staticmethod
    def get_relationship_label(name: str, relationship_role: str, confidence: float) -> str:
        if confidence < 0.60:
            return "Uncertain / Visitor"
        elif confidence < 0.85:
            return f"Likely {name} ({int(confidence * 100)}%)"
        else:
            return f"{name} ({relationship_role})"
