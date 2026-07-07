"""
Learning Engine Coordinator.
Listens to FaceDetected / FaceMoved events, resolves identity confidence, updates database metadata,
and emits RelationshipUpdated events.
"""

import time
from typing import Dict, Any, Optional
from database.db import DatabaseManager
from database.repositories import PeopleRepository
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus
from learning.adaptation_engine import AdaptationEngine
from learning.confidence_engine import ConfidenceEngine

class LearningEngine:
    def __init__(self, db: DatabaseManager, bus: EventBus = default_bus):
        self.db = db
        self.bus = bus
        self.people_repo = PeopleRepository(db)
        self.adaptation_engine = AdaptationEngine(bus)

    def process_person_visit(self, person_id: int, feature_match_score: float = 0.85) -> Dict[str, Any]:
        person = self.people_repo.get_person(person_id)
        if not person:
            return {}

        visit_count = person.get("visit_count", 0) + 1
        self.people_repo.record_visit(person_id)

        confidence = ConfidenceEngine.calculate_confidence(visit_count, feature_match_score)
        label = ConfidenceEngine.get_relationship_label(person["name"], person["relationship"], confidence)
        greeting = self.adaptation_engine.resolve_greeting(
            person["name"], person["relationship"], confidence, person.get("preferred_greeting")
        )

        payload = {
            "person_id": person_id,
            "name": person["name"],
            "relationship": person["relationship"],
            "confidence": confidence,
            "label": label,
            "greeting": greeting,
            "visit_count": visit_count,
            "timestamp": time.time(),
        }

        self.bus.publish(Event(
            event_type="RelationshipUpdated",
            payload=payload,
            source="learning.engine"
        ))

        return payload
