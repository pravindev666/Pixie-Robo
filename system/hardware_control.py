"""
Hardware Control System — Direct Integration with Linux Kernel for Dedicated Appliances.
Handles physical screen blanking (burn-in protection) and Wi-Fi configuration.
"""
import json
import subprocess
from typing import Dict, Any

from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus

class HardwareControl:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self._screen_active = True

    def start(self):
        """Start the hardware controller and subscribe to events."""
        self.bus.subscribe("QrCodeConfigEvent", self._handle_qr_config)
        self.bus.subscribe(EventTypes.PERSON_LEFT, self._handle_absence)
        self.bus.subscribe("RoomSleeping", self._handle_absence)
        self.bus.subscribe(EventTypes.PERSON_DETECTED, self._handle_presence)
        self.bus.subscribe(EventTypes.MOTION_DETECTED, self._handle_presence)
        print("[Pixie.HardwareControl] Started.")

    def _handle_qr_config(self, event: Event) -> None:
        """Parse QR code JSON and execute Wi-Fi connection."""
        data_str = event.payload.get("data", "")
        try:
            config = json.loads(data_str)
            ssid = config.get("wifi_ssid")
            password = config.get("wifi_pass")
            if ssid and password:
                print(f"[Pixie.HardwareControl] Connecting to Wi-Fi SSID: {ssid}")
                subprocess.run(
                    ["nmcli", "dev", "wifi", "connect", ssid, "password", password],
                    check=False
                )
        except json.JSONDecodeError:
            pass

    def _handle_absence(self, event: Event) -> None:
        """Turn off the screen to prevent burn-in when room is empty or sleeping."""
        if self._screen_active:
            print("[Pixie.HardwareControl] Room empty/sleeping. Blanking screen to save power.")
            # Depending on the hardware, xset or xbacklight is used
            subprocess.run(["xset", "dpms", "force", "off"], check=False)
            self._screen_active = False

    def _handle_presence(self, event: Event) -> None:
        """Instantly wake the screen when motion or a person is detected."""
        if not self._screen_active:
            print("[Pixie.HardwareControl] Presence detected. Waking screen.")
            subprocess.run(["xset", "dpms", "force", "on"], check=False)
            self._screen_active = True
