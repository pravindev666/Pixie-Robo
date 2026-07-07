import unittest
from behavior.state_machine import BehaviorStateMachine
from events.event_bus import EventBus

class TestBehavior(unittest.TestCase):
    def setUp(self):
        self.bus = EventBus()
        self.sm = BehaviorStateMachine(self.bus)

    def test_boot_waking_sequence(self):
        b1 = self.sm.update("relaxed", "day")
        self.assertEqual(b1, "Waking")

    def test_sleep_transition(self):
        self.sm.update("relaxed", "day") # boot
        b2 = self.sm.update("sleepy", "night")
        self.assertEqual(b2, "Sleeping")

if __name__ == "__main__":
    unittest.main()
