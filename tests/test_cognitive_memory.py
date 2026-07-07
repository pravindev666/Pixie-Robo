import os
import unittest
import time
from database.db import DatabaseManager
from database.schema import init_db
from events.contracts import Event, EventTypes
from memory.working.working_memory import WorkingMemory
from memory.episodic.episodic_memory import EpisodicMemory
from memory.semantic.semantic_memory import SemanticMemory
from memory.habits.habit_memory import HabitMemory
from memory.preferences.preference_memory import PreferenceMemory

class TestCognitiveMemory(unittest.TestCase):
    def setUp(self):
        self.db_path = "database/test_cognitive_pixie.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        self.db = DatabaseManager(self.db_path)
        init_db(self.db)

    def tearDown(self):
        self.db.close()
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_working_memory_buffer(self):
        wm = WorkingMemory(time_window_sec=60.0)
        wm.add_event(Event(event_type=EventTypes.MOTION_DETECTED, payload={"delta": 0.3}))
        wm.add_event(Event(event_type=EventTypes.STATE_CHANGED, payload={"state": "relaxed"}))

        recent = wm.get_recent_events(limit=5)
        self.assertEqual(len(recent), 2)
        self.assertEqual(recent[0]["event_type"], EventTypes.MOTION_DETECTED)

    def test_episodic_memory(self):
        em = EpisodicMemory(self.db)
        eid = em.log_episode("Dad", "Dad visited at 09:21, stayed 18 minutes", importance=0.8)
        self.assertIsNotNone(eid)

        episodes = em.list_episodes()
        self.assertEqual(len(episodes), 1)
        self.assertIn("Dad visited", episodes[0]["content"])

    def test_semantic_memory(self):
        sm = SemanticMemory(self.db)
        sm.store_fact("Dad", "Likes green tea")
        sm.store_fact("Pravin", "Usually works in morning")

        facts = sm.get_facts_for_subject("Dad")
        self.assertEqual(len(facts), 1)
        self.assertEqual(facts[0]["content"], "Likes green tea")

    def test_habit_memory(self):
        hm = HabitMemory(self.db)
        hm.record_habit("water_reminder", "10:30")
        habits = hm.list_habits()
        self.assertEqual(len(habits), 1)
        self.assertIn("10:30", habits[0]["content"])

    def test_preference_memory(self):
        pm = PreferenceMemory(self.db)
        pm.set_preference("greeting_style", "warm")
        prefs = pm.get_preferences()
        self.assertEqual(len(prefs), 1)
        self.assertIn("warm", prefs[0]["content"])

if __name__ == "__main__":
    unittest.main()
