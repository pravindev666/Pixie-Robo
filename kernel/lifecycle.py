"""
Kernel Lifecycle Coordinator.
Manages system startup, component registration, dependency injection, ticker loop, and graceful shutdown.
"""

import time
import threading
from typing import Callable, List, Optional
from events.event_bus import default_bus, EventBus
from events.contracts import Event, EventTypes
from kernel.config import SystemConfig
from kernel.logger import get_logger, init_logging
from database.db import DatabaseManager
from database.schema import init_db

class LifecycleManager:
    def __init__(self, config_path: str = "config.yaml"):
        self.config = SystemConfig(config_path)
        self.logger_sys = init_logging(self.config.log_dir)
        self.logger = get_logger("kernel")
        
        self.event_bus: EventBus = default_bus
        self.db_manager = DatabaseManager(self.config.db_path)
        
        self.is_running = False
        self._tick_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._on_tick_callbacks: List[Callable[[], None]] = []

    def boot(self) -> None:
        self.logger.info(f"Booting {self.config.system_name} v{self.config.get('system.version')}...")
        
        # Initialize SQLite database schema
        init_db(self.db_manager)
        self.logger.info(f"Database initialized at {self.config.db_path}.")

        # Mark system running
        self.is_running = True
        self._stop_event.clear()
        
        # Start main ticker thread
        self._tick_thread = threading.Thread(target=self._run_ticker, daemon=True, name="KernelTicker")
        self._tick_thread.start()
        
        self.logger.info(f"{self.config.system_name} Kernel boot complete.")

    def register_tick_callback(self, callback: Callable[[], None]) -> None:
        self._on_tick_callbacks.append(callback)

    def _run_ticker(self) -> None:
        interval_sec = self.config.tick_interval_ms / 1000.0
        while not self._stop_event.is_set():
            start_time = time.time()
            
            # Emit tick event
            self.event_bus.publish(Event(event_type=EventTypes.TICK, source="kernel.lifecycle"))
            
            # Run registered tick callbacks
            for cb in self._on_tick_callbacks:
                try:
                    cb()
                except Exception as e:
                    self.logger.error(f"Error in tick callback {cb}: {e}")

            elapsed = time.time() - start_time
            sleep_dur = max(0.001, interval_sec - elapsed)
            time.sleep(sleep_dur)

    def shutdown(self) -> None:
        self.logger.info(f"Shutting down {self.config.system_name}...")
        self.is_running = False
        self._stop_event.set()
        
        if self._tick_thread and self._tick_thread.is_alive():
            self._tick_thread.join(timeout=1.0)
            
        self.db_manager.close()
        self.logger.info("Kernel shutdown cleanly.")
