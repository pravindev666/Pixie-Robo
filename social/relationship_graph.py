"""
Relationship Graph Engine (Social Graph vs Flat Profiles).
Understands biological relationships (Primary User, Mother, Father, Friend, Delivery Guy, Neighbor)
and edge metadata (visit frequency, trust score, typical arrival window, conversation length).
"""

import time
from typing import Dict, Any, List, Optional
from events.contracts import Event
from events.event_bus import default_bus, EventBus

class RelationshipGraph:
    """
    Graph structure representing family, friends, and visitors with trust scores and visit frequencies.
    """

    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.graph: Dict[str, Dict[str, Any]] = {
            "Pravin": {
                "role": "Primary User / Founder",
                "relationship": "self",
                "trust_score": 1.0,
                "visit_count": 999,
                "last_seen": time.time(),
                "typical_arrival_window": "08:00 AM",
            },
            "Father": {
                "role": "Father",
                "relationship": "family",
                "trust_score": 0.95,
                "visit_count": 42,
                "last_seen": time.time() - 86400.0,
                "typical_arrival_window": "06:30 PM",
            },
            "Mother": {
                "role": "Mother",
                "relationship": "family",
                "trust_score": 0.95,
                "visit_count": 35,
                "last_seen": time.time() - 172800.0,
                "typical_arrival_window": "05:00 PM",
            },
            "Ravi": {
                "role": "Close Friend",
                "relationship": "friend",
                "trust_score": 0.88,
                "visit_count": 18,
                "last_seen": time.time() - 259200.0,
                "typical_arrival_window": "07:00 PM (Fridays)",
            },
        }

    def record_visit(self, person_name: str, relationship_type: str = "visitor") -> Dict[str, Any]:
        """Record a visit event and update relationship graph edge metadata."""
        now = time.time()
        person = self.graph.get(person_name, {
            "role": person_name,
            "relationship": relationship_type,
            "trust_score": 0.60,
            "visit_count": 0,
            "typical_arrival_window": "unknown",
        })

        person["visit_count"] += 1
        person["last_seen"] = now
        self.graph[person_name] = person

        self.bus.publish(Event(
            event_type="RelationshipVisitRecorded",
            payload={"name": person_name, "relationship": person["relationship"], "visit_count": person["visit_count"]},
            source="social.relationship_graph"
        ))

        return person

    def get_relationship(self, person_name: str) -> Dict[str, Any]:
        """Fetch relationship metadata for a person."""
        return self.graph.get(person_name, {"relationship": "unknown", "trust_score": 0.50})
