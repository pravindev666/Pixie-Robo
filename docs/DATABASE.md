# Pixie-Robo Database Schema & Repository Manual

Database file: `database/pixie.db` (SQLite 3).

## Core 6-Table Schema

### 1. `people`
Tracks recognized individuals, relationship roles, and visit stats.
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `name` TEXT NOT NULL
- `relationship` TEXT (e.g., 'owner', 'dad', 'friend', 'guest')
- `preferred_greeting` TEXT
- `visit_count` INTEGER DEFAULT 0
- `last_seen_at` REAL
- `created_at` REAL NOT NULL

### 2. `events`
Log of key domain events for episodic timeline generation.
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `event_type` TEXT NOT NULL
- `payload_json` TEXT
- `occurred_at` REAL NOT NULL

### 3. `memories`
Semantic facts and recalled contextual memory items.
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `category` TEXT NOT NULL ('episodic', 'semantic', 'habit', 'preference')
- `subject` TEXT NOT NULL
- `content` TEXT NOT NULL
- `importance` REAL DEFAULT 0.5
- `created_at` REAL NOT NULL

### 4. `settings`
Persistent key-value system settings.
- `key` TEXT PRIMARY KEY
- `value` TEXT NOT NULL
- `updated_at` REAL NOT NULL

### 5. `relationships`
Detailed relationship metrics per person.
- `person_id` INTEGER PRIMARY KEY REFERENCES people(id) ON DELETE CASCADE
- `trust_score` REAL DEFAULT 50.0
- `familiarity` REAL DEFAULT 0.0
- `updated_at` REAL NOT NULL

### 6. `plugins`
Plugin registration and enabled state.
- `name` TEXT PRIMARY KEY
- `enabled` INTEGER DEFAULT 1
- `version` TEXT
- `updated_at` REAL NOT NULL

---

## Repository Access Pattern

Modules must never execute raw `sqlite3` SQL statements directly. All persistence is routed through repository classes in `database/repositories.py`:
- `PeopleRepository`
- `MemoryRepository`
- `SettingsRepository`
- `PluginsRepository`
