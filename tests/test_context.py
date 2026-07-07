import unittest
from context.environment import EnvironmentContext
from events.event_bus import EventBus

class TestContext(unittest.TestCase):
    def setUp(self):
        self.bus = EventBus()
        self.env = EnvironmentContext(self.bus)

    def test_environment_calculation(self):
        state = self.env.update()
        self.assertIn("time_of_day", state)
        self.assertIn(state["time_of_day"], ["morning", "day", "evening", "night"])
        self.assertIsInstance(state["is_quiet_hours"], bool)

if __name__ == "__main__":
    unittest.main()
