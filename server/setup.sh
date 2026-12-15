#!/bin/bash
# Our Night Sky 24/7 stream server — one-time setup for an Oracle Cloud Ubuntu 24.04 (Arm) VM.
# Does what OBS + the keeper do on the Mac mini: opens the stream page in a hidden Chromium,
# captures picture + sound with ffmpeg, sends it to YouTube, and restarts every 11 hours
# so each YouTube replay stays under 12 hours.
# Run as the default "ubuntu" user:  bash setup.sh
set -euo pipefail
ONS=/home/ubuntu/ons            # stream page folder (copy of ~/Movies/OurNightSkyStream)
CONF=/etc/ons/stream.env

echo "== Installing packages"
sudo apt-get update -y
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y xvfb ffmpeg pulseaudio git fonts-noto-color-emoji fonts-dejavu-core snapd
sudo snap install chromium

echo "== Folders and settings"
mkdir -p "$ONS"
sudo mkdir -p /etc/ons
if [ ! -f "$CONF" ]; then
sudo tee "$CONF" >/dev/null <<'CFG'
# Fill these in, then: sudo systemctl restart ons-stream
# YouTube Studio > Go live > Stream > Stream key (use a PERSISTENT key, not a one-time one)
YT_STREAM_KEY=
# Everything after "index.html?" in the OBS browser-source URL (music, ytkey, ytchan ...)
PAGE_QUERY="music=1"   # keep the quotes: the value contains &
# Output quality. 2 Arm cores handle 1280x720 at 30 fps comfortably.
OUT_SIZE=1280x720
FPS=24
VIDEO_KBPS=3000
CFG
sudo chmod 600 "$CONF"; sudo chown ubuntu:ubuntu "$CONF"
fi

sudo install -m 755 run-stream.sh /usr/local/bin/ons-run-stream
sudo install -m 644 ons-stream.service /etc/systemd/system/ons-stream.service
sudo loginctl enable-linger ubuntu   # keeps /run/user/<uid> for the sound server
sudo install -m 644 ons-watch.service ons-watch.timer /etc/systemd/system/
sudo systemctl daemon-reload
# ons-watch.timer stays off: its restarts can take the channel dark (see CLAUDE.md)
sudo systemctl enable ons-stream
echo
echo "Done. Next:"
echo " 1. Copy the stream page into $ONS (index.html, supporters.js, version.js, ambient.mp3, meteors/, videos)."
echo " 2. Put the YouTube stream key and PAGE_QUERY into $CONF   (sudo nano $CONF)"
echo " 3. Stop OBS streaming on the Mac mini, then:  sudo systemctl start ons-stream"
echo " 4. Watch it:  journalctl -u ons-stream -f"
