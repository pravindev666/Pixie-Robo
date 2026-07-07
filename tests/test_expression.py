import unittest
from events.event_bus import EventBus
from expression.sound_effects import SoundEffectsEngine
from expression.voice_manager import VoiceManager
from expression.animation_contracts import get_expression_contract
from expression.expression_engine import ExpressionEngine

class TestExpression(unittest.TestCase):
    def setUp(self):
        self.bus = EventBus()
        self.engine = ExpressionEngine(self.bus)

    def test_animation_contract(self):
        c = get_expression_contract("curious")
        self.assertEqual(c["head_tilt"], 0.25)
        self.assertEqual(c["pupil_dilation"], 0.75)

    def test_phrase_formatting(self):
        vm = VoiceManager(self.bus)
        f = vm.format_phrase("Good morning.")
        self.assertEqual(f, "...Good morning.")

    def test_expression_delivery(self):
        res = self.engine.express("happy", "Good day.")
        self.assertEqual(res["emotion"], "happy")
        self.assertEqual(res["sound"], "soft_chime")
        self.assertEqual(res["speech"], "...Good day.")

    def test_expression_mixer(self):
        res = self.engine.express_blend({"relaxed": 0.7, "curious": 0.3})
        self.assertEqual(res["emotion"], "relaxed")
        self.assertIn("contract", res)
        # Verify blended head_tilt (0.7*0.0 + 0.3*0.25 = 0.075)
        self.assertAlmostEqual(res["contract"]["head_tilt"], 0.075, places=2)

if __name__ == "__main__":
    unittest.main()
