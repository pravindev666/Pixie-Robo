# PetOS — Linux Boot Configuration & Deployment Guide

## 1. Base OS install
1. Flash **Debian 12 (Bookworm) Minimal / netinst** to the LT777's eMMC.
   During install, deselect all desktop environment task groups — you
   only need "standard system utilities" + SSH server for development.
2. `apt install --no-install-recommends openbox lightdm` only if you
   want a desktop during development (Phase 0-2). Remove before final
   packaging (Phase 7).
3. Confirm camera/mic/wifi/bluetooth drivers load correctly on this
   specific Atom chipset before writing any PetOS code — check
   `dmesg | grep -i camera`, `arecord -l`, `iwconfig`. If any driver is
   missing on mainline Debian, this is the point to decide whether a
   vendor-patched kernel is needed (check for LT777/Bay Trail Atom
   community kernel patches).

## 2. Boot straight into PetOS (no desktop, no login)
1. Create a dedicated `petos` system user (not root) — the systemd unit
   in `systemd/petos.service` runs as this user.
2. Enable auto-login on the framebuffer/console is NOT needed since
   PetOS runs as a systemd service, not a login-shell app — but PySide6
   needs a display server. Two options:
   - **Minimal X**: `apt install --no-install-recommends xserver-xorg xinit`
     and start X via a `.xinitrc` that only launches PetOS (no window
     manager needed for a single fullscreen app).
   - **Wayland/cage**: `cage` is a minimal kiosk Wayland compositor —
     lighter than X for a single fullscreen Qt app, recommended if
     driver support allows it on this hardware.
3. Set the target boot to `multi-user.target` (not `graphical.target`
   with a full DE) and have PetOS's systemd unit start the minimal
   display server + app together.
4. Copy `systemd/petos.service` to `/etc/systemd/system/`, then:
   ```bash
   systemctl daemon-reload
   systemctl enable petos.service
   systemctl start petos.service
   ```

## 3. Watchdog / crash recovery
- `Restart=always` + `RestartSec=5` in the unit file handles hard
  crashes.
- Once `main.py` implements `sd_notify(WATCHDOG=1)` heartbeats (Phase 7),
  `WatchdogSec=30` will also catch hangs (not just crashes) — a frozen
  process that never sends the heartbeat gets killed and restarted.
- Log rotation: add a `logrotate` config for `/opt/petos/logs/*.log` so
  the 32GB eMMC doesn't fill up over months of uptime.

## 4. Packaging (optional — PyInstaller)
Only worth doing once the codebase is stable; during Phases 0-6, running
directly from a Python venv is simpler to iterate on.
```bash
pyinstaller --name petos --onefile --add-data "assets:assets" main.py
```
Note: PySide6 + OpenCV + MediaPipe bundled via PyInstaller produces a
large binary (likely 300MB+) — on 32GB eMMC this is fine, but confirm
before committing to this path over just shipping the venv + source.

## 5. Testing on real hardware vs. dev machine
- Camera/vision fps targets (2-5fps) are Atom-CPU-specific — code that
  feels responsive on a dev laptop can be unusably slow on the LT777.
  Profile on the actual device starting from Phase 2, not just at the end.
- Keep a `config.yaml` flag to disable vision/voice entirely for pure
  UI/personality testing on a faster dev machine without waiting on
  camera throttling.

## 6. Pre-launch checklist
- [ ] Cold boot to visible eyes in under 20 seconds
- [ ] `systemctl kill -s SIGKILL petos` recovers within `RestartSec`
- [ ] Runs for 24h without memory growth beyond `MemoryMax` (check for
      leaks in the camera capture loop and SQLite connections)
- [ ] Works with wifi off (only weather/news plugins should silently
      no-op, everything else should work fully offline)
- [ ] Quiet hours actually suppress speech (test across midnight boundary)
