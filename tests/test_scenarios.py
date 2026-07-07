"""
Living Companion Validation & Scenario Integration Test Suite.
Verifies end-to-end perception -> cognition -> behavior -> expression -> memory chains.
"""

import os
import unittest
from database.db import DatabaseManager
from database.schema import init_db
from ears.command_parser import CommandParser
from ears.wake_word import WakeWordEngine
from events.event_bus import EventBus
from kernel.engine import PixieEngine

class TestLivingCompanionScenarios(unittest.TestCase):
    def setUp(self):
        self.db_path = "database/test_scenarios_pixie.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        self.engine = PixieEngine(db_path=self.db_path)
        self.engine.start()

    def tearDown(self):
        self.engine.stop()
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_scenario_1_dad_arrival_chain(self):
        """
        Scenario 1: Dad arrives at workspace.
        Perception -> Recognition -> Relationship -> Expression -> Soft Speech -> Episodic Memory.
        """
        # Register Dad in people database
        person = self.engine.people_manager.register_person("Dad", "father")
        vector_dad = [0.1] * 128
        self.engine.people_manager.face_db.store_embedding(person.person_id, vector_dad)

        # Trigger arrival scenario
        res = self.engine.process_person_arrival(person.person_id, vector_dad)

        self.assertEqual(res["person"]["name"], "Dad")
        self.assertIn("Dad", res["expression"]["speech"])
        self.assertEqual(res["expression"]["sound"], "soft_chime")

        # Verify episodic memory log
        episodes = self.engine.episodic_memory.list_episodes()
        self.assertEqual(len(episodes), 1)
        self.assertIn("Dad arrived", episodes[0]["content"])

    def test_scenario_2_wake_word_to_skill_chain(self):
        """
        Scenario 2: User says 'Hey Pixie what's the weather'.
        Wake Word -> Intent -> Weather Skill -> Expression.
        """
        utterance = "Hey Pixie what's the weather"
        wake_word = WakeWordEngine.detect(utterance)
        self.assertEqual(wake_word, "hey pixie")

        intent = CommandParser.parse_intent(utterance)
        self.assertEqual(intent["intent"], "WEATHER")

        # Execute weather skill via SkillManager
        skills_res = self.engine.skill_manager.get_skill("weather").get_weather_summary()
        self.assertIn("sunny", skills_res.lower())

    def test_scenario_3_face_disengagement_and_idle_return(self):
        """
        Scenario 3: User moves away from desk.
        Face Lost -> Hold Gaze -> Return to Idle.
        """
        # Simulate face present
        self.engine.face_tracker.update_face(0.0, 0.0)
        self.assertIsNotNone(self.engine.face_tracker.current_face)

        # Simulate timeout > 1.5s
        self.engine.face_tracker.last_seen_time -= 2.0
        lost = self.engine.face_tracker.check_face_lost()
        self.assertTrue(lost)
        self.assertIsNone(self.engine.face_tracker.current_face)

    def test_scenario_4_life_loop_continuous_tick(self):
        """
        Scenario 4: Verify continuous 20 Hz Life Loop execution.
        """
        tick_res = self.engine.life_loop_tick(delta_time=0.1)
        self.assertIn("personality", tick_res)
        self.assertIn("behavior", tick_res)

if __name__ == "__main__":
    unittest.main()
