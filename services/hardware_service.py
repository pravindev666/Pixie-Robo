"""
Hardware Sensor Service Interface.
Manages physical camera, microphone, and speaker audio streams for hardware devices (LT777).
"""

from typing import Dict, Any, Optional

class HardwareService:
    def __init__(self, camera_id: int = 0, audio_device_id: int = 0):
        self.camera_id = camera_id
        self.audio_device_id = audio_device_id
        self.is_camera_active = False
        self.is_mic_active = False

    def initialize_sensors(self) -> Dict[str, Any]:
        self.is_camera_active = True
        self.is_mic_active = True
        return {
            "status": "online",
            "camera": f"/dev/video{self.camera_id}",
            "mic": f"hw:{self.audio_device_id},0",
        }

    def get_sensor_status(self) -> Dict[str, Any]:
        return {
            "camera_active": self.is_camera_active,
            "mic_active": self.is_mic_active,
        }
