#!/bin/bash
# =============================================================================
# Pixie-Robo OS — Desktop Deployment Script 
# =============================================================================
# Run this on a normal Desktop OS (like Lubuntu) where you DO NOT want to 
# hijack the login screen. It installs Pixie as a background service and 
# places a convenient "Launch Pixie" shortcut on your Desktop.
#
# Usage: sudo bash deploy/setup_desktop.sh
# =============================================================================

set -euo pipefail

# ── Paths ────────────────────────────────────────────────────────────────────
PIXIE_USER=${SUDO_USER:-$(whoami)}
PIXIE_DIR="/opt/pixie-robo"
VENV="${PIXIE_DIR}/venv"
LOG_DIR="${PIXIE_DIR}/logs"
MODEL_DIR="${PIXIE_DIR}/models"
VOSK_MODEL_DIR="${MODEL_DIR}/vosk-small-en"
VOSK_ZIP_URL="https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
NODE_MAJOR="20"
BACKEND_PORT="8420"
FRONTEND_PORT="3000"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; CYAN='\033[0;36m'; NC='\033[0m'
ok()   { echo -e "${GREEN}[OK]${NC}  $*"; }
info() { echo -e "${CYAN}[-->]${NC} $*"; }
warn() { echo -e "${YELLOW}[!!]${NC}  $*"; }
die()  { echo -e "${RED}[ERR]${NC} $*" >&2; exit 1; }

[[ $EUID -eq 0 ]] || die "Run as root: sudo bash $0"

info "[1/10] Configuring hardware permissions for '${PIXIE_USER}'..."
usermod -aG audio,video,input,plugdev,dialout "${PIXIE_USER}" 2>/dev/null || true

info "[2/10] Installing system packages..."
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq python3 python3-pip python3-venv python3-dev build-essential \
    libportaudio2 portaudio19-dev libopencv-dev python3-opencv libasound2-dev \
    chromium-browser pulseaudio pulseaudio-utils pavucontrol alsa-utils unzip wget \
    curl git rsync xdotool nginx-light v4l-utils 2>/dev/null

info "[3/10] Installing Node.js ${NODE_MAJOR}..."
if ! command -v node &>/dev/null || [[ $(node -v 2>/dev/null | sed 's/v\([0-9]*\).*/\1/') -lt ${NODE_MAJOR} ]]; then
    curl -fsSL https://deb.nodesource.com/setup_${NODE_MAJOR}.x | bash - 2>/dev/null
    apt-get install -y -qq nodejs 2>/dev/null
fi

info "[4/10] Deploying project files to ${PIXIE_DIR}..."
mkdir -p "${PIXIE_DIR}"
rsync -a --delete --exclude='node_modules' --exclude='.git' --exclude='venv' "${PROJECT_ROOT}/" "${PIXIE_DIR}/"
mkdir -p "${LOG_DIR}" "${MODEL_DIR}"
chown -R "${PIXIE_USER}:${PIXIE_USER}" "${PIXIE_DIR}"

info "[5/10] Building Python virtual environment..."
sudo -u "${PIXIE_USER}" -H python3 -m venv "${VENV}"
sudo -u "${PIXIE_USER}" -H "${VENV}/bin/pip" install --upgrade pip wheel setuptools -q
sudo -u "${PIXIE_USER}" -H "${VENV}/bin/pip" install -r "${PIXIE_DIR}/requirements.txt" -q

info "[6/10] Checking Vosk offline speech model..."
if [ ! -d "${VOSK_MODEL_DIR}" ]; then
    rm -f /tmp/vosk-model.zip
    info "  Downloading Vosk model (~50 MB)..."
    wget -q --show-progress -O /tmp/vosk-model.zip "${VOSK_ZIP_URL}" || true
    if [ -s /tmp/vosk-model.zip ] && unzip -t /tmp/vosk-model.zip &>/dev/null; then
        sudo -u "${PIXIE_USER}" -H unzip -q -o /tmp/vosk-model.zip -d "${MODEL_DIR}/"
        local_extracted=$(find "${MODEL_DIR}" -maxdepth 1 -name "vosk-model-*" -type d | head -1)
        [ -n "${local_extracted}" ] && sudo -u "${PIXIE_USER}" -H mv "${local_extracted}" "${VOSK_MODEL_DIR}"
        ok "Vosk model installed at ${VOSK_MODEL_DIR}."
    else
        warn "Vosk model download failed or zip was corrupt. You can place the model manually at ${VOSK_MODEL_DIR}."
    fi
    rm -f /tmp/vosk-model.zip
else
    ok "Vosk model already present."
fi

info "[7/10] Building frontend..."
cd "${PIXIE_DIR}/pixie-robo-frontend"
sudo -u "${PIXIE_USER}" -H rm -rf node_modules package-lock.json
sudo -u "${PIXIE_USER}" -H npm install
sudo -u "${PIXIE_USER}" -H npm run build
cd "${PIXIE_DIR}"

info "[8/10] Configuring Nginx..."
cat > /etc/nginx/sites-available/pixie-robo <<NGINX
server {
    listen ${FRONTEND_PORT} default_server;
    server_name _;
    root ${PIXIE_DIR}/pixie-robo-frontend/dist;
    index index.html;
    location / { try_files \$uri \$uri/ /index.html; }
    location /ws {
        proxy_pass http://127.0.0.1:${BACKEND_PORT};
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "Upgrade";
    }
    location /api { proxy_pass http://127.0.0.1:${BACKEND_PORT}; }
}
NGINX
ln -sf /etc/nginx/sites-available/pixie-robo /etc/nginx/sites-enabled/pixie-robo
rm -f /etc/nginx/sites-enabled/default
systemctl restart nginx && systemctl enable nginx

info "[9/10] Installing pixie-brain systemd service..."
cat > /etc/systemd/system/pixie-brain.service <<EOF
[Unit]
Description=Pixie-Robo Companion Brain
After=network.target sound.target

[Service]
Type=simple
User=${PIXIE_USER}
WorkingDirectory=${PIXIE_DIR}
Environment="PYTHONPATH=${PIXIE_DIR}"
Environment="XDG_RUNTIME_DIR=/run/user/$(id -u ${PIXIE_USER})"
Environment="PULSE_SERVER=unix:/run/user/$(id -u ${PIXIE_USER})/pulse/native"
ExecStart=${VENV}/bin/python -m uvicorn api.app:app --host 127.0.0.1 --port ${BACKEND_PORT}
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable pixie-brain.service
systemctl restart pixie-brain.service

info "[10/10] Creating Desktop Shortcut..."
REAL_USER=${SUDO_USER:-$(whoami)}
if [ "$REAL_USER" != "root" ]; then
    USER_DESKTOP=$(sudo -u $REAL_USER xdg-user-dir DESKTOP 2>/dev/null || echo "/home/$REAL_USER/Desktop")
    mkdir -p "$USER_DESKTOP"
    cat > "$USER_DESKTOP/Launch Pixie.desktop" <<EOF
[Desktop Entry]
Version=1.0
Name=Launch Pixie
Comment=Start Pixie-Robo UI
Exec=chromium-browser --app=http://127.0.0.1:3000 --start-fullscreen
Icon=chromium-browser
Terminal=false
Type=Application
Categories=Utility;
EOF
    chmod +x "$USER_DESKTOP/Launch Pixie.desktop"
    chown $REAL_USER:$REAL_USER "$USER_DESKTOP/Launch Pixie.desktop"
fi

# Camera permissions
usermod -aG video,audio,input,plugdev "${PIXIE_USER}"

echo "╔══════════════════════════════════════════════════════════╗"
echo "║             Pixie-Robo Desktop Setup Complete!           ║"
echo "╠══════════════════════════════════════════════════════════╣"
echo "║  Pixie's Brain is running perfectly in the background!   ║"
echo "║  You will find a 'Launch Pixie' shortcut on your Desktop.║"
echo "║  Just double click it to open Pixie!                     ║"
echo "╚══════════════════════════════════════════════════════════╝"
