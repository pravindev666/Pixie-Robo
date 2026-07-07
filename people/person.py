"""
Person Profile Data Model.
Represents individual metadata profile: ID, Name, Relationship, Confidence %, Visit Count, Greeting Style, Trust, Comfort.
"""

from dataclasses import dataclass, field
import time
from typing import Dict, Any, Optional

@dataclass
class PersonProfile:
    person_id: int
    name: str
    relationship_role: str = "guest"
    confidence: float = 0.5
    visit_count: int = 1
    trust_score: float = 50.0
    comfort_score: float = 50.0
    preferred_greeting: Optional[str] = None
    usual_arrival_time: Optional[str] = None
    favorite_drink: Optional[str] = None
    last_seen_at: float = field(default_factory=time.time)
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "person_id": self.person_id,
            "name": self.name,
            "relationship_role": self.relationship_role,
            "confidence": round(self.confidence, 3),
            "visit_count": self.visit_count,
            "trust_score": round(self.trust_score, 1),
            "comfort_score": round(self.comfort_score, 1),
            "preferred_greeting": self.preferred_greeting,
            "usual_arrival_time": self.usual_arrival_time,
            "favorite_drink": self.favorite_drink,
            "last_seen_at": self.last_seen_at,
            "created_at": self.created_at,
        }
