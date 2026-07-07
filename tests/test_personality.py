import unittest
from events.event_bus import EventBus
from personality.personality_engine import PersonalityEngine

class TestPersonality(unittest.TestCase):
    def setUp(self):
        self.bus = EventBus()
        self.engine = PersonalityEngine(self.bus)

    def test_initial_state(self):
        self.assertEqual(self.engine.qualitative_state, "relaxed")

    def test_state_transition(self):
        self.engine.sleepiness = 85.0
        state = self.engine.tick("night")
        self.assertEqual(state["state"], "sleepy")

if __name__ == "__main__":
    unittest.main()
