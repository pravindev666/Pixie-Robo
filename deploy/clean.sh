#!/bin/bash
# =============================================================================
# Pixie-Robo OS — Cleanup Script 
# =============================================================================
# Clears the temporary downloaded files and wipes the journalctl error logs
# so you can start with a completely fresh, clean slate.
#
# Usage: sudo bash deploy/clean.sh
# =============================================================================

set -e

if [ "$EUID" -ne 0 ]; then
    echo "Please run this script with sudo."
    exit 1
fi

echo "[1/3] Removing downloaded Vosk model zip from /tmp..."
rm -f /tmp/vosk-model.zip
echo -e "\033[0;32m[OK]\033[0m /tmp/vosk-model.zip removed."

echo "[2/3] Wiping systemd journalctl error logs..."
# Rotate the active journal file and vacuum everything older than 1 second
journalctl --rotate >/dev/null 2>&1
journalctl --vacuum-time=1s >/dev/null 2>&1
echo -e "\033[0;32m[OK]\033[0m System logs wiped clean."

echo "[3/3] Clearing Pixie-Robo internal application logs..."
rm -rf /opt/pixie-robo/logs/* 2>/dev/null || true
echo -e "\033[0;32m[OK]\033[0m Pixie logs cleared."

echo -e "\n\033[1;32mCleanup Complete!\033[0m Your environment is completely fresh."
