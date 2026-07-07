# PetOS — Plugin SDK

Every capability beyond the core engines (weather, news, spotify,
focus mode, etc.) is a plugin. This keeps `backend/core/` small and
stable while everything else can be added, disabled, or broken without
taking down the whole system.

## 1. Minimal plugin contract

```python
# backend/plugins/example_plugin.py

class Plugin:
    name = "example_plugin"
    version = "0.1"

    def __init__(self, event_bus, memory_store):
        self.bus = event_bus
        self.memory = memory_store

    def start(self):
        """Called once at boot. Subscribe to events here."""
        self.bus.subscribe("ContextUpdated", self.on_context)

    def on_context(self, payload):
        """Your logic. Publish events, never call other modules directly."""
        if payload.get("state") == "AT_DESK":
            self.bus.publish("ActionRequested", {
                "action": "speak",
                "text": "Hello again."
            })

    def stop(self):
        """Called on shutdown or if the plugin is disabled at runtime."""
        pass
```

## 2. Rules plugins must follow

1. **Never block the event loop.** Any I/O (HTTP calls, file reads) must
   be async or run in a worker thread — a plugin calling a slow weather
   API synchronously will freeze eye animation.
2. **Never import from another plugin.** Plugins communicate only
   through the event bus. This is what lets one plugin crash without
   taking down others.
3. **Catch your own exceptions.** The plugin loader wraps `start()` and
   event callbacks in a try/except that logs to `plugins` table
   (`last_error` column) and disables the plugin after repeated failures
   — but plugins should still handle expected failure modes internally
   (e.g. no internet → skip silently, don't throw).
4. **Declare what you need at startup**, don't assume — e.g. check for
   an API key in `config.yaml` and disable yourself gracefully if it's
   missing, rather than crashing.
5. **Respect quiet hours and mute state.** Read current state via
   `state_manager.py` before publishing a `speak` action — don't rely on
   the frontend to filter this for you.

## 3. Registering a plugin

Add an entry to `config.yaml`:
```yaml
plugins:
  enabled:
    - weather
    - news
    - drink_water
    - stretch
```
The plugin loader (in `main.py`) scans `backend/automation/` and
`backend/skills/` for matching module names, instantiates `Plugin`, and
calls `start()`. Disabling a plugin is just removing it from this list
— no code changes needed.

## 4. Event vocabulary reference

See `docs/API.md` → "Internal Event Bus" table for the full list of
events you can subscribe to or publish. If your plugin needs a new event
type not in that table, add it to the table as part of your PR/change —
treat it as the single source of truth for the event contract.

## 5. Future AI plugin (abstract interface)

Per the design principle "personality before intelligence," any future
LLM integration (Hermes, OpenAI-compatible API, or a tiny local model)
must be implemented as a plugin behind this interface, never wired
directly into `behavior_engine.py`:

```python
class AIProvider:
    def generate_response(self, context: dict, prompt: str) -> str:
        raise NotImplementedError

class RuleBasedProvider(AIProvider):
    """Current default — no external calls, pure rules."""
    ...

class HermesProvider(AIProvider):
    """Future — calls your existing Hermes/OpenRouter stack."""
    ...
```
`behavior_engine.py` should only ever call `AIProvider.generate_response()`
through this interface, so swapping providers requires zero UI or
behavior-engine changes — exactly the "no UI changes" requirement from
the original spec.
