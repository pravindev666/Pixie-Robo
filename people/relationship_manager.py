"""
People & Relationship Subsystem Manager.
Coordinates person profiles, face embedding matches, visit history, and contextual greetings.
"""

from typing import Dict, Any, List, Optional
from database.db import DatabaseManager
from database.repositories import PeopleRepository
from people.face_database import FaceDatabase
from people.greetings import GreetingsGenerator
from people.person import PersonProfile

class RelationshipSubsystem:
    def __init__(self, db: DatabaseManager):
        self.db = db
        self.people_repo = PeopleRepository(db)
        self.face_db = FaceDatabase()

    def register_person(self, name: str, relationship_role: str = "guest", preferred_greeting: Optional[str] = None) -> PersonProfile:
        pid = self.people_repo.add_person(name, relationship_role, preferred_greeting)
        return PersonProfile(
            person_id=pid,
            name=name,
            relationship_role=relationship_role,
            preferred_greeting=preferred_greeting
        )

    def identify_face(self, feature_embedding: List[float]) -> Optional[Dict[str, Any]]:
        match = self.face_db.match_face(feature_embedding)
        if not match:
            return None

        person_id, score = match
        person_data = self.people_repo.get_person(person_id)
        if not person_data:
            return None

        greeting = GreetingsGenerator.generate(
            name=person_data["name"],
            relationship_role=person_data.get("relationship", "guest"),
            confidence=score,
            custom_greeting=person_data.get("preferred_greeting")
        )

        return {
            "person_id": person_id,
            "name": person_data["name"],
            "relationship_role": person_data.get("relationship", "guest"),
            "confidence": score,
            "greeting": greeting,
        }
