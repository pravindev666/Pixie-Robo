"""
Offline Voice Service — Vosk-Based Speech-to-Text.
Captures audio from the system microphone, transcribes offline using Vosk,
detects wake words, parses commands, and publishes events to the bus.

Designed for LT777 Atom CPU: uses a small 50MB English model, runs in its own thread.
No internet required.
"""

import json
import os
import sys
import threading
import time
from typing import Dict, Any, Optional

from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus
from ears.command_parser import CommandParser
from ears.wake_word import WakeWordEngine

# Vosk and PyAudio are optional — gracefully degrade if not installed
try:
    from vosk import Model, KaldiRecognizer
    VOSK_AVAILABLE = True
except ImportError:
    VOSK_AVAILABLE = False

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False


class VoiceService:
    """
    Offline voice capture and transcription service.
    Runs in a background thread, publishes events when speech is detected.
    """

    def __init__(
        self,
        bus: EventBus = default_bus,
        model_path: str = "models/vosk-small-en",
        sample_rate: int = 16000,
    ):
        self.bus = bus
        self.model_path = model_path
        self.sample_rate = sample_rate
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._model = None
        self._recognizer = None
        self._last_command_time = 0.0
        self._command_cooldown = 3.0  # seconds between commands to prevent spam

    def start(self) -> bool:
        """Start the voice service in a background thread. Returns False if deps missing."""
        if not VOSK_AVAILABLE:
            print("[Pixie.Voice] Vosk not installed. Voice disabled. Install with: pip install vosk")
            return False

        if not PYAUDIO_AVAILABLE:
            print("[Pixie.Voice] PyAudio not installed. Voice disabled. Install with: pip install pyaudio")
            return False

        if not os.path.isdir(self.model_path):
            print(f"[Pixie.Voice] Vosk model not found at '{self.model_path}'. Voice disabled.")
            print("  Download: https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip")
            return False

        try:
            print("[Pixie.Voice] Loading Vosk model (this may take a moment)...")
            self._model = Model(self.model_path)
            self._recognizer = KaldiRecognizer(self._model, self.sample_rate)
            self._recognizer.SetWords(True)
            print("[Pixie.Voice] Vosk model loaded. Starting mic listener...")
        except Exception as e:
            print(f"[Pixie.Voice] Failed to load Vosk model: {e}")
            return False

        self._running = True
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()
        print("[Pixie.Voice] Offline voice listener ONLINE.")
        return True

    def stop(self) -> None:
        """Stop the voice service."""
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=3.0)
        print("[Pixie.Voice] Voice service stopped.")

    def _listen_loop(self) -> None:
        """Main audio capture and transcription loop running in background thread."""
        try:
            pa = pyaudio.PyAudio()
            stream = pa.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=4096,
            )
            stream.start_stream()
        except Exception as e:
            print(f"[Pixie.Voice] Failed to open microphone: {e}")
            self._running = False
            return

        print("[Pixie.Voice] Microphone open. Listening for 'Hey Pixie'...")

        while self._running:
            try:
                data = stream.read(4096, exception_on_overflow=False)

                if self._recognizer.AcceptWaveform(data):
                    result = json.loads(self._recognizer.Result())
                    text = result.get("text", "").strip()

                    if text:
                        self._process_utterance(text)
                else:
                    # Partial result — could be used for real-time feedback
                    partial = json.loads(self._recognizer.PartialResult())
                    partial_text = partial.get("partial", "").strip()
                    # Only log substantial partials
                    if len(partial_text) > 10:
                        pass  # Could emit "listening" state here

            except Exception as e:
                print(f"[Pixie.Voice] Audio processing error: {e}")
                time.sleep(0.1)

        # Cleanup
        try:
            stream.stop_stream()
            stream.close()
            pa.terminate()
        except Exception:
            pass

    def _process_utterance(self, text: str) -> None:
        """Process a fully transcribed utterance."""
        now = time.time()

        # Wake word gate — only process commands addressed to Pixie
        wake_word = WakeWordEngine.detect(text)
        if not wake_word:
            return  # Not talking to Pixie, ignore (filters TV audio, etc.)

        # Cooldown to prevent rapid-fire command spam
        if now - self._last_command_time < self._command_cooldown:
            return
        self._last_command_time = now

        print(f"[Pixie.Voice] Wake word detected! Utterance: '{text}'")

        # Contextual Wake-Word Rejection (Jarvis Expansion)
        # If user is actively on a phone call or talking to another human, quietly drop the wake word
        if hasattr(self, "engine") and hasattr(self.engine, "environment_guardian"):
            if getattr(self.engine.environment_guardian, "is_on_phone_or_conversing", False):
                print("[Pixie.Voice] Wake word contextually rejected (user on phone or conversing).")
                return

        # Publish wake word event
        self.bus.publish(Event(
            event_type=EventTypes.WAKE_WORD_DETECTED,
            payload={"text": text, "wake_word": wake_word},
            source="ears.voice_service"
        ))

        # Parse intent and route command
        # Strip the wake word prefix for cleaner parsing
        command_text = text.lower()
        for ww in WakeWordEngine.WAKE_WORDS:
            command_text = command_text.replace(ww, "").strip()

        intent = CommandParser.parse_intent(command_text)

        # Publish the parsed command
        self.bus.publish(Event(
            event_type="CommandParsed",
            payload={
                "text": text,
                "command_text": command_text,
                "intent": intent,
            },
            source="ears.voice_service"
        ))
