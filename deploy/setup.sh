#!/bin/bash
# =============================================================================
# Pixie-Robo OS — One-Shot Deployment Script for Xubuntu 20.04 on Micromax LT777
# =============================================================================
#
#  DROP THIS FOLDER ONTO THE TARGET MACHINE AND RUN:
#
#     sudo bash /path/to/Pixie-Robo/deploy/setup.sh
#
#  That is the ONLY command you will ever run.
#  After reboot, Pixie boots automatically, forever.
#
# What this script does (fully idempotent — safe to re-run):
#   1.  Creates a dedicated 'pixie' system user
#   2.  Installs all OS-level packages (Python, Node, audio, video, Nginx)
#   3.  Copies the project to /opt/pixie-robo
#   4.  Creates a Python virtualenv and installs pip requirements
#   5.  Downloads the Vosk offline English STT model (~50 MB)
#   6.  Builds the Vite/React frontend into a static dist/
#   7.  Configures Nginx to serve the frontend on :3000 and proxy /api + /ws
#   8.  Installs a systemd service (pixie-brain) to run the Python backend
#   9.  Installs an OpenBox autostart to launch Chromium in kiosk mode
#  10.  Configures LightDM auto-login as the pixie user
#  11.  Wires camera + microphone permissions
#  12.  Starts everything immediately and enables it for all future reboots
# =============================================================================

set -euo pipefail

# ── Paths ────────────────────────────────────────────────────────────────────
PIXIE_USER="pixie"
PIXIE_DIR="/opt/pixie-robo"
VENV="${PIXIE_DIR}/venv"
LOG_DIR="${PIXIE_DIR}/logs"
MODEL_DIR="${PIXIE_DIR}/models"
VOSK_MODEL_DIR="${MODEL_DIR}/vosk-small-en"
VOSK_ZIP_URL="https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
NODE_MAJOR="20"
BACKEND_PORT="8420"
FRONTEND_PORT="3000"

# ── Source project root (where this script lives) ────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# ── Colour helpers ────────────────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; CYAN='\033[0;36m'; NC='\033[0m'
ok()   { echo -e "${GREEN}[OK]${NC}  $*"; }
info() { echo -e "${CYAN}[-->]${NC} $*"; }
warn() { echo -e "${YELLOW}[!!]${NC}  $*"; }
die()  { echo -e "${RED}[ERR]${NC} $*" >&2; exit 1; }

# ── Root check ────────────────────────────────────────────────────────────────
[[ $EUID -eq 0 ]] || die "Run as root: sudo bash $0"

echo ""
echo "╔══════════════════════════════════════════════════════╗"
echo "║       Pixie-Robo OS — LT777 One-Shot Deployment      ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""

# =============================================================================
# STEP 1 — Dedicated system user
# =============================================================================
info "[1/12] Creating 'pixie' system user..."
if ! id -u "${PIXIE_USER}" &>/dev/null; then
    useradd -m -s /bin/bash -G audio,video,input,plugdev,dialout "${PIXIE_USER}"
    echo "${PIXIE_USER}:pixie" | chpasswd
    ok "User '${PIXIE_USER}' created."
else
    ok "User '${PIXIE_USER}' already exists."
fi

# =============================================================================
# STEP 2 — System packages
# =============================================================================
info "[2/12] Updating package lists and installing system packages..."
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq \
    python3 python3-pip python3-venv python3-dev \
    build-essential \
    libportaudio2 portaudio19-dev \
    libopencv-dev python3-opencv \
    libasound2-dev \
    chromium-browser \
    openbox obconf \
    unclutter \
    pulseaudio pulseaudio-utils pavucontrol alsa-utils \
    unzip wget curl git rsync \
    xdotool \
    lightdm \
    nginx-light \
    v4l-utils \
    xserver-xorg xinit x11-xserver-utils \
    2>/dev/null
ok "System packages installed."

# =============================================================================
# STEP 3 — Node.js 18
# =============================================================================
info "[3/12] Installing Node.js ${NODE_MAJOR}..."
if ! command -v node &>/dev/null || \
   [[ $(node -v 2>/dev/null | sed 's/v\([0-9]*\).*/\1/') -lt ${NODE_MAJOR} ]]; then
    curl -fsSL https://deb.nodesource.com/setup_${NODE_MAJOR}.x | bash - 2>/dev/null
    apt-get install -y -qq nodejs 2>/dev/null
fi
ok "Node.js $(node -v) / npm $(npm -v) ready."

# =============================================================================
# STEP 4 — Copy project to /opt/pixie-robo (idempotent rsync)
# =============================================================================
info "[4/12] Deploying project files to ${PIXIE_DIR}..."
mkdir -p "${PIXIE_DIR}"
rsync -a --delete \
    --exclude='node_modules' \
    --exclude='.git' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='venv' \
    --exclude='*.egg-info' \
    "${PROJECT_ROOT}/" "${PIXIE_DIR}/"
mkdir -p "${LOG_DIR}" "${MODEL_DIR}"
chown -R "${PIXIE_USER}:${PIXIE_USER}" "${PIXIE_DIR}"
ok "Project deployed to ${PIXIE_DIR}."

# =============================================================================
# STEP 5 — Python virtualenv + pip dependencies
# =============================================================================
info "[5/12] Building Python virtual environment..."
sudo -u "${PIXIE_USER}" -H python3 -m venv "${VENV}"
sudo -u "${PIXIE_USER}" -H "${VENV}/bin/pip" install --upgrade pip wheel setuptools -q
sudo -u "${PIXIE_USER}" -H "${VENV}/bin/pip" install -r "${PIXIE_DIR}/requirements.txt" -q
ok "Python environment ready at ${VENV}."

# =============================================================================
# STEP 6 — Vosk offline STT model
# =============================================================================
info "[6/12] Checking Vosk offline speech model..."
if [ ! -d "${VOSK_MODEL_DIR}" ]; then
    rm -f /tmp/vosk-model.zip
    info "  Downloading Vosk model (~50 MB, takes a minute on slow connections)..."
    wget -q --show-progress -O /tmp/vosk-model.zip "${VOSK_ZIP_URL}" || true
    if [ -s /tmp/vosk-model.zip ] && unzip -t /tmp/vosk-model.zip &>/dev/null; then
        sudo -u "${PIXIE_USER}" -H unzip -q -o /tmp/vosk-model.zip -d "${MODEL_DIR}/"
        local_extracted=$(find "${MODEL_DIR}" -maxdepth 1 -name "vosk-model-*" -type d | head -1)
        [ -n "${local_extracted}" ] && sudo -u "${PIXIE_USER}" -H mv "${local_extracted}" "${VOSK_MODEL_DIR}"
        ok "Vosk model installed at ${VOSK_MODEL_DIR}."
    else
        warn "Vosk model download failed or zip was corrupt. Copy the model manually to ${VOSK_MODEL_DIR}."
    fi
    rm -f /tmp/vosk-model.zip
else
    ok "Vosk model already present."
fi

# =============================================================================
# STEP 7 — Build Vite/React frontend
# =============================================================================
info "[7/12] Building frontend..."
cd "${PIXIE_DIR}/pixie-robo-frontend"
sudo -u "${PIXIE_USER}" -H rm -rf node_modules package-lock.json
sudo -u "${PIXIE_USER}" -H npm install
sudo -u "${PIXIE_USER}" -H npm run build
ok "Frontend built to ${PIXIE_DIR}/pixie-robo-frontend/dist/."
cd "${PIXIE_DIR}"

# =============================================================================
# STEP 8 — Nginx: serve frontend + proxy backend
# =============================================================================
info "[8/12] Configuring Nginx..."
cat > /etc/nginx/sites-available/pixie-robo <<NGINX
server {
    listen ${FRONTEND_PORT} default_server;
    server_name _;
    root ${PIXIE_DIR}/pixie-robo-frontend/dist;
    index index.html;

    # SPA fallback
    location / {
        try_files \$uri \$uri/ /index.html;
    }

    # WebSocket proxy → Python backend
    location /ws {
        proxy_pass http://127.0.0.1:${BACKEND_PORT};
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "Upgrade";
        proxy_set_header Host \$host;
        proxy_read_timeout 86400;
    }

    # REST API proxy → Python backend
    location /api {
        proxy_pass http://127.0.0.1:${BACKEND_PORT};
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
    }
}
NGINX

ln -sf /etc/nginx/sites-available/pixie-robo /etc/nginx/sites-enabled/pixie-robo
rm -f /etc/nginx/sites-enabled/default
nginx -t 2>/dev/null && systemctl restart nginx && systemctl enable nginx
ok "Nginx configured and running."

# =============================================================================
# STEP 9 — Systemd service: pixie-brain (Python backend)
# =============================================================================
info "[9/12] Installing pixie-brain systemd service..."
cat > /etc/systemd/system/pixie-brain.service <<EOF
[Unit]
Description=Pixie-Robo Companion Brain (FastAPI + Kernel)
Documentation=https://github.com/pixie-robo
After=network.target sound.target graphical.target
Wants=sound.target

[Service]
Type=simple
User=${PIXIE_USER}
Group=${PIXIE_USER}
WorkingDirectory=${PIXIE_DIR}
Environment="PYTHONPATH=${PIXIE_DIR}"
Environment="PYTHONUNBUFFERED=1"
Environment="XDG_RUNTIME_DIR=/run/user/$(id -u ${PIXIE_USER})"
Environment="PULSE_SERVER=unix:/run/user/$(id -u ${PIXIE_USER})/pulse/native"
ExecStart=${VENV}/bin/python -m uvicorn api.app:app \
    --host 127.0.0.1 \
    --port ${BACKEND_PORT} \
    --workers 1 \
    --log-level warning
Restart=always
RestartSec=5
TimeoutStartSec=30

# Resource guard for 2 GB RAM device
MemoryMax=700M
CPUWeight=60

StandardOutput=append:${LOG_DIR}/pixie-brain.log
StandardError=append:${LOG_DIR}/pixie-brain-error.log

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable pixie-brain.service
systemctl restart pixie-brain.service || warn "pixie-brain start deferred until reboot."
ok "pixie-brain service installed and enabled."

# =============================================================================
# STEP 10 — LightDM auto-login as 'pixie'
# =============================================================================
info "[10/12] Configuring LightDM auto-login..."

# Ensure LightDM is the default display manager
echo "/usr/sbin/lightdm" > /etc/X11/default-display-manager 2>/dev/null || true

LIGHTDM_CONF="/etc/lightdm/lightdm.conf"
if [ ! -f "${LIGHTDM_CONF}" ]; then
    mkdir -p /etc/lightdm
    cat > "${LIGHTDM_CONF}" <<LDMEOF
[SeatDefaults]
autologin-user=${PIXIE_USER}
autologin-user-timeout=0
user-session=openbox
greeter-session=lightdm-gtk-greeter
LDMEOF
else
    # Patch existing file
    grep -q "^\[SeatDefaults\]" "${LIGHTDM_CONF}" || echo "" >> "${LIGHTDM_CONF}"
    python3 -c "
import configparser, sys
c = configparser.RawConfigParser()
c.read('${LIGHTDM_CONF}')
sec = 'SeatDefaults' if c.has_section('SeatDefaults') else 'Seat:*'
if not c.has_section(sec): c.add_section(sec)
c.set(sec, 'autologin-user', '${PIXIE_USER}')
c.set(sec, 'autologin-user-timeout', '0')
c.set(sec, 'user-session', 'openbox')
with open('${LIGHTDM_CONF}', 'w') as f: c.write(f)
print('lightdm.conf patched')
"
fi

# Create Openbox session
mkdir -p /usr/share/xsessions
cat > /usr/share/xsessions/openbox.desktop <<EOF
[Desktop Entry]
Name=Openbox
Comment=Log in using Openbox
Exec=/usr/bin/openbox-session
Type=Application
EOF

ok "LightDM auto-login configured → user=${PIXIE_USER}, session=openbox."

# =============================================================================
# STEP 11 — Chromium kiosk autostart via OpenBox
# =============================================================================
info "[11/12] Configuring Chromium kiosk autostart..."

PIXIE_HOME="/home/${PIXIE_USER}"
OPENBOX_CFG_DIR="${PIXIE_HOME}/.config/openbox"
mkdir -p "${OPENBOX_CFG_DIR}"

# Write the kiosk launcher script
cat > "${PIXIE_DIR}/deploy/pixie-kiosk.sh" <<'KIOSK'
#!/bin/bash
# ─────────────────────────────────────────────────
# Pixie-Robo Kiosk Launcher
# Runs as the pixie user inside Openbox on each boot.
# ─────────────────────────────────────────────────

# Disable screen blanking and DPMS power-saving
xset s off
xset -dpms
xset s noblank

# Hide the mouse cursor after 0.5 s of inactivity
unclutter -idle 0.5 -root &

# Wait until Pixie brain answers (retry 60 × 1s = 60 seconds max)
echo "[kiosk] Waiting for pixie-brain to start..."
for i in $(seq 1 60); do
    if curl -sf http://127.0.0.1:8420/ > /dev/null 2>&1; then
        echo "[kiosk] Brain is up after ${i}s."
        break
    fi
    sleep 1
done

# Remove any stale Chromium lock files so it doesn't ask to restore
CHROME_PROFILE="${HOME}/.config/chromium/Default"
mkdir -p "${CHROME_PROFILE}"
rm -f "${CHROME_PROFILE}/SingletonLock" \
      "${CHROME_PROFILE}/SingletonCookie" \
      "${CHROME_PROFILE}/SingletonSocket"

# Launch Chromium in kiosk / full-screen mode
exec chromium-browser \
    --kiosk \
    --no-first-run \
    --noerrdialogs \
    --disable-translate \
    --disable-infobars \
    --disable-suggestions-service \
    --disable-save-password-bubble \
    --disable-session-crashed-bubble \
    --disable-restore-session-state \
    --disable-features=TranslateUI \
    --no-default-browser-check \
    --autoplay-policy=no-user-gesture-required \
    --use-fake-ui-for-media-stream \
    --allow-insecure-localhost \
    --window-size=1280,800 \
    --window-position=0,0 \
    http://127.0.0.1:3000
KIOSK
chmod +x "${PIXIE_DIR}/deploy/pixie-kiosk.sh"

# OpenBox autostart — runs on every graphical login
cat > "${OPENBOX_CFG_DIR}/autostart" <<OBSTART
# Pixie-Robo kiosk
${PIXIE_DIR}/deploy/pixie-kiosk.sh &
OBSTART

# Set sane OpenBox config (no right-click menu, no decorations)
cat > "${OPENBOX_CFG_DIR}/rc.xml" <<'OBRC'
<?xml version="1.0" encoding="UTF-8"?>
<openbox_config xmlns="http://openbox.org/3.4/rc">
  <resistance><strength>10</strength><screen_edge_strength>20</screen_edge_strength></resistance>
  <focus><focusNew>yes</focusNew><followMouse>no</followMouse><focusLast>yes</focusLast><underMouse>no</underMouse><focusDelay>200</focusDelay><raiseOnFocus>no</raiseOnFocus></focus>
  <theme><name>Clearlooks</name><titleLayout>NLIMC</titleLayout></theme>
  <desktops><number>1</number><firstdesk>1</firstdesk><names><name>Pixie</name></names><popupTime>0</popupTime></desktops>
  <resize><drawContents>yes</drawContents><popupShow>NonPixel</popupShow></resize>
  <keyboard>
    <!-- Ctrl+Alt+Backspace: emergency exit to terminal -->
    <keybind key="C-A-BackSpace"><action name="Execute"><command>openbox --exit</command></action></keybind>
  </keyboard>
  <mouse><dragThreshold>8</dragThreshold><doubleClickTime>500</doubleClickTime><screenEdgeWarpTime>400</screenEdgeWarpTime><screenEdgeWarpMouse>false</screenEdgeWarpMouse></mouse>
  <applications>
    <!-- Chromium: always maximised, no decorations -->
    <application name="chromium-browser">
      <decor>no</decor><maximized>yes</maximized><layer>normal</layer>
    </application>
  </applications>
</openbox_config>
OBRC

ok "Chromium kiosk autostart configured."

# =============================================================================
# STEP 12 — Permissions & ownership
# =============================================================================
info "[12/12] Setting file ownership and device permissions..."

chown -R "${PIXIE_USER}:${PIXIE_USER}" "${PIXIE_DIR}"
chown -R "${PIXIE_USER}:${PIXIE_USER}" "${PIXIE_HOME}/.config"

# Camera (/dev/video*), microphone (audio group), GPIO
usermod -aG video  "${PIXIE_USER}"
usermod -aG audio  "${PIXIE_USER}"
usermod -aG input  "${PIXIE_USER}"
usermod -aG plugdev "${PIXIE_USER}"

# Let the pixie user restart its own service without a password
SUDOERS_FILE="/etc/sudoers.d/pixie-service"
cat > "${SUDOERS_FILE}" <<SUDOEOF
# Allow pixie to manage its own systemd service without password
${PIXIE_USER} ALL=(root) NOPASSWD: /bin/systemctl restart pixie-brain.service
${PIXIE_USER} ALL=(root) NOPASSWD: /bin/systemctl stop pixie-brain.service
${PIXIE_USER} ALL=(root) NOPASSWD: /bin/systemctl start pixie-brain.service
SUDOEOF
chmod 440 "${SUDOERS_FILE}"

ok "Permissions set."

# =============================================================================
# DONE — Print final status
# =============================================================================
echo ""
echo "╔══════════════════════════════════════════════════════════╗"
echo "║             Pixie-Robo Setup Complete!                   ║"
echo "╠══════════════════════════════════════════════════════════╣"
echo "║  Backend  :  systemctl status pixie-brain                ║"
echo "║  Frontend :  http://127.0.0.1:3000                       ║"
echo "║  API      :  http://127.0.0.1:8420/status                ║"
echo "║                                                          ║"
echo "║  On every future reboot:                                 ║"
echo "║    • pixie-brain starts automatically (systemd)          ║"
echo "║    • Chromium opens fullscreen kiosk (Openbox)           ║"
echo "║    • Auto-login as 'pixie' (no keyboard needed)          ║"
echo "║                                                          ║"
echo "║  Emergency keyboard shortcut: Ctrl+Alt+Backspace         ║"
echo "║  To see backend logs: journalctl -u pixie-brain -f       ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""
echo "  --> Reboot now to start Pixie in permanent kiosk mode:"
echo ""
echo "        sudo reboot"
echo ""
