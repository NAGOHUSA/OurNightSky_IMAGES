#!/bin/bash
# Vertical 9:16 sky-camera stream for YouTube Shorts. Runs on the Mac mini.
# Encodes with VideoToolbox, sends to the second YouTube ingest. Does not touch
# OBS, the PAUSE file, or the sky camera relay. Pause: VERTICAL_PAUSE in
# ~/Movies/OurNightSkyStream. Status: vertical.status in the same folder.
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
DIR="${ONS_STREAM_DIR:-$HOME/Movies/OurNightSkyStream}"
VD="$DIR/vertical"
SC="$DIR/skycam"
[ -f "$VD/vertical.conf" ] && . "$VD/vertical.conf"
LOG="$VD/vertical.log"
ST="$DIR/vertical.status"
PAUSE="$DIR/VERTICAL_PAUSE"
PIDF="$VD/vertical.pid"
OVER="$VD/overlay.png"
MODEF="$VD/mode.txt"
EVENTF="$VD/event.txt"
REPO="${ONS_REPO:-$VD/repo}"
FF=0
TEST=0
[ "$1" = test ] && TEST=1

mkdir -p "$VD"
say(){ echo "$(date) $*" > "$ST"; }
log(){ echo "$(date) $*" >> "$LOG"; }
redact(){ sed -E 's#://[^@]*@#://***@#g; s#live2/[A-Za-z0-9_-]+#live2/***#g'; }

if [ -f "$PIDF" ] && ps -p "$(cat "$PIDF")" -o args= 2>/dev/null | grep -q vertical.sh; then
  echo "The vertical stream is already running."
  exit 0
fi
echo $$ > "$PIDF"
end(){ [ "$FF" != 0 ] && kill $FF 2>/dev/null; wait $FF 2>/dev/null; FF=0; }
trap 'end; rm -f "$PIDF"; exit 0' INT TERM HUP EXIT

need(){ command -v "$1" >/dev/null || { say "missing $1"; exit 1; }; }
need ffmpeg
need python3

# Camera login: same Keychain item as the relay. Never written to disk or logs.
if [ "$TEST" != 1 ]; then
  if [ ! -f "$SC/skycam.conf" ]; then
    say "sky camera is not set up yet"
    exit 1
  fi
  # shellcheck disable=SC1091
  . "$SC/skycam.conf"
fi
enc(){ perl -pe 'chomp; s/([^A-Za-z0-9._~-])/sprintf("%%%02X",ord($1))/ge'; }
cam_url(){
  printf '%s://%s:%s@%s:%s/stream0' "$SCHEME" "$(printf %s "$CU" | enc)" \
    "$(security find-generic-password -a "$CU" -s ons-skycam -w | enc)" "$CAM" "$PORT"
}

rtmp_url(){
  local key
  key=$(security find-generic-password -a youtube -s ons-vertical -w 2>/dev/null) || return 1
  [ -n "$key" ] || return 1
  printf 'rtmp://a.rtmp.youtube.com/live2/%s' "$key"
}

main_id(){
  # The main broadcast id is not a secret. Read it from the server state when SSH works.
  [ "$TEST" = 1 ] && { printf %s "${VERTICAL_MAIN_ID:-}"; return; }
  local id
  id=$(ssh -o BatchMode=yes -o ConnectTimeout=8 ${KEY:+-i "$KEY"} "${SERVER:-ubuntu@129.80.80.194}" \
    'python3 -c "import json;print(json.load(open(\"/home/ubuntu/.ons-live.json\")).get(\"id\",\"\"))"' 2>/dev/null) || true
  printf %s "$id" | tr -cd 'A-Za-z0-9_-'
}

refresh_overlay(){
  local py="$VD/overlay.py" mid
  [ -f "$py" ] || py="$REPO/vertical/overlay.py"
  mid=$(main_id)
  python3 "$py" --out "$OVER" --mode-file "$MODEF" --event-file "$EVENTF" \
    --sched "${SCHED:-$REPO/sched-data.js}" --repo "$REPO" ${mid:+--main-id "$mid"} >/dev/null 2>>"$LOG" || log "overlay refresh failed"
}

audio_args(){
  AMB="$VD/ambient.mp3"
  LOFI="$VD/lofi-day.mp3"
  [ -s "$AMB" ] || AMB="$REPO/ambient.mp3"
  [ -s "$LOFI" ] || LOFI="$REPO/lofi-day.mp3"
  MUS=(-thread_queue_size 1024 -stream_loop -1 -i "$AMB")
  AF="[1:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=0.8[a]"
  if [ -s "$LOFI" ] && [ -f "$REPO/server/music_mix.py" ]; then
    MUS+=(-thread_queue_size 1024 -stream_loop -1 -i "$LOFI")
    AF=$(python3 "$REPO/server/music_mix.py" 7 20 0.8) || AF="[1:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=0.8[a]"
  fi
}

encoder(){
  if [ "$TEST" = 1 ] || [ "${VERTICAL_ENCODER:-}" = libx264 ]; then
    echo libx264
  elif ffmpeg -hide_banner -encoders 2>/dev/null | grep -q h264_videotoolbox; then
    echo h264_videotoolbox
  else
    echo libx264
  fi
}

start(){
  refresh_overlay
  audio_args
  local enc fps br out dest
  enc=$(encoder)
  fps=${VERTICAL_FPS:-24}
  br=${VERTICAL_KBPS:-3000}
  IN=(-nostdin -hide_banner -loglevel error)
  if [ "$TEST" = 1 ]; then
    dest=(-f mp4 -movflags +faststart -t "${VERTICAL_TEST_SEC:-4}" -y "$VD/test.mp4")
    SRC=(-stream_loop -1 -i "${VERTICAL_TEST_SRC:-$REPO/meteors/meteor-2026-11-14-0207.mp4}")
  else
    IN+=(-rtsp_transport tcp)
    if [ "$SCHEME" = rtsps ] && ffmpeg -hide_banner -h demuxer=rtsp 2>/dev/null | grep -q tls_verify; then
      IN+=(-tls_verify 0)
    fi
    RTMP=$(rtmp_url) || { say "no vertical stream key in Keychain (ons-vertical)"; return 1; }
    dest=(-f flv "$RTMP")
    SRC=(-i "$(cam_url)")
  fi
  if [ -s "$LOFI" ] && [ -f "$REPO/server/music_mix.py" ]; then
    OV=3
  else
    OV=2
  fi
  VF="[0:v]scale=720:405:force_original_aspect_ratio=increase,crop=720:405,setsar=1,fps=${fps}[cam];"
  VF+="color=c=0x060814:s=720x1280:r=${fps}[bg];[bg][cam]overlay=0:268[base];"
  VF+="[${OV}:v]format=rgba[ov];[base][ov]overlay=0:0:format=auto,format=yuv420p[v]"
  VENC=(-c:v "$enc" -b:v "${br}k" -maxrate "${br}k" -bufsize "$((br * 2))k" -g $((fps * 2)) -r "$fps" -pix_fmt yuv420p)
  if [ "$enc" = libx264 ]; then
    VENC+=(-preset veryfast -tune zerolatency)
  else
    VENC+=(-realtime 1 -profile:v high)
  fi
  ffmpeg "${IN[@]}" "${SRC[@]}" "${MUS[@]}" -loop 1 -framerate "$fps" -i "$OVER" \
    -filter_complex "$VF;$AF" -map "[v]" -map "[a]" \
    "${VENC[@]}" -c:a aac -b:a 128k -ar 44100 \
    "${dest[@]}" 2> >(redact >> "$LOG") &
  FF=$!
  T0=$(date +%s)
  say "starting encoder"
}

# Keep going: reconnect, refresh overlays, honour the pause file.
LAST_OV=0
while :; do
  if [ -f "$PAUSE" ]; then
    end
    say "paused"
    sleep 20
    continue
  fi
  now=$(date +%s)
  if [ $((now - LAST_OV)) -ge 180 ]; then
    old=; [ -f "$OVER" ] && old=$(cksum "$OVER" 2>/dev/null | awk '{print $1}')
    refresh_overlay
    LAST_OV=$now
    new=$(cksum "$OVER" 2>/dev/null | awk '{print $1}')
    # ffmpeg caches the PNG, so restart only when the picture text actually changed.
    if [ -n "$old" ] && [ "$old" != "$new" ] && [ "$FF" != 0 ]; then
      log "overlay changed, restarting encoder"
      end
    fi
  fi
  if [ "$FF" = 0 ] || ! kill -0 $FF 2>/dev/null; then
    end
    if [ "$TEST" = 1 ]; then
      start
      wait $FF
      rc=$?
      FF=0
      [ $rc = 0 ] && [ -s "$VD/test.mp4" ] && { say "test OK"; exit 0; }
      say "test failed"
      exit 1
    fi
    start || sleep 10
  fi
  sleep 5
  if [ "$FF" != 0 ] && [ $(( $(date +%s) - T0 )) -gt 45 ] && ! kill -0 $FF 2>/dev/null; then
    log "encoder stopped, connecting again"
    end
    sleep 3
  fi
  [ "$(wc -c < "$LOG" 2>/dev/null || echo 0)" -gt 400000 ] && tail -n 200 "$LOG" > "$LOG.t" && mv "$LOG.t" "$LOG"
done
