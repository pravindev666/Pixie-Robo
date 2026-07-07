# Pixie-Robo Event Contracts & Bus Vocabulary

All subsystems communicate strictly via `Event` objects published through `events.event_bus.EventBus`.

## Standard Event Envelope

```json
{
  "event_type": "PersonDetected",
  "payload": {
    "person_id": 1,
    "confidence": 0.95,
    "name": "Dad"
  },
  "timestamp": 1750000000.123,
  "source": "perception.vision"
}
```

## Core Vocabulary

| Event | Source | Primary Consumers |
|---|---|---|
| `PersonDetected` | `perception.vision` | `social`, `behavior`, `memory` |
| `PersonLeft` | `perception.vision` | `social`, `context` |
| `WakeWordDetected` | `perception.microphone` | `behavior`, `expression` |
| `MotionDetected` | `perception.vision` | `context`, `behavior` |
| `EmotionChanged` | `personality` | `expression`, `api.websocket` |
| `StateChanged` | `behavior` | `api.websocket`, `expression` |
| `ActionRequested` | `decision` / `action` | `expression`, `api.websocket` |
| `WaterReminder` | `scheduler` / `plugins` | `decision` |
| `MemoryStored` | `memory` | `social`, `api.websocket` |
| `PhoneConnected` | `perception.phone` | `context`, `services` |
