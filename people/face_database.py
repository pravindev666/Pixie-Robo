"""
Face Database Index.
Stores lightweight face embedding descriptors (128 floats / 512 bytes per person).
Zero raw video or image storage.
"""

from typing import Dict, List, Optional, Tuple
import math

class FaceDatabase:
    def __init__(self):
        self._index: Dict[int, List[float]] = {}

    def store_embedding(self, person_id: int, embedding: List[float]) -> None:
        self._index[person_id] = embedding.copy()

    def remove_embedding(self, person_id: int) -> bool:
        if person_id in self._index:
            del self._index[person_id]
            return True
        return False

    def get_embedding(self, person_id: int) -> Optional[List[float]]:
        return self._index.get(person_id)

    def match_face(self, target_embedding: List[float], threshold: float = 0.78) -> Optional[Tuple[int, float]]:
        """
        Calculates cosine similarity / Euclidean distance against indexed face embeddings.
        Returns (person_id, confidence_match) if above threshold (default 0.78 for strict privacy & false-positive prevention).
        """
        best_match_id: Optional[int] = None
        best_score: float = 0.0

        for pid, emb in self._index.items():
            score = self._cosine_similarity(target_embedding, emb)
            if score > best_score:
                best_score = score
                best_match_id = pid

        if best_match_id is not None and best_score >= threshold:
            return (best_match_id, round(best_score, 3))
        return None

    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        if len(vec1) != len(vec2) or not vec1:
            return 0.0
        dot = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a * a for a in vec1))
        norm2 = math.sqrt(sum(b * b for b in vec2))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)
