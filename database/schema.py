"""
Consolidated 6-Table SQLite Database Schema for Pixie-Robo OS.
"""

from database.db import DatabaseManager

CREATE_TABLES_SQL = """
PRAGMA foreign_keys = ON;

-- 1. People & Recognition
CREATE TABLE IF NOT EXISTS people (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    name                    TEXT NOT NULL,
    relationship            TEXT DEFAULT 'guest',
    preferred_greeting      TEXT,
    visit_count             INTEGER DEFAULT 0,
    last_seen_at            REAL,
    created_at              REAL NOT NULL
);

-- 2. Events Log
CREATE TABLE IF NOT EXISTS events (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type  TEXT NOT NULL,
    payload_json TEXT,
    occurred_at REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_events_occurred ON events(occurred_at);

-- 3. Cognitive Memories
CREATE TABLE IF NOT EXISTS memories (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    category    TEXT NOT NULL,
    subject     TEXT NOT NULL,
    content     TEXT NOT NULL,
    importance  REAL DEFAULT 0.5,
    created_at  REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_memories_category ON memories(category);

-- 4. Persistent Key-Value Settings
CREATE TABLE IF NOT EXISTS settings (
    key         TEXT PRIMARY KEY,
    value       TEXT NOT NULL,
    updated_at  REAL NOT NULL
);

-- 5. Relationships Meta
CREATE TABLE IF NOT EXISTS relationships (
    person_id   INTEGER PRIMARY KEY REFERENCES people(id) ON DELETE CASCADE,
    trust_score REAL DEFAULT 50.0,
    familiarity REAL DEFAULT 0.0,
    updated_at  REAL NOT NULL
);

-- 6. Plugin Registry
CREATE TABLE IF NOT EXISTS plugins (
    name        TEXT PRIMARY KEY,
    enabled     INTEGER DEFAULT 1,
    version     TEXT DEFAULT '1.0.0',
    updated_at  REAL NOT NULL
);

-- 7. Prediction Ledger (Feedback Loop)
CREATE TABLE IF NOT EXISTS prediction_ledger (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prediction_type TEXT NOT NULL,
    predicted_time REAL NOT NULL,
    confidence_score REAL DEFAULT 0.85,
    actual_event_time REAL,
    delta_minutes REAL,
    status TEXT NOT NULL DEFAULT 'OPEN',   -- OPEN | CLOSED | EXPIRED
    created_at REAL NOT NULL
);

-- 8. Silence Ledger (Feedback Loop)
CREATE TABLE IF NOT EXISTS silence_ledger (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    suppression_reason TEXT NOT NULL,      -- FLOW_STATE | TV_GAZE_GATED | FRUSTRATION_QUIET
    suppressed_action_type TEXT NOT NULL,  -- e.g. HYDRATION_NUDGE, POSTURE_NUDGE, RESPONSE
    suppressed_importance REAL NOT NULL,
    window_seconds INTEGER NOT NULL DEFAULT 300,
    status TEXT NOT NULL DEFAULT 'OPEN',   -- OPEN | OVERRIDDEN | CONFIRMED_CORRECT | NOT_APPLICABLE
    created_at REAL NOT NULL,
    resolved_at REAL
);

-- 9. Digest History
CREATE TABLE IF NOT EXISTS digest_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    generated_at REAL NOT NULL,
    summary_text TEXT NOT NULL,
    prediction_accuracy REAL,
    override_rate REAL,
    reminder_acceptance REAL,
    sleep_debt_nights INTEGER
);
"""

def init_db(db_manager: DatabaseManager) -> None:
    conn = db_manager.get_connection()
    with conn:
        conn.executescript(CREATE_TABLES_SQL)
