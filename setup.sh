#!/bin/bash
# Our Night Sky 24/7 stream — one-time server setup (Ubuntu 22.04/24.04, Arm or x86).
# Put your YouTube stream key in /root/ons.key before running (the cloud-init snippet does this).
set -eux
export DEBIAN_FRONTEND=noninteractive
REPO=https://raw.githubusercontent.com/NAGOHUSA/OurNightSky_IMAGES/live-stream
apt-get update
apt-get install -y xvfb ffmpeg python3 nodejs npm curl ca-certificates
mkdir -p /opt/ons /etc/ons
for f in index.html ambient.mp3 stream.sh; do curl -fsSL "$REPO/$f" -o "/opt/ons/$f"; done
curl -fsSL "$REPO/ons-stream.service" -o /etc/systemd/system/ons-stream.service
chmod +x /opt/ons/stream.sh
cd /opt/ons && PLAYWRIGHT_BROWSERS_PATH=/opt/ons/browsers npx -y playwright@1.49.1 install --with-deps chromium
id ons >/dev/null 2>&1 || useradd -r -m -s /usr/sbin/nologin ons
if [ -f /root/ons.key ]; then install -m 600 -o ons /root/ons.key /etc/ons/stream.key; rm -f /root/ons.key; fi
touch /etc/ons/settings.env
chmod -R a+rX /opt/ons
systemctl daemon-reload
systemctl enable --now ons-stream
echo "Our Night Sky stream is running. Logs: journalctl -u ons-stream -f"
