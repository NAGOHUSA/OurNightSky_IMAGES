#!/bin/bash
# Started by systemd (ons-stream.service). One run = one YouTube broadcast segment.
set -euo pipefail
set -a; . /etc/ons/stream.env; set +a
: "${YT_STREAM_KEY:?Set YT_STREAM_KEY in /etc/ons/stream.env}"
ONS=${ONS_DIR:-/home/ubuntu/ons-live}
export DISPLAY=:99
export XDG_RUNTIME_DIR=/run/user/$(id -u)
PROFILE=/home/ubuntu/snap/chromium/common/ons-profile
REC=/home/ubuntu/rec; mkdir -p "$REC"   # 1-minute recordings of the stream (UTC names), pruned by ons-keep
mkdir -p "$PROFILE"

cleanup(){ kill $(jobs -p) 2>/dev/null || true; }
trap cleanup EXIT

# Virtual screen at the page's design size (1920x1080).
# ffmpeg plays the music itself, straight from the file. When the browser played it, the busy CPU dropped bits of sound:
# about 8 clicks a minute on air (2026-12-15). The page must stay silent here, so music=1 is switched off.
PAGE_QUERY=${PAGE_QUERY//music=1/music=0}
Xvfb :99 -screen 0 1920x1080x24 -nolisten tcp &
sleep 2

chromium --kiosk --no-first-run --noerrdialogs --disable-infobars --disable-session-crashed-bubble \
  --autoplay-policy=no-user-gesture-required --allow-file-access-from-files \
  --user-data-dir="$PROFILE" --window-position=0,0 --window-size=1920,1080 \
  "file://$ONS/index.html?$PAGE_QUERY" >/dev/null 2>&1 &
sleep 20   # let the page load its data before going live

# Music by time of day (Greg, 2026-12-18): lo-fi (lofi-day.mp3) from DAY_START to DAY_END o'clock Eastern, ambient.mp3 the rest.
# Both files loop all the time and only their volumes change, so a switch is a slow crossfade and never needs a restart.
MUS=(-thread_queue_size 1024 -stream_loop -1 -i "$ONS/ambient.mp3")
AF="[1:a]volume=${MUSIC_VOL:-0.8}[a]"
if [ -s "$ONS/lofi-day.mp3" ]; then
  MUS+=(-thread_queue_size 1024 -stream_loop -1 -i "$ONS/lofi-day.mp3")
  AF=$(python3 "$ONS/server/music_mix.py" "${DAY_START:-7}" "${DAY_END:-20}" "${MUSIC_VOL:-0.8}") || { AF="[1:a]volume=${MUSIC_VOL:-0.8}[a]"; }
fi

exec ffmpeg -hide_banner -loglevel warning \
  -thread_queue_size 1024 -f x11grab -video_size 1920x1080 -framerate "${FPS:-30}" -draw_mouse 0 -i :99 \
  "${MUS[@]}" \
  -filter_complex "[0:v]scale=${OUT_SIZE:-1280x720}:flags=bicubic,format=yuv420p[v];$AF" \
  -c:v libx264 -preset veryfast -tune zerolatency -b:v "${VIDEO_KBPS:-3000}k" -maxrate "${VIDEO_KBPS:-3000}k" \
  -bufsize "$(( ${VIDEO_KBPS:-3000} * 2 ))k" -force_key_frames "expr:gte(t,n_forced*2)" -r "${FPS:-30}" \
  -c:a aac -b:a 128k -ar 44100 \
  -map "[v]" -map "[a]" -flags +global_header -f tee \
  "[f=flv:onfail=abort]rtmp://a.rtmp.youtube.com/live2/$YT_STREAM_KEY|[f=segment:segment_time=60:segment_atclocktime=1:strftime=1:reset_timestamps=1:onfail=ignore]$REC/%Y%m%d-%H%M.ts"
