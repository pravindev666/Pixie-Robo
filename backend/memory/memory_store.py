"""
Single-writer SQLite access layer. All other modules go through here for reads/writes — never open sqlite3.connect() elsewhere (see ARCHITECTURE.md Threading Model).

This is a scaffold stub — the interface/docstring below defines the
contract this module should fulfill. Implement incrementally per
docs/ROADMAP.md; keep this module's public functions/classes stable
so other modules (which import from here) don't break as you fill it in.
"""
