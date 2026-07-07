"""
"Should I Stay Silent?" Philosophy & Silent Communication Engine.
Implements the core companion philosophy: Instead of asking "Should I interrupt?", Pixie asks "Should I stay silent?".

When the user is frustrated, deeply focused, or watching media, Pixie NEVER speaks out loud.
It communicates entirely through silent physical gestures:
- Subtle ear twitches
- Gentle winks
- Attentive gaze shifts
- Soft breathing animations
"""

import time
from typing import Dict, Any, Optional
from events.contracts import Event
from events.event_bus import default_bus, EventBus

class SilencePhilosophyEngine:
    """
    Evaluates if Pixie should stay silent and translates companion presence into silent physical gestures.
    Now includes a closed-loop Override Tracker.
    """

    def __init__(self, bus: EventBus = default_bus, engine: Any = None):
        self.bus = bus
        self.engine = engine
        
        # Subscribe to confirmation/override events
        self.bus.subscribe("WakeWordDetected", self._on_override_event)
        self.bus.subscribe("GestureDetected", self._on_override_event)
        self.bus.subscribe("UtteranceSpoken", self._on_override_event)

    def evaluate_silence(
        self,
        suppressed_action_type: str = "GENERIC_NUDGE",
        suppressed_importance: float = 0.5,
        user_frustrated: bool = False,
        user_in_flow: Optional[bool] = None,
        is_media_playing: Optional[bool] = None,
        is_dnd_active: Optional[bool] = None
    ) -> Dict[str, Any]:
        """
        Primary decision: Should Pixie stay silent?
        Returns True if silence is preferred, along with recommended silent body gesture.
        Auto-resolves conditions from the engine if available.
        """
        if self.engine:
            # 1. Resolve DND active
            if is_dnd_active is None and hasattr(self.engine, 'environment_guardian'):
                is_dnd_active = self.engine.environment_guardian.is_focus_mode

            # 2. Resolve user in flow (e.g. continuous focus minutes > 30 minutes)
            if user_in_flow is None and hasattr(self.engine, 'coder_guardian'):
                focus_min = (time.time() - self.engine.coder_guardian.continuous_focus_start) / 60.0
                user_in_flow = focus_min > 30.0

            # 3. Resolve media playing (talking/noise in background but no direct eye contact)
            if is_media_playing is None and hasattr(self.engine, 'environment_guardian'):
                has_eye_contact = self.engine.environment_guardian.face_eye_contact
                noise_level = self.engine.world_model.state.get("ambient_noise_level", "quiet")
                is_media_playing = (noise_level == "talking" and not has_eye_contact)

        # Fallback defaults if not resolved
        if is_dnd_active is None: is_dnd_active = False
        if user_in_flow is None: user_in_flow = False
        if is_media_playing is None: is_media_playing = False

        # Determine reason
        reason = None
        if user_frustrated:
            reason = "FRUSTRATION_QUIET"
            gesture = "concerned_ear_twitch_soft"
        elif user_in_flow or is_dnd_active:
            reason = "FLOW_STATE"
            gesture = "attentive_head_tilt"
        elif is_media_playing:
            reason = "TV_GAZE_GATED"
            gesture = "relaxed_eye_blink"
        else:
            gesture = None

        should_stay_silent = reason is not None

        if should_stay_silent:
            if gesture:
                self.bus.publish(Event(
                    event_type="SilentPresenceExpressed",
                    payload={"gesture": gesture, "reason": "Silence Philosophy Active"},
                    source="behavior.silence_philosophy"
                ))
            
            # Write to Silence Ledger
            if self.engine and hasattr(self.engine, "db_writer"):
                now = time.time()
                sql = """
                INSERT INTO silence_ledger
                (suppression_reason, suppressed_action_type, suppressed_importance, created_at, status)
                VALUES (?, ?, ?, ?, 'OPEN')
                """
                self.engine.db_writer.enqueue(sql, (reason, suppressed_action_type, suppressed_importance, now))

        return {
            "should_stay_silent": should_stay_silent,
            "silent_gesture": gesture,
            "speech_allowed": not should_stay_silent,
        }

    def _on_override_event(self, event: Event) -> None:
        """Matches user manual actions to recent suppressions to detect overrides."""
        if not self.engine or not hasattr(self.engine, "db_writer"):
            return
            
        now = time.time()
        
        # Determine which suppression reasons this event could override
        target_reasons = []
        if event.event_type == "WakeWordDetected":
            # Proves they were talking to Pixie, not the TV
            target_reasons = ["TV_GAZE_GATED", "FLOW_STATE", "PROTOCOL_DEEP_WORK"]
        elif event.event_type == "GestureDetected":
            # Proves they wanted the nudge
            target_reasons = ["FLOW_STATE", "PROTOCOL_DEEP_WORK"]
        elif event.event_type == "UtteranceSpoken":
            target_reasons = ["TV_GAZE_GATED"]
            
        if not target_reasons:
            return
            
        reasons_placeholder = ','.join('?' * len(target_reasons))
        sql = f"""
        UPDATE silence_ledger
        SET status = 'OVERRIDDEN', resolved_at = ?
        WHERE id = (
            SELECT id FROM silence_ledger
            WHERE status = 'OPEN' 
            AND suppression_reason IN ({reasons_placeholder})
            AND (? - created_at) <= window_seconds
            ORDER BY id DESC LIMIT 1
        )
        """
        
        params = [now] + target_reasons + [now]
        self.engine.db_writer.enqueue(sql, tuple(params))
