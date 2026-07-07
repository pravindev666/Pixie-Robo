import unittest
import os
from pathlib import Path
from database.db import DatabaseManager
from database.schema import init_db
from database.repositories import PeopleRepository, MemoryRepository, SettingsRepository, PluginsRepository

class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.db_path = "database/test_pixie.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        self.db = DatabaseManager(self.db_path)
        init_db(self.db)

    def tearDown(self):
        self.db.close()
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_people_repository(self):
        repo = PeopleRepository(self.db)
        pid = repo.add_person("Dad", relationship="father", preferred_greeting="Welcome home Dad")
        self.assertIsNotNone(pid)
        
        person = repo.get_person(pid)
        self.assertEqual(person["name"], "Dad")
        self.assertEqual(person["relationship"], "father")

        repo.record_visit(pid)
        person_updated = repo.get_person(pid)
        self.assertEqual(person_updated["visit_count"], 1)

    def test_memory_repository(self):
        repo = MemoryRepository(self.db)
        mid = repo.store_memory("semantic", "Dad", "Likes green tea", 0.9)
        self.assertIsNotNone(mid)

        memories = repo.list_memories("semantic")
        self.assertEqual(len(memories), 1)
        self.assertEqual(memories[0]["content"], "Likes green tea")

    def test_settings_repository(self):
        repo = SettingsRepository(self.db)
        repo.set("theme", "classic")
        val = repo.get("theme")
        self.assertEqual(val, "classic")

    def test_plugins_repository(self):
        repo = PluginsRepository(self.db)
        repo.set_status("weather", True, "1.0.0")
        self.assertTrue(repo.is_enabled("weather"))

if __name__ == "__main__":
    unittest.main()
