"""
Speech-to-Text (STT) Interface.
Provides lightweight speech recognition interface.
"""

from typing import Dict, Any, Optional

class SpeechToTextEngine:
    def __init__(self, provider: str = "mock"):
        self.provider = provider

    def transcribe(self, audio_chunk: bytes) -> str:
        # Interface adapter for local STT / Whisper.cpp / Vosk
        return "Pixie what's the weather"
