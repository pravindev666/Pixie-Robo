# PetOS — API Documentation

The backend runs a small FastAPI + WebSocket server, used primarily by
the **Android companion app** (phone-side bridge) and optionally for
local debugging tools. This is NOT exposed to the internet — bind to
`0.0.0.0` only on your local network, and treat it as trusted-LAN-only
unless you add auth.

Base URL (example): `http://<tablet-ip>:8420`

---

## REST Endpoints

### `GET /status`
Returns current high-level state. Cheap, poll-friendly.
```json
{
  "context": "AT_DESK",
  "mood": "happy",
  "energy": 72,
  "attention": 55,
  "uptime_seconds": 40213
}
```

### `POST /event/phone`
Phone companion app pushes phone-side signals here.
```json
{
  "battery_percent": 63,
  "screen_on": true,
  "screen_on_duration_minutes": 42,
  "notification_count": 3,
  "bluetooth_rssi": -52
}
```
Triggers `PhoneStateUpdated` on the internal event bus, which
`context_engine.py` folds into the next `ContextObject`.

### `POST /command`
Generic command injection (used by phone app buttons, e.g. "ring pet",
"mute for 1 hour").
```json
{ "command": "mute", "duration_minutes": 60 }
```
Supported commands: `mute`, `unmute`, `greet_now`, `sleep_now`, `wake_now`.

### `POST /person/introduce`
Register a new person (triggered after "This is my dad" voice intent,
or manually from a settings screen).
```json
{ "name": "Dad", "relationship": "dad", "preferred_greeting": "Hey Dad!" }
```
Returns the created `person_id`. Face embedding is captured separately
via the vision pipeline, not sent over this endpoint.

### `GET /memory/recent`
Returns last N episodic memory entries — useful for a "what have you
noticed lately" debug/settings screen.
Query params: `?limit=20`

---

## WebSocket: `/ws/events`

Real-time stream of internal events, primarily for the debug/dev screen
and optionally for the phone app to show a live mirror of PetOS's mood.

Message shape (all events follow this envelope):
```json
{
  "type": "ActionRequested",
  "payload": { "action": "speak", "text": "Good morning." },
  "timestamp": 1750000000
}
```

Event types you can expect on this stream:
- `ContextUpdated`
- `MoodChanged`
- `ActionRequested`
- `HabitDetected`
- `PersonRecognized`

The phone app and any debug UI should treat unknown event types as
ignorable rather than erroring — this keeps the wire format
forward-compatible as new engines are added.

---

## Internal Event Bus (not HTTP — in-process pub/sub)

This is the contract every backend module and plugin follows. It's
documented here because plugins need to know the event vocabulary even
though it's not a network API.

| Event | Published by | Subscribed by |
|---|---|---|
| `ContextUpdated` | `context_engine.py` | personality, habit, relationship, behavior engines |
| `MoodChanged` | `personality_engine.py` | behavior_engine, frontend (for ambient color), websocket bridge |
| `ActionRequested` | `behavior_engine.py` | frontend/eyes, voice, websocket bridge |
| `PersonRecognized` | `vision/face_recognition.py` | relationship_engine, behavior_engine |
| `HabitDetected` | `habit_engine.py` | scheduler (to register a new predictive reminder) |
| `PhoneStateUpdated` | FastAPI `/event/phone` handler | context_engine |
| `PluginError` | any plugin wrapper | logging, settings UI (shows disabled plugins) |

Plugins subscribe via `event_bus.subscribe(event_type, callback)` and
publish via `event_bus.publish(event_type, payload)` — see
`docs/plugin_sdk.md` for the full plugin contract.
