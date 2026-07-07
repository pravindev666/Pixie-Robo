import unittest
from events.event_bus import EventBus
from ears.vad import VoiceActivityDetector
from ears.wake_word import WakeWordEngine
from ears.speaker_recognition import SpeakerRecognition
from ears.command_parser import CommandParser
from skills.news.news_skill import NewsSkill
from scheduler.routine_scheduler import RoutineScheduler

class TestHearingAndScheduler(unittest.TestCase):
    def setUp(self):
        self.bus = EventBus()

    def test_vad_and_wake_word(self):
        vad = VoiceActivityDetector()
        self.assertTrue(vad.is_speech(0.08))
        self.assertFalse(vad.is_speech(0.01))

        ww = WakeWordEngine.detect("Hey Pixie what time is it")
        self.assertEqual(ww, "hey pixie")

    def test_speaker_recognition(self):
        sr = SpeakerRecognition()
        v_dad = [0.2] * 64
        sr.store_speaker_embedding(person_id=1, voice_vector=v_dad)

        pid = sr.identify_speaker([0.205] * 64)
        self.assertEqual(pid, 1)

    def test_command_parser(self):
        cmd = CommandParser.parse_intent("Pixie what's the weather")
        self.assertEqual(cmd["intent"], "WEATHER")
        self.assertEqual(cmd["event_type"], "WeatherRequested")

    def test_news_skill(self):
        ns = NewsSkill()
        summary = ns.get_news_summary()
        self.assertIn("headlines", summary)

    def test_routine_scheduler(self):
        rs = RoutineScheduler(self.bus)
        res = rs.check_schedule("08:00")
        self.assertIsNotNone(res)
        self.assertEqual(res["routine"], "Dad_arrival_expected")

if __name__ == "__main__":
    unittest.main()
