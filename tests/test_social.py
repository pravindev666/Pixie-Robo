import unittest
from events.event_bus import EventBus
from social.presence import PresenceMeter
from social.attention import AttentionEngine

class TestSocial(unittest.TestCase):
    def setUp(self):
        self.bus = EventBus()
        self.presence = PresenceMeter(self.bus)
        self.attention = AttentionEngine(self.bus)

    def test_presence_transitions(self):
        # Default state
        p1 = self.presence.update(is_typing=False, is_system_idle=False, mouse_active=True)
        self.assertEqual(p1, "user_active")

        # Typing burst
        p2 = self.presence.update(is_typing=True, is_system_idle=False, mouse_active=True)
        self.assertEqual(p2, "focused_work")

    def test_attention_prioritization(self):
        a1 = self.attention.evaluate("focused_work", is_typing=True, cursor_pos={"x": 0.5, "y": 0.5}, mouse_active=True)
        self.assertEqual(a1["attention"], "focused_work")

        a2 = self.attention.evaluate("user_active", is_typing=False, cursor_pos={"x": 0.8, "y": -0.2}, mouse_active=True)
        self.assertEqual(a2["attention"], "cursor")
        self.assertEqual(a2["target"]["x"], 0.8)

if __name__ == "__main__":
    unittest.main()
