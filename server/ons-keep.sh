#!/bin/bash
# Hourly: keep 1-minute recordings from 9:30-9:31 PM US Eastern (for the weekly video) for 9 days,
# delete every other recording older than 2 hours. Only touches *.ts files in ~/rec.
set -u
REC=/home/ubuntu/rec; cd "$REC" || exit 0
now=$(date +%s)
for f in *.ts; do
  [ -e "$f" ] || continue
  t=$(date -u -d "${f:0:8} ${f:9:2}:${f:11:2}" +%s 2>/dev/null) || continue
  hm=$(TZ=America/New_York date -d "@$t" +%H%M)
  age=$(( now - t ))
  if [ "$hm" = 2130 ] || [ "$hm" = 2131 ]; then
    [ $age -gt $((9*86400)) ] && rm -f -- "$f"
  else
    [ $age -gt 7200 ] && rm -f -- "$f"
  fi
done
exit 0
