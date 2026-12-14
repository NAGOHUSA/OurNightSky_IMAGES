#!/bin/bash
# Sunday: 25 s from each of the last 7 nights at 9:30 PM ET -> a ~3 minute video under 3.7 MB (week-*.mp4),
# plus the full 2-minute-per-night version (week-*.full.mp4).
# then upload it to YouTube as a scheduled video if OAuth is set up (/etc/ons/yt-oauth.json).
set -u
REC=/home/ubuntu/rec; OUT=/home/ubuntu/weekly; mkdir -p "$OUT"
end_day=$(TZ=America/New_York date -d yesterday +%F)          # Saturday
start_day=$(TZ=America/New_York date -d "$end_day -6 days" +%F)
name="week-$start_day"
list=$(mktemp); chapters=$(mktemp); pos=0
for i in 0 1 2 3 4 5 6; do
  day=$(TZ=America/New_York date -d "$start_day +$i days" +%F)
  n=0
  for m in 30 31; do
    utc=$(date -u -d "TZ=\"America/New_York\" $day 21:$m" +%Y%m%d-%H%M)
    [ -s "$REC/$utc.ts" ] && { echo "file '$REC/$utc.ts'" >> "$list"; n=$((n+1)); }
  done
  if [ $n -gt 0 ]; then
    printf '%d:%02d %s\n' $((pos/60)) $((pos%60)) "$(date -d "$day" '+%A, %b %-d')" >> "$chapters"
    pos=$((pos + n*60))
  fi
done
if [ ! -s "$list" ]; then echo "no clips for $start_day..$end_day"; exit 0; fi
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "$list" -c copy -movflags +faststart "$OUT/$name.full.mp4"
# Upload version: 25 s from each night, 720p, small enough (< 3.6 MB) for the browser upload tool.
parts=(); i=0; : > "$chapters.up"; pos=0
while read -r line; do f=${line#file \'}; f=${f%\'}
  [[ "$f" == *-*30.ts ]] || continue   # the 9:30 PM minute of each night (local file names are UTC; ons-keep keeps :30 and :31)
  i=$((i+1)); parts+=("$f")
done < "$list"
crf=30
while :; do
  args=(); filt=""; n=0
  for f in "${parts[@]}"; do args+=(-i "$f"); filt+="[$n:v]trim=5:30,setpts=PTS-STARTPTS,scale=1280:720,fps=12[v$n];[$n:a]atrim=5:30,asetpts=PTS-STARTPTS[a$n];"; n=$((n+1)); done
  cat=""; for ((m=0;m<n;m++)); do cat+="[v$m][a$m]"; done
  nice -n 19 ffmpeg -hide_banner -loglevel error -y "${args[@]}" -filter_complex "${filt}${cat}concat=n=$n:v=1:a=1[vo][a]" \
    -map "[vo]" -map "[a]" -c:v libx264 -preset slow -crf $crf -tune stillimage -pix_fmt yuv420p -c:a aac -b:a 40k -ac 2 -movflags +faststart "$OUT/$name.mp4"
  sz=$(stat -c %s "$OUT/$name.mp4"); [ "$sz" -le 3700000 ] || [ $crf -ge 40 ] && break; crf=$((crf+2))
done
# chapters for the upload version: one per night, 25 s each
: > "$OUT/$name.chapters.txt"; k=0
for f in "${parts[@]}"; do b=$(basename "$f" .ts); t=$(date -u -d "${b:0:8} ${b:9:2}:${b:11:2}" +%s)
  printf '%d:%02d %s\n' $((k*25/60)) $((k*25%60)) "$(TZ=America/New_York date -d "@$t" '+%A, %b %-d')" >> "$OUT/$name.chapters.txt"; k=$((k+1)); done
rm -f "$list" "$chapters" "$chapters.up"
echo "built $OUT/$name.mp4 ($sz bytes, crf $crf, $n nights) and $OUT/$name.full.mp4"
# publish the upload version to the repo's "weekly" branch (single commit, force-pushed) so the Sunday upload task can fetch it
KEY=/home/ubuntu/.ssh/ons_weekly_deploy
if [ -f "$KEY" ]; then d=$(mktemp -d); cp "$OUT/$name.mp4" "$OUT/$name.chapters.txt" "$d/"
  ( cd "$d" && git init -q && git checkout -q -b weekly && git add . && git -c user.name=ons-server -c user.email=support@nagoh.us commit -qm "$name" &&
    GIT_SSH_COMMAND="ssh -i $KEY -o StrictHostKeyChecking=accept-new" git push -qf git@github.com:NAGOHUSA/OurNightSky_IMAGES.git weekly ) && echo "pushed to branch weekly"
  rm -rf "$d"; fi
if [ -f /etc/ons/yt-oauth.json ]; then
  python3 /home/ubuntu/ons-live/server/yt_upload.py "$OUT/$name.mp4" "$start_day" "$end_day" "$OUT/$name.chapters.txt"
fi
# keep 4 weeks of built videos
ls -1t "$OUT"/week-*[0-9].mp4 2>/dev/null | tail -n +5 | while read -r f; do rm -f -- "$f" "${f%.mp4}.full.mp4" "${f%.mp4}.chapters.txt"; done
