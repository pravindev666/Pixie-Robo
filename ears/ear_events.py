"""
Audio Perception Domain Events.
Defines domain event contracts for audio & hearing perception.
"""

class EarEvents:
    WAKE_WORD_DETECTED = "WakeWordDetected"
    SPEECH_RECOGNIZED = "SpeechRecognized"
    COMMAND_PARSED = "CommandParsed"
    SPEAKER_IDENTIFIED = "SpeakerIdentified"
