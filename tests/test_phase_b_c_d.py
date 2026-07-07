import unittest
from events.contracts import Event
from events.event_bus import EventBus
from skills.skill_manager import SkillManager
from skills.weather.weather_skill import WeatherSkill
from skills.clock.clock_skill import ClockSkill
from skills.timer.timer_skill import TimerSkill
from skills.music.music_skill import MusicSkill
from skills.system.system_skill import SystemSkill
from phone.bridge.phone_bridge import PhoneBridge
from services.hardware_service import HardwareService

class TestPhaseBCD(unittest.TestCase):
    def setUp(self):
        self.bus = EventBus()

    def test_skills_ecosystem(self):
        sm = SkillManager(self.bus)
        sm.register_skill(WeatherSkill())
        sm.register_skill(ClockSkill())
        sm.register_skill(TimerSkill())
        sm.register_skill(MusicSkill())
        sm.register_skill(SystemSkill())

        skills = sm.list_skills()
        self.assertEqual(len(skills), 5)

        res = sm.dispatch_event(Event(event_type="WeatherRequested", payload={}))
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["skill"], "weather")

    def test_phone_bridge(self):
        pb = PhoneBridge(self.bus)
        res = pb.process_incoming_packet({"type": "status_update", "battery": 88, "charging": True})
        self.assertEqual(res["status"], "ok")
        self.assertTrue(pb.phone_connected)
        self.assertEqual(pb.battery_level, 88)

    def test_hardware_service(self):
        hw = HardwareService(camera_id=0, audio_device_id=0)
        res = hw.initialize_sensors()
        self.assertEqual(res["status"], "online")
        self.assertTrue(hw.is_camera_active)

if __name__ == "__main__":
    unittest.main()
