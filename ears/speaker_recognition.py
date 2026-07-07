"""
Speaker Recognition Engine.
Matches voice embeddings to speaker profiles in people/ subsystem.
"""

from typing import Dict, Any, List, Optional
import math

class SpeakerRecognition:
    def __init__(self):
        self._index: Dict[int, List[float]] = {}

    def store_speaker_embedding(self, person_id: int, voice_vector: List[float]) -> None:
        self._index[person_id] = voice_vector.copy()

    def identify_speaker(self, voice_vector: List[float], threshold: float = 0.7) -> Optional[int]:
        best_match: Optional[int] = None
        best_score = 0.0

        for pid, vec in self._index.items():
            score = self._similarity(voice_vector, vec)
            if score > best_score:
                best_score = score
                best_match = pid

        if best_match is not None and best_score >= threshold:
            return best_match
        return None

    def _similarity(self, v1: List[float], v2: List[float]) -> float:
        if len(v1) != len(v2) or not v1:
            return 0.0
        dot = sum(a * b for a, b in zip(v1, v2))
        n1 = math.sqrt(sum(a * a for a in v1))
        n2 = math.sqrt(sum(b * b for b in v2))
        return dot / (n1 * n2) if (n1 > 0 and n2 > 0) else 0.0
