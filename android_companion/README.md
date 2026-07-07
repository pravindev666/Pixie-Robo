# Android Companion Bridge Specification

## Communication Protocol
- **Transport**: WiFi WebSockets (`ws://<pixie-ip>:8420/ws/events`) or Bluetooth SPP fallback.
- **Data Format**: Lightweight JSON packets.

### Incoming Packet Specs
1. `status_update`: `{"type": "status_update", "battery": 88, "charging": true}`
2. `notification`: `{"type": "notification", "app": "WhatsApp", "title": "New message from Dad"}`
3. `find_phone`: `{"type": "find_phone"}`
