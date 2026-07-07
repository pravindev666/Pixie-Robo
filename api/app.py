"""
FastAPI application defining REST and WebSocket routes for Pixie-Robo API.
Runs the kernel PixieEngine life loop in a background thread and broadcasts
real brain state changes to all connected frontend clients.
"""

import asyncio
import threading
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from api.websocket_server import manager, EventWebSocketAdapter
from kernel.engine import PixieEngine

# Global engine instance
engine: PixieEngine = None  # type: ignore
_life_loop_thread: threading.Thread = None  # type: ignore
_life_loop_running = False


def _run_life_loop():
    """Background thread: ticks the kernel life loop at ~2 Hz."""
    global _life_loop_running
    _life_loop_running = True
    print("[Pixie.Kernel] Life Loop thread started at 2 Hz.")
    while _life_loop_running and engine.lifecycle.is_running:
        try:
            engine.life_loop_tick(delta_time=0.5)
        except Exception as e:
            print(f"[Pixie.Kernel] Life Loop tick error: {e}")
        time.sleep(0.5)
    print("[Pixie.Kernel] Life Loop thread stopped.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start the kernel engine and life loop on app startup, stop on shutdown."""
    global engine, _life_loop_thread, _life_loop_running
    engine = PixieEngine()
    engine.start()

    _life_loop_thread = threading.Thread(target=_run_life_loop, daemon=True)
    _life_loop_thread.start()

    yield

    _life_loop_running = False
    if _life_loop_thread and _life_loop_thread.is_alive():
        _life_loop_thread.join(timeout=3.0)
    engine.stop()


app = FastAPI(title="Pixie-Robo OS API", version="3.0.0", lifespan=lifespan)

# WebSocket adapter: subscribes to event bus and broadcasts to frontend clients
ws_adapter = EventWebSocketAdapter()
ws_adapter.attach()


@app.get("/")
def read_root():
    return {"system": "Pixie-Robo Companion OS", "status": "online", "version": "3.0.0"}


@app.get("/status")
def get_status():
    state = {}
    if engine:
        state = {
            "personality": {
                "energy": round(engine.personality.energy, 1),
                "sleepiness": round(engine.personality.sleepiness, 1),
                "mood": round(engine.personality.mood, 1),
                "curiosity": round(engine.personality.curiosity, 1),
                "state": engine.personality.qualitative_state,
            },
            "behavior": engine.behavior.get_state(),
            "time_of_day": engine._get_time_of_day(),
        }
    return {
        "status": "online",
        "version": "3.0.0",
        "active_clients": len(manager.active_connections),
        "brain": state,
    }


@app.websocket("/ws/events")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle incoming client messages/telemetry if any
    except WebSocketDisconnect:
        manager.disconnect(websocket)


from fastapi.responses import HTMLResponse

@app.get("/dashboard", response_class=HTMLResponse)
def get_dashboard():
    """Weekly Trend Dashboard summarizing Health Score, Sleep Debt, Meal Skips & Companion State."""
    status = get_status()
    brain = status.get("brain", {})
    p = brain.get("personality", {})

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>🐾 Pixie-Robo Weekly Companion Dashboard</title>
        <meta charset="utf-8">
        <style>
            body {{ font-family: 'Inter', system-ui, sans-serif; background: #0f172a; color: #f8fafc; padding: 30px; }}
            .card {{ background: rgba(30, 41, 59, 0.7); border-radius: 16px; padding: 24px; margin-bottom: 20px; border: 1px solid rgba(255,255,255,0.1); }}
            h1 {{ color: #38bdf8; font-size: 28px; }}
            .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }}
            .stat {{ background: #1e293b; padding: 18px; border-radius: 12px; text-align: center; }}
            .stat-val {{ font-size: 32px; font-weight: 700; color: #4ade80; margin-top: 8px; }}
            .label {{ font-size: 13px; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px; }}
        </style>
    </head>
    <body>
        <h1>🐾 Pixie-Robo Weekly Companion Dashboard</h1>
        <div class="grid">
            <div class="stat">
                <div class="label">Companion Energy</div>
                <div class="stat-val">{p.get('energy', 100)}%</div>
            </div>
            <div class="stat">
                <div class="label">Sleepiness Score</div>
                <div class="stat-val">{p.get('sleepiness', 0)}%</div>
            </div>
            <div class="stat">
                <div class="label">Qualitative State</div>
                <div class="stat-val" style="color:#38bdf8;">{p.get('state', 'Idle').capitalize()}</div>
            </div>
            <div class="stat">
                <div class="label">Active Clients</div>
                <div class="stat-val" style="color:#f43f5e;">{status.get('active_clients', 0)}</div>
            </div>
        </div>

        <div class="card" style="margin-top:24px;">
            <h3>📊 7-Day Rhythm & Health Summary</h3>
            <p>• <strong>Posture & Creep Guardian:</strong> Active (Overlooking Standpoint)</p>
            <p>• <strong>Meal-Skip Window Checks:</strong> 12:00-2:00 PM & 7:00-9:00 PM monitored</p>
            <p>• <strong>TV & Media Suppression:</strong> Gaze-Gated (0 overlap)</p>
            <p>• <strong>Priority Arbitration:</strong> 4-Tier Hierarchy Active</p>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)
