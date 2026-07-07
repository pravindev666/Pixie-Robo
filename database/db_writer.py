"""
Single-Threaded Asynchronous SQLite DB Writer.
Guarantees zero 'database is locked' SQLite concurrency errors by processing all DB writes
sequentially through a thread-safe Queue on a single dedicated background thread.
"""

import queue
import sqlite3
import threading
import time
from typing import Tuple, Any

class DBWriter:
    """
    Thread-safe asynchronous writer queue for SQLite database.
    """

    def __init__(self, db_path: str = "database/pixie.db"):
        self.db_path = db_path
        self._queue: queue.Queue = queue.Queue()
        self._running = True

        # Start dedicated single writer background thread
        self._writer_thread = threading.Thread(target=self._writer_loop, daemon=True)
        self._writer_thread.start()

    def enqueue(self, sql: str, params: Tuple[Any, ...] = ()) -> None:
        """Enqueue an SQL write operation."""
        self._queue.put((sql, params))

    def _writer_loop(self) -> None:
        """Single thread processing all DB writes sequentially."""
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.execute("PRAGMA journal_mode = WAL;")
        cursor = conn.cursor()

        while self._running:
            try:
                item = self._queue.get(timeout=1.0)
                if item is None:
                    break

                sql, params = item
                cursor.execute(sql, params)
                conn.commit()
                self._queue.task_done()

            except queue.Empty:
                continue
            except Exception as e:
                print(f"[DBWriter] Error executing query: {e}")

        conn.close()

    def stop(self) -> None:
        self._running = False
        self._queue.put(None)
