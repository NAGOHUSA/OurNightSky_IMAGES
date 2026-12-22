#!/bin/bash
# Our Night Sky: puts Greg's Wyze sky camera on the live stream. Run on the Mac mini, in Terminal:
#   bash ~/Downloads/skycam_setup.sh CAMERA-IP
# It asks for the camera's stream username and password (made in the Wyze app). The password goes into the Mac's Keychain, nowhere else.
# Pause: create a file named SKYCAM_PAUSE in ~/Movies/OurNightSkyStream. Status: skycam.status in the same folder.
CAM=$1; SERVER=${ONS_SERVER:-ubuntu@129.80.80.194}; DIR="$HOME/Movies/OurNightSkyStream"; SC="$DIR/skycam"
say(){ printf '\n%s\n' "$*"; }; stop(){ say "STOPPED: $*"; exit 1; }
[ -n "$CAM" ] || stop "add the camera's address at the end, for example: bash ~/Downloads/skycam_setup.sh 192.168.1.50"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
command -v ffmpeg >/dev/null || stop "ffmpeg is missing. Tell Claude."
mkdir -p "$SC" || stop "could not make the folder $SC"

say "1 of 4: looking for the camera..."
PORT=; for p in 322 554; do nc -z -w 5 "$CAM" $p 2>/dev/null && { PORT=$p; break; }; done
[ -n "$PORT" ] || stop "this Mac cannot reach the camera at $CAM. They may be on two different networks, or RTSP is off in the Wyze app. Tell Claude: camera not reachable."
[ $PORT = 322 ] && SCHEME=rtsps || SCHEME=rtsp
echo "Found it."

say "2 of 4: the camera's stream username and password (NOT your Wyze login)."
CU=; [ -f "$SC/skycam.conf" ] && CU=$(. "$SC/skycam.conf"; printf %s "$CU"); again=
if [ -n "$CU" ] && security find-generic-password -a "$CU" -s ons-skycam >/dev/null 2>&1; then
  printf 'Use the ones you typed last time? Press Return for yes, or type n: '; read -r again; case $again in n|N|no|No) CU=;; esac
else CU=; fi
if [ -z "$CU" ]; then
printf 'Username: '; read -r CU; [ -n "$CU" ] || stop "no username typed."
echo "Now the password, twice. Nothing shows while you type; that is normal."
security add-generic-password -U -a "$CU" -s ons-skycam -w || stop "the password was not saved."
fi
printf 'CAM=%q\nPORT=%q\nSCHEME=%q\nCU=%q\nSERVER=%q\n' "$CAM" "$PORT" "$SCHEME" "$CU" "$SERVER" > "$SC/skycam.conf"; chmod 600 "$SC/skycam.conf"

cat > "$SC/skycam_relay.sh" <<'RELAY'
#!/bin/bash
# Pictures from the Wyze sky camera for the stream. Day: one frame every 10 s, sent every 30 s.
# Night (from dark to 5 AM Eastern, METEOR WATCH): every video frame is used. lagfun keeps bright spots glowing and fading, so a meteor
# that lasts half a second is still in the picture that goes out, every 2 s. dilation thickens thin streaks so they survive the small window. Reconnects by itself.
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
SC="$(cd "$(dirname "$0")" && pwd)"; . "$SC/skycam.conf"; OUT="$SC/live.jpg"; LOG="$SC/skycam.log"; ST="$SC/../skycam.status"
enc(){ perl -pe 'chomp; s/([^A-Za-z0-9._~-])/sprintf("%%%02X",ord($1))/ge'; }
url(){ printf '%s://%s:%s@%s:%s/stream0' "$SCHEME" "$(printf %s "$CU" | enc)" "$(security find-generic-password -a "$CU" -s ons-skycam -w | enc)" "$CAM" "$PORT"; }
age(){ perl -e '@s=stat($ARGV[0]); print @s ? time-$s[9] : 99999' "$OUT"; }
mtime(){ perl -e '@s=stat($ARGV[0]); print $s[9]' "$1"; }
FF=0; IN=(ffmpeg -nostdin -hide_banner -loglevel error -rtsp_transport tcp)
# The camera makes its own certificate, which ffmpeg 9 refuses by default. The link stays encrypted; only the "who signed this" check is off (home network).
[ "$SCHEME" = rtsps ] && ffmpeg -hide_banner -h demuxer=rtsp 2>/dev/null | grep -q tls_verify && IN+=(-tls_verify 0)

if [ "$1" = test ]; then
  T="$SC/test.jpg"; rm -f "$T"; "${IN[@]}" -skip_frame nokey -i "$(url)" -an -frames:v 1 -vf scale=1056:-2 -q:v 4 -y "$T" 2> "$SC/test.txt" & p=$!
  for i in $(seq 40); do kill -0 $p 2>/dev/null || break; sleep 1; done; kill -9 $p 2>/dev/null; sed -E 's#://[^@]*@#://***@#g' "$SC/test.txt" > "$SC/test.log"; rm -f "$SC/test.txt"
  [ -s "$T" ] && exit 0
  grep -qi '401\|unauthor' "$SC/test.log" && exit 2; [ -s "$SC/test.log" ] || echo "no answer in 40 seconds" > "$SC/test.log"; exit 1
fi
[ -f "$SC/relay.pid" ] && ps -p "$(cat "$SC/relay.pid")" -o args= 2>/dev/null | grep -q skycam_relay && { echo "The sky camera relay is already running."; exit 0; }
echo $$ > "$SC/relay.pid"
end(){ [ "$FF" != 0 ] && kill -9 $FF 2>/dev/null; FF=0; }
trap 'end; rm -f "$SC/relay.pid"; exit 0' INT TERM HUP EXIT
# dark enough? From when the Sun is 7 degrees down over Middle Georgia until 5 AM, so it follows the seasons
night(){ [ -n "$NIGHT" ] && return "$NIGHT"; local h; h=$(TZ=America/New_York date ${NOW:+-d @$NOW} +%H); [ "$h" -ge 12 ] || [ "$h" -lt 5 ] || return 1
  perl -e '$t=shift||time;$r=3.14159265/180;$n=$t/86400+2440587.5-2451545;$g=(357.528+.9856003*$n)*$r;$l=(280.46+.9856474*$n+1.915*sin($g)+.02*sin(2*$g))*$r;$e=23.439*$r;$d=atan2(sin($e)*sin($l),sqrt(1-(sin($e)*sin($l))**2));$a=atan2(cos($e)*sin($l),cos($l));$H=(280.46062+360.98564737*$n-83.6)*$r-$a;$s=sin(32.8*$r)*sin($d)+cos(32.8*$r)*cos($d)*cos($H);exit($s<sin(-7*$r)?0:1)' "$NOW"; }
start(){ if night; then N=1; V=(-i "$(url)" -an -vf "scale=1056:-2,format=gbrp,lagfun=decay=0.985,fps=1/2,dilation,dilation,format=yuvj420p"); else N=0; V=(-skip_frame nokey -i "$(url)" -an -vf fps=1/10,scale=1056:-2); fi
  "${IN[@]}" "${V[@]}" -q:v 4 -update 1 -atomic_writing 1 -y "$OUT" 2> >(sed -E 's#://[^@]*@#://***@#g' >> "$LOG") & FF=$!; T0=$(date +%s); }
SSH="ssh -o BatchMode=yes -o ConnectTimeout=10 -o ControlMaster=auto -o ControlPath=/tmp/ons-skycam-ssh -o ControlPersist=60 ${KEY:+-i $KEY}"; last=
while :; do
  if [ -f "$SC/../SKYCAM_PAUSE" ]; then end; echo "$(date) paused" > "$ST"; sleep 20; continue; fi
  # dark or 5 AM: change between day and night pictures
  if [ "$FF" != 0 ]; then night && w=1 || w=0; [ $w = $N ] || end; fi
  # not running, or no new picture for 90 s: connect again
  if [ "$FF" = 0 ] || ! kill -0 $FF 2>/dev/null; then end; start; elif [ $(( $(date +%s)-T0 )) -gt 90 ] && [ "$(age)" -gt 90 ]; then echo "$(date) no picture, connecting again" >> "$LOG"; end; sleep 5; start; fi
  if [ $N = 1 ]; then sleep 2; else sleep "${EVERY:-30}"; fi
  if [ "$(age)" -lt 90 ]; then t=$(mtime "$OUT")
    if [ "$t" != "$last" ] && $SSH "$SERVER" "cat > skycam/new.jpg && mv skycam/new.jpg skycam/live.jpg && echo '{\"t\":$t,\"f\":$N}' > skycam/new.json && mv skycam/new.json skycam/live.json" < "$OUT" 2>>"$LOG"; then last=$t; echo "$(date) OK, picture sent" > "$ST"
    else echo "$(date) could not reach the stream server" > "$ST"; fi
  else echo "$(date) waiting for the camera" > "$ST"; fi
  [ "$(wc -c < "$LOG" 2>/dev/null || echo 0)" -gt 500000 ] && tail -n 200 "$LOG" > "$LOG.t" && mv "$LOG.t" "$LOG"
done
RELAY

say "3 of 4: taking a test picture (up to 40 seconds)..."
bash "$SC/skycam_relay.sh" test; r=$?
[ $r = 2 ] && stop "the camera said the username or password is wrong. Run this again."
[ $r = 0 ] || stop "connected, but no picture came. Paste this to Claude (it holds no password): $(ffmpeg -version 2>/dev/null | head -1 | cut -c1-30) | $(tail -n 4 "$SC/test.log" | cut -c1-300)"
echo "Got it. Opening the picture so you can check it shows the sky and nothing private."; open "$SC/test.jpg"
printf 'Put this camera on the public live stream? Type y for yes: '; read -r ok
case $ok in y|Y|yes|Yes|YES) ;; *) stop "nothing was sent anywhere.";; esac

say "4 of 4: connecting to the stream server..."
found=
for k in "$HOME/Downloads/ssh-key-2026-12-14.key" "$DIR"/*.key "$DIR"/seestar/*.key ""; do
  [ -z "$k" ] || [ -f "$k" ] || continue
  if ssh -o BatchMode=yes -o ConnectTimeout=10 ${k:+-i "$k"} "$SERVER" 'mkdir -p skycam' 2>/dev/null; then found=1; [ -n "$k" ] && printf 'KEY=%q\n' "$k" >> "$SC/skycam.conf"; break; fi
done
[ -n "$found" ] || stop "could not sign in to the stream server. Tell Claude: server sign-in failed."

# Terminal starts it, because macOS lets Terminal (not background jobs) reach devices on the home network
printf '#!/bin/bash\nnohup bash "%s/skycam_relay.sh" >/dev/null 2>&1 &\nsleep 2; exit 0\n' "$SC" > "$SC/start-skycam.command"; chmod +x "$SC/start-skycam.command"
PL="$HOME/Library/LaunchAgents/us.ournightsky.skycam.plist"; mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PL" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict><key>Label</key><string>us.ournightsky.skycam</string><key>RunAtLoad</key><true/>
<key>ProgramArguments</key><array><string>/usr/bin/open</string><string>-g</string><string>-a</string><string>Terminal</string><string>$SC/start-skycam.command</string></array></dict></plist>
PLIST
# an older copy may take up to 45 s to finish its nap and quit; the new one must not start before that
if [ -f "$SC/relay.pid" ]; then old=$(cat "$SC/relay.pid")
  if ps -p "$old" -o args= 2>/dev/null | grep -q skycam_relay; then echo "Stopping the older copy (up to 45 seconds)..."; kill "$old"; for i in $(seq 45); do kill -0 "$old" 2>/dev/null || break; sleep 1; done; fi
  rm -f "$SC/relay.pid"; fi
launchctl unload "$PL" 2>/dev/null; launchctl load "$PL"
echo "Waiting for the first picture to reach the server..."
rm -f "$DIR/skycam.status"
for i in $(seq 30); do sleep 5; grep -q OK "$DIR/skycam.status" 2>/dev/null && { say "DONE. The sky camera is sending pictures. Tell Claude: sky camera done."; exit 0; }; done
stop "set up, but no picture has reached the server yet. Tell Claude what this says: $(cat "$DIR/skycam.status" 2>/dev/null)"
