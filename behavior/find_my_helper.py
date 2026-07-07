"""
Find My Helper — Acoustic assistant for locating phones or the appliance itself.
"""
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus

class FindMyHelper:
    """
    Subscribes to FindPhoneRequested and responds loudly so the user can locate 
    their device/room acoustically.
    """
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.bus.subscribe("FindPhoneRequested", self._on_find_phone)
        print("[Pixie.FindMyHelper] Started.")

    def _on_find_phone(self, event: Event) -> None:
        print("[Pixie.FindMyHelper] Acoustic location request received. Responding.")
        # We use a loud distinctive phrase. 
        # Alternatively, we could trigger a specific webhook if an Android app was paired.
        self.bus.publish(Event(
            event_type=EventTypes.ACTION_REQUESTED if hasattr(EventTypes, 'ACTION_REQUESTED') else "ActionRequested",
            payload={
                "speech": "I am right here listening! Follow my voice to find your phone.",
                "animation": "look_around"
            },
            source="behavior.find_my_helper"
        ))
