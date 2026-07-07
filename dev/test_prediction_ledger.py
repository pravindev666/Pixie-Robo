import sys
import os
import time
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from database.db import DatabaseManager
from database.db_writer import DBWriter
from database.schema import init_db
from events.event_bus import EventBus
from events.contracts import Event
from services.predictive_engine import PredictiveEngine

def test_prediction_ledger():
    db_path = "database/test_pixie.db"
    if os.path.exists(db_path):
        os.remove(db_path)
        
    db = DatabaseManager(db_path)
    init_db(db)
    db_writer = DBWriter(db_path)
    bus = EventBus()
    
    engine = PredictiveEngine(db_writer, bus)
    
    print(f"Initial avg_focus_span_minutes: {engine.avg_focus_span_minutes}")
    
    # 1. Trigger first prediction (pretend we have coded 43 mins)
    engine.evaluate_predictive_nudge(current_focus_minutes=43.0)
    
    if engine._active_prediction_time is not None:
        print("First prediction generated!")
    else:
        print("FAILED to generate first prediction")
        
    # 2. Try to trigger a second prediction (should be guarded)
    engine.evaluate_predictive_nudge(current_focus_minutes=44.0)
    
    # 3. Simulate PersonLeft 12 minutes later
    # To do this correctly, we modify the active_prediction_time to be in the past
    # so we get a measurable delta.
    engine._active_prediction_time = time.time() - 300 # 5 minutes ago
    engine._active_prediction_confidence = 0.90
    
    print("Firing PersonLeft...")
    bus.publish(Event(event_type="PersonLeft", payload={}, source="test"))
    
    # Wait for DB writer to flush
    time.sleep(1)
    
    print(f"New avg_focus_span_minutes: {engine.avg_focus_span_minutes}")
    
    conn = db.get_connection()
    cursor = conn.execute("SELECT * FROM prediction_ledger")
    rows = cursor.fetchall()
    
    print(f"Total ledger rows: {len(rows)}")
    for row in rows:
        print(dict(row))
        
    db_writer.stop()
    db.close()
    
if __name__ == "__main__":
    test_prediction_ledger()
