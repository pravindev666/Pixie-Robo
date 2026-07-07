"""
Desktop Perception Adapter.
Interfaces with system input signals (mouse coordinates, typing status, idle status).
Fallback simulation / API provider for cross-platform support.
"""

import time
from typing import Dict, Any

class DesktopPerception:
    def __init__(self):
        self.last_mouse_x = 0.0
        self.last_mouse_y = 0.0
        self.last_input_time = time.time()
        self.is_typing_active = False

    def poll(self) -> Dict[str, Any]:
        """
        Polls current mouse and keyboard context.
        Returns normalized coordinates (-1.0 to 1.0) and activity flags.
        """
        now = time.time()
        # Returns current state (mockable / extensible via native OS hooks)
        return {
            "cursor_pos": {"x": self.last_mouse_x, "y": self.last_mouse_y},
            "is_typing": self.is_typing_active,
            "is_system_idle": (now - self.last_input_time > 60),
            "mouse_active": (now - self.last_input_time < 2),
            "timestamp": now,
        }

    def simulate_mouse_move(self, norm_x: float, norm_y: float) -> None:
        self.last_mouse_x = max(-1.0, min(1.0, norm_x))
        self.last_mouse_y = max(-1.0, min(1.0, norm_y))
        self.last_input_time = time.time()

    def simulate_typing(self, active: bool = True) -> None:
        self.is_typing_active = active
        if active:
            self.last_input_time = time.time()
