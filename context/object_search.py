"""
Object Search & Spatial Memory Query Engine (`context/object_search.py`).
Answers practical everyday questions:
- "Where did I leave my keys?"
- "When did I last see my backpack?"
- "Where is my water bottle?"
off the Room Digital Twin & Provenance records!
"""

import time
from datetime import datetime
from typing import Dict, Any, Optional
from context.digital_twin import RoomDigitalTwin

class ObjectSearchEngine:
    """
    Queries spatial object history from Room Digital Twin to locate misplaced personal items.
    """

    def __init__(self, digital_twin: RoomDigitalTwin):
        self.digital_twin = digital_twin

    def locate_object(self, object_name: str) -> Dict[str, Any]:
        """
        Query last known location and timestamp of an object.
        """
        target = object_name.lower().replace("my ", "").strip()
        obj_data = self.digital_twin.objects.get(target)

        if not obj_data:
            # Fallback search matching substrings
            for key, val in self.digital_twin.objects.items():
                if target in key or key in target:
                    obj_data = val
                    break

        if not obj_data:
            return {
                "found": False,
                "speech": f"...I haven't seen your {target} in the room recently.",
            }

        last_seen_sec = time.time() - obj_data["last_seen"]
        mins_ago = int(last_seen_sec / 60.0)
        time_str = datetime.fromtimestamp(obj_data["last_seen"]).strftime("%I:%M %p")

        if mins_ago < 5:
            speech = f"...Your {target} is right there at the {obj_data['location'].replace('_', ' ')}."
        elif mins_ago < 60:
            speech = f"...I last saw your {target} at the {obj_data['location'].replace('_', ' ')} about {mins_ago} minutes ago."
        else:
            speech = f"...I last saw your {target} at the {obj_data['location'].replace('_', ' ')} around {time_str}."

        return {
            "found": True,
            "object": target,
            "location": obj_data["location"],
            "last_seen_timestamp": obj_data["last_seen"],
            "speech": speech,
        }
