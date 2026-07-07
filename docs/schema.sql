-- PetOS Database Schema (SQLite)
-- File: database/pet.db
-- All timestamps are stored as INTEGER unix epoch seconds (UTC).

PRAGMA foreign_keys = ON;

-- ============================================================
-- PERSONALITY STATE (single row, current values — history goes
-- to personality_history for trend analysis / debugging)
-- ============================================================
CREATE TABLE IF NOT EXISTS personality_state (
    id              INTEGER PRIMARY KEY CHECK (id = 1),  -- singleton row
    mood            REAL NOT NULL DEFAULT 60,
    energy          REAL NOT NULL DEFAULT 70,
    curiosity       REAL NOT NULL DEFAULT 60,
    trust           REAL NOT NULL DEFAULT 50,
    sleepiness      REAL NOT NULL DEFAULT 20,
    happiness       REAL NOT NULL DEFAULT 60,
    attention       REAL NOT NULL DEFAULT 50,
    friendliness    REAL NOT NULL DEFAULT 65,
    updated_at      INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS personality_history (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    mood            REAL, energy REAL, curiosity REAL, trust REAL,
    sleepiness      REAL, happiness REAL, attention REAL, friendliness REAL,
    recorded_at     INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_personality_history_time
    ON personality_history(recorded_at);

-- ============================================================
-- RELATIONSHIP ENGINE
-- ============================================================
CREATE TABLE IF NOT EXISTS people (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    name                    TEXT NOT NULL,
    relationship            TEXT,             -- 'owner','dad','mom','friend','guest'
    preferred_greeting      TEXT,
    face_embedding          BLOB,             -- stored locally only, never synced
    recognition_confidence  REAL DEFAULT 0,
    visit_count             INTEGER DEFAULT 0,
    last_seen_at            INTEGER,
    created_at              INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS visit_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    person_id   INTEGER NOT NULL REFERENCES people(id) ON DELETE CASCADE,
    mood_during TEXT,
    started_at  INTEGER NOT NULL,
    ended_at    INTEGER
);
CREATE INDEX IF NOT EXISTS idx_visit_log_person ON visit_log(person_id);

-- ============================================================
-- MEMORY: SEMANTIC (facts) + EPISODIC (events)
-- ============================================================
CREATE TABLE IF NOT EXISTS semantic_memory (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    subject     TEXT NOT NULL,      -- e.g. 'dad', 'owner'
    fact        TEXT NOT NULL,      -- e.g. 'likes tea'
    confidence  REAL DEFAULT 1.0,
    source      TEXT,               -- 'user_stated' | 'inferred'
    created_at  INTEGER NOT NULL,
    UNIQUE(subject, fact)
);

CREATE TABLE IF NOT EXISTS episodic_memory (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    summary     TEXT NOT NULL,          -- 'Dad visited, discussed buying a chair'
    person_id   INTEGER REFERENCES people(id),
    mood_at_time TEXT,
    occurred_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_episodic_time ON episodic_memory(occurred_at);

-- ============================================================
-- HABIT ENGINE
-- ============================================================
CREATE TABLE IF NOT EXISTS habits (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    habit_type          TEXT NOT NULL,   -- 'water','sleep','wake','break'
    typical_time        TEXT,            -- e.g. '09:00', or interval-based
    interval_minutes    INTEGER,         -- for recurring interval habits
    confidence          REAL DEFAULT 0.5,
    sample_count        INTEGER DEFAULT 0,
    last_occurred_at    INTEGER,
    updated_at          INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS reminder_log (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    habit_id        INTEGER REFERENCES habits(id),
    sent_at         INTEGER NOT NULL,
    was_dismissed   INTEGER DEFAULT 0,   -- boolean 0/1
    was_acted_on    INTEGER DEFAULT 0
);

-- ============================================================
-- SETTINGS (key-value; app-wide config that isn't in config.yaml)
-- ============================================================
CREATE TABLE IF NOT EXISTS settings (
    key         TEXT PRIMARY KEY,
    value       TEXT NOT NULL,
    updated_at  INTEGER NOT NULL
);

-- ============================================================
-- PLUGIN REGISTRY (for the plugin SDK — tracks enabled/disabled state)
-- ============================================================
CREATE TABLE IF NOT EXISTS plugins (
    name        TEXT PRIMARY KEY,
    enabled     INTEGER DEFAULT 1,
    version     TEXT,
    last_error  TEXT,
    updated_at  INTEGER NOT NULL
);
