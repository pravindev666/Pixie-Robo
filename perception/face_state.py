"""
Face State Data Model.
Represents current detected face metrics and gaze alignment.
"""

from dataclasses import dataclass, field
import time
from typing import Dict, Any

@dataclass
class FaceState:
    face_id: str
    center_x: float  # Normalized -1.0 (left) to 1.0 (right)
    center_y: float  # Normalized -1.0 (top) to 1.0 (bottom)
    width: float     # Normalized bounding box width
    height: float    # Normalized bounding box height
    distance: float  # Estimated relative distance (0.1 close, 1.0 far)
    confidence: float # Detection confidence (0.0 to 1.0)
    is_eye_contact: bool = False
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "face_id": self.face_id,
            "center_x": round(self.center_x, 3),
            "center_y": round(self.center_y, 3),
            "width": round(self.width, 3),
            "height": round(self.height, 3),
            "distance": round(self.distance, 3),
            "confidence": round(self.confidence, 3),
            "is_eye_contact": self.is_eye_contact,
            "timestamp": self.timestamp,
        }
