import unittest
from events.event_bus import EventBus
from perception.vision import VisionPerception

class TestVision(unittest.TestCase):
    def setUp(self):
        self.bus = EventBus()
        self.vision = VisionPerception(self.bus)

    def test_motion_detection(self):
        # Motion below threshold
        r1 = self.vision.process_frame_delta(0.05)
        self.assertFalse(r1["motion_detected"])
        self.assertFalse(r1["person_present"])

        # Motion above threshold -> PersonEntered
        r2 = self.vision.process_frame_delta(0.25)
        self.assertTrue(r2["motion_detected"])
        self.assertTrue(r2["person_present"])

if __name__ == "__main__":
    unittest.main()
