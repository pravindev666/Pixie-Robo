"""
Event-Driven WebSocket Server Adapter.
Listens to ALL bus events and broadcasts JSON payloads to connected frontend clients.
Only sends network packets when events actually occur — no polling.
"""

import asyncio
import json
import threading
from typing import Any, Dict, Set
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus
from kernel.logger import get_logger

class ConnectionManager:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self.logger = get_logger("kernel")

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.add(websocket)
        self.logger.info(f"WebSocket client connected. Total clients: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket) -> None:
        self.active_connections.discard(websocket)
        self.logger.info(f"WebSocket client disconnected. Remaining clients: {len(self.active_connections)}")

    async def broadcast(self, message: Dict[str, Any]) -> None:
        if not self.active_connections:
            return
        
        payload_str = json.dumps(message)
        disconnected = set()
        for conn in self.active_connections:
            try:
                await conn.send_text(payload_str)
            except Exception as e:
                disconnected.add(conn)

        for conn in disconnected:
            self.disconnect(conn)

manager = ConnectionManager()

class EventWebSocketAdapter:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.logger = get_logger("kernel")

    def attach(self) -> None:
        # Subscribe to ALL events using wildcard — every brain event reaches the body
        self.bus.subscribe("*", self._on_event)
        self.logger.info("WebSocket adapter subscribed to ALL event broadcasts (wildcard).")

    def _on_event(self, event: Event) -> None:
        packet = event.to_dict()
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(manager.broadcast(packet))
        except RuntimeError:
            # No running loop — create a new one (background thread context)
            try:
                asyncio.run(manager.broadcast(packet))
            except RuntimeError:
                pass  # Silently skip if no event loop is available
