import os
import unittest
from database.db import DatabaseManager
from database.schema import init_db
from database.repositories import PeopleRepository
from events.event_bus import EventBus
from learning.adaptation_engine import AdaptationEngine
from learning.confidence_engine import ConfidenceEngine
from learning.learning_engine import LearningEngine

class TestLearning(unittest.TestCase):
    def setUp(self):
        self.db_path = "database/test_learning_pixie.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        self.db = DatabaseManager(self.db_path)
        init_db(self.db)
        self.bus = EventBus()

    def tearDown(self):
        self.db.close()
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_confidence_escalation(self):
        c1 = ConfidenceEngine.calculate_confidence(visit_count=1, feature_match_score=0.7)
        c2 = ConfidenceEngine.calculate_confidence(visit_count=15, feature_match_score=0.85)
        self.assertGreater(c2, c1)

        label = ConfidenceEngine.get_relationship_label("Dad", "father", 0.92)
        self.assertIn("Dad", label)

    def test_adaptive_greeting_learning(self):
        adaptation = AdaptationEngine(self.bus)
        g1 = adaptation.resolve_greeting("Dad", "father", confidence=0.55)
        self.assertEqual(g1, "...Hello there.")

        g2 = adaptation.resolve_greeting("Dad", "father", confidence=0.92)
        self.assertEqual(g2, "...Welcome back, Dad.")

    def test_learning_engine_process_visit(self):
        repo = PeopleRepository(self.db)
        pid = repo.add_person("Dad", relationship="father")
        
        engine = LearningEngine(self.db, self.bus)
        res = engine.process_person_visit(pid, feature_match_score=0.90)
        
        self.assertEqual(res["name"], "Dad")
        self.assertGreaterEqual(res["confidence"], 0.90)
        self.assertIn("Dad", res["greeting"])

if __name__ == "__main__":
    unittest.main()
