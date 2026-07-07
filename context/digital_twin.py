"""
Home Digital Twin & Spatial Object Persistence Engine.
Tracks room objects (Desk, Chair, Door, Window, Monitor, Cup, Bottle, Phone, Backpack, Fan, Light, Curtains).

Attributes per object:
- location (x, y, z room zone)
- last_seen (timestamp)
- owner (person)
- confidence (0.0 - 1.0)
- movement_history (log of position shifts)
"""

import time
from typing import Dict, Any, List, Optional
from events.contracts import Event
from events.event_bus import default_bus, EventBus

class RoomDigitalTwin:
    """
    Maintains a spatial digital twin model of all objects in Pixie's room world.
    """

    DEFAULT_OBJECTS = [
        "desk", "chair", "door", "window", "monitor",
        "cup", "water_bottle", "phone", "backpack", "fan", "blinds"
    ]

    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.objects: Dict[str, Dict[str, Any]] = {}

        now = time.time()
        for obj in self.DEFAULT_OBJECTS:
            self.objects[obj] = {
                "name": obj,
                "location": "primary_zone",
                "last_seen": now,
                "owner": "Pravin",
                "confidence": 0.95,
                "present": True,
                "movement_history": [{"location": "primary_zone", "timestamp": now}],
            }

    def update_object_state(self, obj_name: str, location: str, present: bool = True) -> Dict[str, Any]:
        """Update spatial state of a digital twin object."""
        now = time.time()
        obj = self.objects.get(obj_name, {
            "name": obj_name,
            "owner": "Pravin",
            "confidence": 0.80,
            "movement_history": [],
        })

        obj["location"] = location
        obj["last_seen"] = now
        obj["present"] = present
        obj["movement_history"].append({"location": location, "timestamp": now})
        if len(obj["movement_history"]) > 20:
            obj["movement_history"].pop(0)

        self.objects[obj_name] = obj

        self.bus.publish(Event(
            event_type="DigitalTwinObjectUpdated",
            payload={"object": obj_name, "location": location, "present": present},
            source="context.digital_twin"
        ))

        return obj

    def check_missing_objects(self) -> List[str]:
        """Check for key personal items missing for > 24 hours (e.g. backpack, phone)."""
        now = time.time()
        missing = []
        for name, data in self.objects.items():
            if not data.get("present", True) or (now - data["last_seen"] > 86400.0):
                missing.append(name)
        return missing
