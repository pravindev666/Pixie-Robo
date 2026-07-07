import unittest
import time
from events.event_bus import EventBus
from perception.face_tracker import FaceTracker
from perception.face_state import FaceState

class TestFaceTracker(unittest.TestCase):
    def setUp(self):
        self.bus = EventBus()
        self.tracker = FaceTracker(self.bus)

    def test_face_detection_and_movement(self):
        # Initial face detection
        f1 = self.tracker.update_face(norm_x=0.1, norm_y=0.1)
        self.assertEqual(f1.center_x, 0.1)
        self.assertTrue(f1.is_eye_contact)

        # Move face outside central zone
        f2 = self.tracker.update_face(norm_x=0.6, norm_y=-0.3)
        self.assertEqual(f2.center_x, 0.6)
        self.assertFalse(f2.is_eye_contact)

    def test_face_lost(self):
        self.tracker.update_face(norm_x=0.0, norm_y=0.0)
        self.assertIsNotNone(self.tracker.current_face)

        # Simulate delay > 1.5s
        self.tracker.last_seen_time = time.time() - 2.0
        lost = self.tracker.check_face_lost()
        self.assertTrue(lost)
        self.assertIsNone(self.tracker.current_face)

if __name__ == "__main__":
    unittest.main()
