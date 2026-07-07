"""
Thread-safe, in-process Publish/Subscribe EventBus.
Supports synchronous and asynchronous event callbacks, wildcards, and automatic logging.
"""

import asyncio
import inspect
import threading
from typing import Any, Callable, Dict, List, Set
from events.contracts import Event

EventCallback = Callable[[Event], None]

class EventBus:
    def __init__(self):
        self._subscribers: Dict[str, List[EventCallback]] = {}
        self._wildcard_subscribers: List[EventCallback] = []
        self._lock = threading.RLock()

    def subscribe(self, event_type: str, callback: EventCallback) -> None:
        with self._lock:
            if event_type == "*":
                if callback not in self._wildcard_subscribers:
                    self._wildcard_subscribers.append(callback)
            else:
                if event_type not in self._subscribers:
                    self._subscribers[event_type] = []
                if callback not in self._subscribers[event_type]:
                    self._subscribers[event_type].append(callback)

    def unsubscribe(self, event_type: str, callback: EventCallback) -> None:
        with self._lock:
            if event_type == "*":
                if callback in self._wildcard_subscribers:
                    self._wildcard_subscribers.remove(callback)
            elif event_type in self._subscribers:
                if callback in self._subscribers[event_type]:
                    self._subscribers[event_type].remove(callback)

    def publish(self, event: Event) -> None:
        with self._lock:
            callbacks: Set[EventCallback] = set(self._wildcard_subscribers)
            if event.event_type in self._subscribers:
                callbacks.update(self._subscribers[event.event_type])

        for cb in callbacks:
            try:
                if inspect.iscoroutinefunction(cb):
                    try:
                        loop = asyncio.get_running_loop()
                        loop.create_task(cb(event))
                    except RuntimeError:
                        asyncio.run(cb(event))
                else:
                    cb(event)
            except Exception as e:
                print(f"[EventBus] Error in callback {cb} for {event.event_type}: {e}")

# Global Default EventBus Instance
default_bus = EventBus()
