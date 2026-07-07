# LT777 Device Deployment Guide

This guide details running Pixie-Robo on modest Linux single-board hardware (e.g. LT777 / Debian Linux) as an autonomous desktop companion.

---

## 1. System Boot & Auto-Login Setup

### Debian Auto-Login (`/etc/lightdm/lightdm.conf`)
```ini
[Seat:*]
autologin-user=pixie
autologin-user-timeout=0
```

---

## 2. Systemd Kernel Service (`/etc/systemd/system/pixie.service`)

```ini
[Unit]
Description=Pixie-Robo Mind Kernel Service
After=network.target

[Service]
Type=simple
User=pixie
WorkingDirectory=/home/pixie/Pixie-Robo
ExecStart=/usr/bin/python3 main.py
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

Enable & start service:
```bash
sudo systemctl enable pixie.service
sudo systemctl start pixie.service
```

---

## 3. Fullscreen Kiosk Mode (`~/.config/autostart/pixie-kiosk.desktop`)

```ini
[Desktop Entry]
Type=Application
Name=Pixie Fullscreen Kiosk
Exec=chromium-browser --kiosk --incognito --noerrdialogs --disable-infobars http://localhost:5173
X-GNOME-Autostart-enabled=true
```
