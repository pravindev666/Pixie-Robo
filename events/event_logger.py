"""
Event logger subscriber.
Automatically logs all published events to logs/events.log.
"""

from events.contracts import Event
from events.event_bus import EventBus
from kernel.logger import get_logger

class EventLogger:
    def __init__(self, bus: EventBus):
        self.bus = bus
        self.logger = get_logger("events")
        self._attached = False

    def attach(self) -> None:
        if not self._attached:
            self.bus.subscribe("*", self._on_event)
            self._attached = True
            self.logger.info("EventLogger attached to EventBus.")

    def detach(self) -> None:
        if self._attached:
            self.bus.unsubscribe("*", self._on_event)
            self._attached = False
            self.logger.info("EventLogger detached from EventBus.")

    def _on_event(self, event: Event) -> None:
        self.logger.info(f"[{event.source}] {event.event_type} - Payload: {event.payload}")
