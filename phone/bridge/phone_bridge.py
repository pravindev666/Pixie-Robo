"""
Android Phone Companion Bridge.
Processes WiFi / Bluetooth JSON packets between Pixie-Robo and Android companion device.
"""

from typing import Dict, Any, Optional
from events.contracts import Event, EventTypes
from events.event_bus import default_bus, EventBus

class PhoneBridge:
    def __init__(self, bus: EventBus = default_bus):
        self.bus = bus
        self.phone_connected = False
        self.battery_level = 100
        self.is_charging = False

    def process_incoming_packet(self, packet: Dict[str, Any]) -> Dict[str, Any]:
        packet_type = packet.get("type", "ping")

        if packet_type == "status_update":
            self.phone_connected = True
            self.battery_level = packet.get("battery", 100)
            self.is_charging = packet.get("charging", False)
            self.bus.publish(Event(
                event_type="PhoneStatusReceived",
                payload={"battery": self.battery_level, "charging": self.is_charging},
                source="phone.bridge"
            ))
            return {"status": "ok", "battery": self.battery_level}

        elif packet_type == "notification":
            app_name = packet.get("app", "Notification")
            title = packet.get("title", "")
            self.bus.publish(Event(
                event_type="PhoneNotificationReceived",
                payload={"app": app_name, "title": title},
                source="phone.bridge"
            ))
            return {"status": "notification_relayed"}

        elif packet_type == "find_phone":
            self.bus.publish(Event(
                event_type="FindPhoneTriggered",
                payload={"ring": True},
                source="phone.bridge"
            ))
            return {"status": "ringing"}

        return {"status": "unknown_packet"}
