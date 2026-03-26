#!/bin/bash
# Redonex Browser Launcher
# Run as root on Kali Linux

echo "⬡ Starting Redonex..."

# Check root (needed for macchanger)
if [ "$EUID" -ne 0 ]; then
    echo "Run as root for MAC randomization: sudo bash launch.sh"
fi

# Start Tor if not running
if ! pgrep -x tor > /dev/null; then
    echo "[*] Starting Tor..."
    tor &
    sleep 3
fi

# Launch browser
cd "$(dirname "$0")"
python3 browser.py
