"""
Formal Operating System State Machine (`system/os_state_machine.py`).
Governs the top-level OS lifecycle state transitions across all subsystems:

States:
- BOOT: Hardware & database initialization
- SELF_TEST: Cold-boot diagnostic verification
- INITIALIZING: Subsystem registration & event bus wiring
- CALIBRATING: Baseline posture & ambient light calibration
- RUNNING: Continuous active companion life loop
- MAINTENANCE: Nightly SQLite VACUUM & log rotation
- SAFE_MODE: Degraded fallback (health reminders active)
- SHUTDOWN: Graceful teardown
"""

from typing import Dict, Any
from events.contracts import Event
from events.event_bus import default_bus, EventBus

class OSState:
    BOOT = "BOOT"
    SELF_TEST = "SELF_TEST"
    INITIALIZING = "INITIALIZING"
    CALIBRATING = "CALIBRATING"
    RUNNING = "RUNNING"
    MAINTENANCE = "MAINTENANCE"
    SAFE_MODE = "SAFE_MODE"
    SHUTDOWN = "SHUTDOWN"

class OSStateMachine:
    """
    Central Operating System State Machine governing global lifecycle state.
    """

    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.current_state = OSState.BOOT
        self.previous_state = OSState.BOOT

    def transition_to(self, new_state: str, reason: str = "") -> str:
        """Execute formal OS state transition and publish OSStateChanged event."""
        if new_state == self.current_state:
            return self.current_state

        self.previous_state = self.current_state
        self.current_state = new_state

        self.bus.publish(Event(
            event_type="OSStateChanged",
            payload={
                "from_state": self.previous_state,
                "to_state": self.current_state,
                "reason": reason,
            },
            source="system.os_state_machine"
        ))
        
        # 🎙️ Boot Diagnostic Narration (Jarvis Expansion)
        narration = None
        if new_state == OSState.SELF_TEST:
            narration = "Initiating core diagnostics."
        elif new_state == OSState.INITIALIZING:
            narration = "Database integrity verified. Connecting neural subroutines."
        elif new_state == OSState.CALIBRATING:
            narration = "Camera cortex online. Voice model loaded. Calibrating sensors."
        elif new_state == OSState.RUNNING and self.previous_state == OSState.CALIBRATING:
            narration = "Good morning. All systems nominal."
        elif new_state == OSState.SAFE_MODE:
            narration = "Warning. Entering degraded safe mode."
            
        if narration:
            self.bus.publish(Event(
                event_type="ActionRequested",
                payload={"action": "SPEAK", "text": narration},
                source="system.os_state_machine"
            ))

        return self.current_state

    def get_state_summary(self) -> Dict[str, Any]:
        """Return snapshot of OS state machine."""
        return {
            "current_os_state": self.current_state,
            "previous_os_state": self.previous_state,
        }
