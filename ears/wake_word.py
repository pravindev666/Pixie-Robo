"""
Wake Word Engine.
Detects trigger phrases ("Hey Pixie", "Pixie", "Hello Pixie").
"""

from typing import Optional

class WakeWordEngine:
    WAKE_WORDS = ["hey pixie", "pixie", "hello pixie"]

    @classmethod
    def detect(cls, text: str) -> Optional[str]:
        lower_text = text.lower().strip()
        for word in cls.WAKE_WORDS:
            if word in lower_text:
                return word
        return None
