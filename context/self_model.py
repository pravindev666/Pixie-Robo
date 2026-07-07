"""
Self-Model & Meta-Cognition Engine (Self-Aware Companion Architecture).
Pixie maintains an Internal World (Self-Inventory, System Health, Provenance Metadata, Meta-Cognition)
alongside its External World (Room, Light, People, Sound).

Features:
- Meta-Cognition Layer: Confidence tracking, SelfDoubt events, Explainability trace.
- Telemetry as Feeling: Expresses hardware status as physical feelings ("My eyes feel foggy today").
- Provenance Archive: Answers Where, When, Why, What related to for every stored artifact.
"""

import os
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from events.contracts import Event
from events.event_bus import default_bus, EventBus

class SelfModel:
    """
    Internal Self-Model representing Pixie's self-awareness, meta-cognition, and memory inventory.
    """

    def __init__(self, boot_timestamp: float = time.time(), bus: EventBus = default_bus):
        self.bus = bus
        self.boot_timestamp = boot_timestamp

        # Self-Awareness State
        self.state: Dict[str, Any] = {
            "identity": {
                "name": "Pixie",
                "role": "Ambient Embodied Companion",
                "version": "4.0.0",
                "boot_time": boot_timestamp,
                "age_days": 1,
            },
            "body": {
                "hardware": "Micromax LT777",
                "os": "Xubuntu 20.04 LTS",
                "camera_status": "healthy",
                "mic_status": "healthy",
                "wifi_status": "connected",
                "battery": "charging",
                "feeling": "clear-headed", # e.g. "clear-headed", "eyes feel foggy", "feeling slow"
            },
            "meta_cognition": {
                "last_confidence": 1.0,
                "uncertainty_count": 0,
                "last_self_doubt_reason": None,
            },
            "memory_inventory": {
                "people_count": 0,
                "memories_count": 0,
                "episodes_count": 0,
                "timeline_events_count": 0,
                "photos_captured": 0,
            },
            "provenance_archive": [], # Provenance records
        }

        # Subscribe to domain events
        self.bus.subscribe("*", self._on_event)

    def _on_event(self, event: Event) -> None:
        t = event.event_type
        p = event.payload

        if t == "FaceCaptured":
            self.state["memory_inventory"]["photos_captured"] += 1
            self.record_provenance(
                artifact_type="photo",
                source="perception.camera",
                why="Friend Registration",
                related_to=p.get("name", "Unknown"),
            )

        elif t == "MemoryStored":
            self.state["memory_inventory"]["memories_count"] += 1
            self.record_provenance(
                artifact_type="memory",
                source="voice.command",
                why="User Memory Request",
                related_to=p.get("subject", "owner"),
            )

        elif t == "RelationshipUpdated":
            conf = p.get("confidence", 1.0)
            self.record_confidence("face_match", conf, p.get("name", "Unknown"))

        # Update age in days
        elapsed = time.time() - self.boot_timestamp
        self.state["identity"]["age_days"] = max(1, int(elapsed / 86400.0) + 1)

    def record_confidence(self, context: str, confidence: float, target: str = "") -> None:
        """
        Meta-cognition tracking: If confidence falls below 0.70, publish SelfDoubt event.
        """
        self.state["meta_cognition"]["last_confidence"] = round(confidence, 2)

        if confidence < 0.70:
            self.state["meta_cognition"]["uncertainty_count"] += 1
            reason = f"Uncertain about {context} ({target}) — confidence only {int(confidence*100)}%"
            self.state["meta_cognition"]["last_self_doubt_reason"] = reason

            self.bus.publish(Event(
                event_type="SelfDoubtOccurred",
                payload={"context": context, "confidence": confidence, "reason": reason},
                source="context.self_model"
            ))

    def record_provenance(
        self,
        artifact_type: str,
        source: str,
        why: str,
        related_to: str = "general",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Record provenance metadata answering: Where, When, Why, What related to."""
        now = time.time()
        record = {
            "artifact_type": artifact_type,
            "source": source,
            "created_at": now,
            "time_str": datetime.now().strftime("%I:%M %p"),
            "why": why,
            "related_to": related_to,
            "metadata": metadata or {},
        }
        self.state["provenance_archive"].append(record)
        if len(self.state["provenance_archive"]) > 100:
            self.state["provenance_archive"].pop(0)

        return record

    def get_explainability_trace(self, event_type: str = "last_action") -> str:
        """Explain in plain language why a decision was made using the Provenance chain."""
        if not self.state["provenance_archive"]:
            return "...I took that action based on your room activity and routine schedule."

        latest = self.state["provenance_archive"][-1]
        return f"...I did that because of {latest['why']} (related to {latest['related_to']}) at {latest['time_str']}."

    def get_summary(self) -> Dict[str, Any]:
        """Return snapshot of Self-Model."""
        return self.state.copy()
