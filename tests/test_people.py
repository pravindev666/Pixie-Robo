import os
import unittest
from database.db import DatabaseManager
from database.schema import init_db
from people.face_database import FaceDatabase
from people.greetings import GreetingsGenerator
from people.relationship_manager import RelationshipSubsystem

class TestPeopleSubsystem(unittest.TestCase):
    def setUp(self):
        self.db_path = "database/test_people_pixie.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        self.db = DatabaseManager(self.db_path)
        init_db(self.db)
        self.manager = RelationshipSubsystem(self.db)

    def tearDown(self):
        self.db.close()
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_face_database_matching(self):
        fdb = FaceDatabase()
        vec_dad = [0.1] * 128
        fdb.store_embedding(person_id=1, embedding=vec_dad)

        res = fdb.match_face([0.105] * 128)
        self.assertIsNotNone(res)
        pid, score = res
        self.assertEqual(pid, 1)
        self.assertGreaterEqual(score, 0.95)

    def test_greetings_generator(self):
        g_dad = GreetingsGenerator.generate("Dad", "father", confidence=0.92)
        self.assertEqual(g_dad, "...Welcome back, Dad.")

        g_unknown = GreetingsGenerator.generate("Visitor", "guest", confidence=0.45)
        self.assertEqual(g_unknown, "...Hello there.")

    def test_relationship_manager_registration(self):
        p = self.manager.register_person("Dad", "father")
        self.assertEqual(p.name, "Dad")

        self.manager.face_db.store_embedding(p.person_id, [0.5] * 128)
        match = self.manager.identify_face([0.5] * 128)
        self.assertIsNotNone(match)
        self.assertEqual(match["name"], "Dad")
        self.assertEqual(match["greeting"], "...Welcome back, Dad.")

if __name__ == "__main__":
    unittest.main()
