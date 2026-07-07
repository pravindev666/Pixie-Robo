"""
Voice Activity Detection (VAD).
Detects speech presence from audio stream energy without heavy ML models.
"""

from typing import Dict, Any

class VoiceActivityDetector:
    def __init__(self, energy_threshold: float = 0.05):
        self.energy_threshold = energy_threshold

    def is_speech(self, audio_chunk_energy: float) -> bool:
        return audio_chunk_energy >= self.energy_threshold
