#!/bin/bash
# Sunday: join the last 7 nights' 9:30 PM ET clips into one video (stream copy, almost no CPU),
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
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "$list" -c copy -movflags +faststart "$OUT/$name.mp4"
cp "$chapters" "$OUT/$name.chapters.txt"; rm -f "$list" "$chapters"
echo "built $OUT/$name.mp4 ($(du -h "$OUT/$name.mp4" | cut -f1), $pos s)"
if [ -f /etc/ons/yt-oauth.json ]; then
  python3 /home/ubuntu/ons-live/server/yt_upload.py "$OUT/$name.mp4" "$start_day" "$end_day" "$OUT/$name.chapters.txt"
else
  echo "YouTube upload not set up yet (/etc/ons/yt-oauth.json missing); video left in $OUT"
fi
# keep 4 weeks of built videos
ls -1t "$OUT"/week-*.mp4 2>/dev/null | tail -n +5 | while read -r f; do rm -f -- "$f" "${f%.mp4}.chapters.txt"; done
