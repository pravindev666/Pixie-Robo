"""
Intruder Sentinel — Detects unexpected people entering the frame behind the primary user.
"""
import time
from events.contracts import Event
from events.event_bus import default_bus, EventBus

class IntruderSentinel:
    """
    Subscribes to MultipleFacesDetected and issues a non-verbal cue so the user 
    is aware someone is behind them (preventing jump scares while coding with headphones).
    """
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.last_alert_time = 0.0
        self.bus.subscribe("MultipleFacesDetected", self._on_multiple_faces)
        print("[Pixie.IntruderSentinel] Started.")

    def _on_multiple_faces(self, event: Event) -> None:
        now = time.time()
        # Cooldown of 5 minutes so it doesn't spam if someone is just hanging out
        if (now - self.last_alert_time) > 300.0:
            self.last_alert_time = now
            print("[Pixie.IntruderSentinel] Multiple faces detected. Alerting user.")
            
            self.bus.publish(Event(
                event_type="ActionRequested",
                payload={
                    "speech": "",  # Non-verbal alert
                    "animation": "ear_twitch_both"
                },
                source="behavior.intruder_sentinel"
            ))
