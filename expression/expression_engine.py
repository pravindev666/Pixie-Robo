"""
Expression Engine Service.
Orchestrates multi-channel expression delivery (Speech, Sound Effects, Animation Contracts, Silence).
Supports the "Should I Stay Silent?" philosophy by suppressing speech and triggering silent physical gestures.
"""

from typing import Dict, Any, Optional
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus
from expression.animation_contracts import get_expression_contract
from expression.expression_mixer import ExpressionMixer
from expression.sound_effects import SoundEffectsEngine
from expression.voice_manager import VoiceManager

class ExpressionEngine:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.sound_engine = SoundEffectsEngine(bus)
        self.voice_manager = VoiceManager(bus)
        self.silence_philosophy: Optional[Any] = None

    def express(self, emotion: str, speech_text: Optional[str] = None) -> Dict[str, Any]:
        # Check if we should stay silent
        should_speak = True
        silent_gesture = None
        if self.silence_philosophy:
            silence_res = self.silence_philosophy.evaluate_silence()
            if silence_res.get("should_stay_silent"):
                should_speak = False
                silent_gesture = silence_res.get("silent_gesture")

        contract = get_expression_contract(emotion)
        sound = None
        if should_speak:
            sound = self.sound_engine.get_sound_for_emotion(emotion)
            self.sound_engine.trigger_sound(sound)

        payload: Dict[str, Any] = {
            "action": "express",
            "emotion": emotion,
            "contract": contract,
            "sound": sound,
            "silent_gesture": silent_gesture,
        }

        if speech_text and should_speak:
            spoken = self.voice_manager.format_phrase(speech_text)
            payload["speech"] = spoken
            self.voice_manager.speak(speech_text, emotion=emotion)

        self.bus.publish(Event(
            event_type=EventTypes.ACTION_REQUESTED,
            payload=payload,
            source="expression.engine"
        ))

        return payload

    def express_blend(self, weights: Dict[str, float], speech_text: Optional[str] = None) -> Dict[str, Any]:
        # Check if we should stay silent
        should_speak = True
        silent_gesture = None
        if self.silence_philosophy:
            silence_res = self.silence_philosophy.evaluate_silence()
            if silence_res.get("should_stay_silent"):
                should_speak = False
                silent_gesture = silence_res.get("silent_gesture")

        blended_contract = ExpressionMixer.mix(weights)
        dominant_emotion = max(weights, key=weights.get) if weights else "relaxed"
        sound = None
        if should_speak:
            sound = self.sound_engine.get_sound_for_emotion(dominant_emotion)
            self.sound_engine.trigger_sound(sound)

        payload: Dict[str, Any] = {
            "action": "express",
            "emotion": dominant_emotion,
            "weights": weights,
            "contract": blended_contract,
            "sound": sound,
            "silent_gesture": silent_gesture,
        }

        if speech_text and should_speak:
            spoken = self.voice_manager.format_phrase(speech_text)
            payload["speech"] = spoken
            self.voice_manager.speak(speech_text, emotion=dominant_emotion)

        self.bus.publish(Event(
            event_type=EventTypes.ACTION_REQUESTED,
            payload=payload,
            source="expression.engine"
        ))

        return payload
