# PetOS — Android Companion App Architecture

Purpose: a **thin bridge**, not a second app with its own logic. All
intelligence stays in PetOS on the tablet; the phone app just reports
state and forwards a few commands.

## 1. Why a companion app instead of camera-based phone detection
Camera-based "is the user on their phone" detection is unreliable (false
positives from any downward glance) and CPU-expensive on the LT777. A
tiny phone-side app reporting real screen-on-time/notification data is
both cheaper and more accurate — see the earlier design discussion.

## 2. Minimal feature set (v1)
- Report battery percentage (periodic, e.g. every 5 min or on change)
- Report screen-on/off state + running screen-on duration
- Report notification count (not content, for privacy — just a count
  unless the user explicitly opts into notification mirroring)
- Report Bluetooth proximity/RSSI to the tablet (for arrival/departure
  detection as a supplement to camera presence detection)
- Receive commands from PetOS: "ring phone" (find-my-phone style),
  "open app X" (optional, later)

## 3. Tech stack
- Kotlin, minimal Jetpack Compose UI (a single settings/pairing screen
  — the app has no real "home screen" beyond pairing status)
- Foreground service for continuous battery/screen-state reporting
  (required on modern Android to survive background restrictions)
- Communication: HTTP POST to PetOS's `/event/phone` endpoint (see
  `docs/API.md`) over local wifi when on the same network; Bluetooth
  fallback for proximity-only signals when off wifi

## 4. Pairing flow
1. User opens the app, scans a QR code shown on PetOS's screen
   (encodes the tablet's local IP + a pairing token)
2. App stores the tablet's address + token, begins posting to
   `/event/phone` with the token in a header
3. PetOS's FastAPI server validates the token against a value stored in
   the `settings` table — reject unpaired/unknown tokens

## 5. Permissions required
- `BLUETOOTH_CONNECT` / `BLUETOOTH_SCAN` (proximity)
- Battery/screen-state: no special permission beyond foreground service
- Notification access (`BIND_NOTIFICATION_LISTENER_SERVICE`) — **only**
  if the user opts into notification mirroring; keep this off by default
  and clearly explain what it grants, since it's a sensitive permission

## 6. Explicit non-goals for v1
- No chat/conversation UI on the phone — PetOS's personality lives on
  the tablet only
- No cloud relay — phone and tablet must be on the same LAN (or paired
  Bluetooth); no data leaves the local network
- No screen mirroring or remote control beyond the small command set above
