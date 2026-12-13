#!/bin/bash
# Our Night Sky — one streaming cycle. systemd restarts it after each cycle.
set -u
DIR=${ONS_DIR:-/opt/ons}
# 4+ cores: 1080p. Fewer cores (e.g. the 2-core free server): 720p.
if [ "$(nproc)" -ge 4 ]; then DEF_RES=1920x1080; DEF_BR=4500k; else DEF_RES=1280x720; DEF_BR=2500k; fi
RES=${ONS_RES:-$DEF_RES}
FPS=${ONS_FPS:-30}
BITRATE=${ONS_BITRATE:-$DEF_BR}
CYCLE=${ONS_CYCLE:-39600}          # 11 hours, so every replay archives (YouTube saves up to 12 h)
MODE=${ONS_MODE:-}                 # set to "sleep" for the text-free version
BROWSER=${ONS_BROWSER:-$(find "$DIR/browsers" -type f -name chrome -path '*chrome-linux*' 2>/dev/null | head -1)}
OUT=${ONS_OUT:-rtmp://a.rtmp.youtube.com/live2/$(cat /etc/ons/stream.key)}
export DISPLAY=:99

Xvfb :99 -screen 0 "${RES}x24" -nolisten tcp & XV=$!
sleep 2
python3 -m http.server 8080 --bind 127.0.0.1 --directory "$DIR" >/dev/null 2>&1 & HS=$!
URL="http://127.0.0.1:8080/index.html${MODE:+?mode=$MODE}"
"$BROWSER" --no-sandbox --kiosk --incognito --no-first-run --noerrdialogs --disable-infobars \
  --disable-session-crashed-bubble --disable-translate --disable-dev-shm-usage \
  --window-position=0,0 --window-size="${RES/x/,}" --user-data-dir=/tmp/ons-chrome "$URL" >/dev/null 2>&1 & BR=$!
sleep 15   # let the page load fonts and sky data

timeout "$CYCLE" ffmpeg -nostdin -loglevel warning \
  -f x11grab -draw_mouse 0 -framerate "$FPS" -video_size "$RES" -i :99 \
  -stream_loop -1 -i "$DIR/ambient.mp3" -map 0:v -map 1:a \
  -c:v libx264 -preset veryfast -b:v "$BITRATE" -maxrate "$BITRATE" -bufsize 9000k \
  -pix_fmt yuv420p -g $((FPS*2)) -c:a aac -b:a 128k -ar 44100 -f flv "$OUT"

kill $BR $HS $XV 2>/dev/null
rm -rf /tmp/ons-chrome
sleep "${ONS_GAP:-120}"   # pause so YouTube ends and archives this broadcast before the next one starts
