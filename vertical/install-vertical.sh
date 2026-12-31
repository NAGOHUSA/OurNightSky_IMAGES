#!/bin/bash
# Install the vertical sky-camera stream on the Mac mini.
#   bash vertical/install-vertical.sh
# Needs: ffmpeg with h264_videotoolbox, python3 + Pillow, the sky camera relay already set up,
# and the vertical stream key in the Keychain (run copy-key.sh after the server creates it).
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
DIR="${ONS_STREAM_DIR:-$HOME/Movies/OurNightSkyStream}"
VD="$DIR/vertical"
SC="$DIR/skycam"
say(){ printf '\n%s\n' "$*"; }
stop(){ say "STOPPED: $*"; exit 1; }

say "1 of 5: checking tools"
command -v ffmpeg >/dev/null || stop "ffmpeg is missing. Install it with Homebrew: brew install ffmpeg"
command -v python3 >/dev/null || stop "python3 is missing."
ffmpeg -hide_banner -encoders 2>/dev/null | grep -q h264_videotoolbox \
  || stop "this ffmpeg has no h264_videotoolbox. On the Mac mini use the Homebrew ffmpeg."
python3 -c "from PIL import Image" 2>/dev/null || stop "Pillow is missing. Run: python3 -m pip install --user pillow"
[ -f "$SC/skycam.conf" ] || stop "set up the sky camera relay first (skycam/skycam_setup.sh)."
CU=$(. "$SC/skycam.conf"; printf %s "$CU")
security find-generic-password -a "$CU" -s ons-skycam >/dev/null 2>&1 \
  || stop "the camera password is not in the Keychain (service ons-skycam)."

say "2 of 5: copying files into $VD"
mkdir -p "$VD/repo/server" "$VD/repo/thumbs/replay" "$VD/repo/brand" "$VD/repo/merch" "$VD/repo/meteors"
install -m 755 "$HERE/vertical.sh" "$VD/vertical.sh"
install -m 755 "$HERE/overlay.py" "$VD/overlay.py"
install -m 644 "$REPO/sched-data.js" "$VD/repo/sched-data.js"
install -m 644 "$REPO/server/music_mix.py" "$VD/repo/server/music_mix.py"
install -m 644 "$REPO/thumbs/replay/Anton-Regular.ttf" "$VD/repo/thumbs/replay/Anton-Regular.ttf"
install -m 644 "$REPO/brand/name.png" "$VD/repo/brand/name.png"
install -m 644 "$REPO/merch/greg-sam-sticker.png" "$VD/repo/merch/greg-sam-sticker.png"
# Audio stays in the repo copies; do not duplicate 35 MB unless the Mac has no clone.
if [ -s "$REPO/ambient.mp3" ]; then
  ln -sfn "$REPO/ambient.mp3" "$VD/ambient.mp3"
  ln -sfn "$REPO/lofi-day.mp3" "$VD/lofi-day.mp3"
else
  stop "ambient.mp3 is missing from the repo clone."
fi
# vertical.sh looks for REPO at $VD/repo by default; point it at the real clone when we have one.
printf 'ONS_REPO=%q\n' "$REPO" > "$VD/vertical.conf"

say "3 of 5: making the first overlay"
python3 "$VD/overlay.py" --out "$VD/overlay.png" --mode-file "$VD/mode.txt" --event-file "$VD/event.txt" \
  --sched "$REPO/sched-data.js" --repo "$REPO"

say "4 of 5: launchd agent us.ournightsky.vertical"
# Same pattern as the sky camera: Terminal is allowed to reach devices on the home network.
printf '#!/bin/bash\nexport ONS_REPO=%q\nnohup bash "%s/vertical.sh" >/dev/null 2>&1 &\nsleep 2; exit 0\n' "$REPO" "$VD" > "$VD/start-vertical.command"
chmod +x "$VD/start-vertical.command"
PL="$HOME/Library/LaunchAgents/us.ournightsky.vertical.plist"
mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PL" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>us.ournightsky.vertical</string>
<key>RunAtLoad</key><true/>
<key>KeepAlive</key><true/>
<key>ProgramArguments</key><array>
<string>/usr/bin/open</string><string>-g</string><string>-a</string><string>Terminal</string>
<string>$VD/start-vertical.command</string>
</array>
</dict></plist>
PLIST

say "5 of 5: stream key"
if security find-generic-password -a youtube -s ons-vertical >/dev/null 2>&1; then
  echo "Keychain already has the vertical stream key."
else
  echo "No vertical stream key yet. After the server has created it, run:"
  echo "  bash $HERE/copy-key.sh"
fi

echo
echo "Pause:  touch \"$DIR/VERTICAL_PAUSE\""
echo "Resume: rm \"$DIR/VERTICAL_PAUSE\""
echo "Status: cat \"$DIR/vertical.status\""
echo "Remove: launchctl unload \"$PL\"; rm \"$PL\"; touch \"$DIR/VERTICAL_PAUSE\""
echo "This installer does not start sending until the Keychain has the ons-vertical key"
echo "and you load the agent: launchctl load \"$PL\""
echo "It never touches OBS or the PAUSE file. The main stream stays on the server."
