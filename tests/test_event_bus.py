import unittest
import time
from pathlib import Path
from events.contracts import Event, EventTypes
from events.event_bus import EventBus
from events.event_logger import EventLogger
from kernel.logger import init_logging

class TestEventBus(unittest.TestCase):
    def setUp(self):
        init_logging("logs")
        self.bus = EventBus()

    def test_publish_subscribe(self):
        received = []
        def handler(evt: Event):
            received.append(evt)

        self.bus.subscribe(EventTypes.PERSON_DETECTED, handler)
        evt = Event(event_type=EventTypes.PERSON_DETECTED, payload={"name": "Dad"}, source="test")
        self.bus.publish(evt)

        self.assertEqual(len(received), 1)
        self.assertEqual(received[0].payload["name"], "Dad")

    def test_wildcard_subscribe(self):
        received = []
        def handler(evt: Event):
            received.append(evt)

        self.bus.subscribe("*", handler)
        self.bus.publish(Event(event_type=EventTypes.MOTION_DETECTED, source="test"))
        self.bus.publish(Event(event_type=EventTypes.EMOTION_CHANGED, source="test"))

        self.assertEqual(len(received), 2)

    def test_event_logger(self):
        event_logger = EventLogger(self.bus)
        event_logger.attach()
        
        self.bus.publish(Event(event_type=EventTypes.STATE_CHANGED, payload={"state": "Idle"}, source="test"))
        event_logger.detach()

        events_log = Path("logs/events.log")
        self.assertTrue(events_log.exists())

if __name__ == "__main__":
    unittest.main()
