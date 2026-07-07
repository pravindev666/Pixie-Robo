#!/bin/bash
# =============================================================================
# Pixie-Robo OS — Hardware OTA & Patch Update Script
# =============================================================================
# Run this script to update an existing deployment on Micromax LT777.
#
# Usage:
#   sudo bash /opt/pixie-robo/deploy/update.sh
# =============================================================================

set -e

PIXIE_DIR="/opt/pixie-robo"
PIXIE_USER="pixie"

echo "============================================"
echo "  Pixie-Robo OS — Device Update & Patch"
echo "============================================"

if [ ! -d "${PIXIE_DIR}" ]; then
    echo "Error: ${PIXIE_DIR} does not exist. Run setup.sh first."
    exit 1
fi

cd "${PIXIE_DIR}"

# 1. Pull latest code if git repo
if [ -d ".git" ]; then
    echo "[1/4] Pulling latest git updates..."
    git pull origin main || git pull
fi

# 2. Update Python virtual environment dependencies
echo "[2/4] Updating Python dependencies..."
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    pip install -q -r requirements.txt
    deactivate
fi

# 3. Rebuild frontend bundle
echo "[3/4] Rebuilding frontend bundle..."
if [ -d "pixie-robo-frontend" ]; then
    cd pixie-robo-frontend
    npm install --production=false
    npm run build
    cd "${PIXIE_DIR}"
fi

# 4. Restart Pixie brain systemd service & Nginx
echo "[4/4] Restarting systemd services..."
systemctl restart pixie-brain.service
systemctl restart nginx

echo ""
echo "============================================"
echo "  ✅ Pixie-Robo Updated & Restarted Successfully!"
echo "============================================"
echo "  Brain status: systemctl status pixie-brain.service"
echo ""
