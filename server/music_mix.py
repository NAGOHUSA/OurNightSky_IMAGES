#!/usr/bin/env python3
"""Prints the ffmpeg audio filter that plays lo-fi by day and ambient by night, US Eastern time.
music_mix.py DAY_START DAY_END VOLUME [now as unix time, for tests]
ffmpeg's clock `t` starts at 0 when the stream starts, so the filter adds the time of day it started at.
If daylight saving time changes during the run (next 200 days), the extra hour is added from that moment on."""
import sys, time, datetime
from zoneinfo import ZoneInfo
a, b, vol = (float(x) for x in sys.argv[1:4])
now = float(sys.argv[4]) if len(sys.argv) > 4 else time.time()
Z = ZoneInfo('America/New_York')
off = lambda u: int(datetime.datetime.fromtimestamp(u, Z).utcoffset().total_seconds())
FADE = 20  # seconds
o = off(now); start = (now + o) % 86400
clock = f't+{start:.1f}'
h = now - now % 3600
for i in range(1, 24 * 200):
    if off(h + i * 3600) != o:
        clock += f'+{off(h + i * 3600) - o}*gte(t,{h + i * 3600 - now:.0f})'.replace('+-', '-'); break
c = f'mod({clock}+86400,86400)'
day = f'clip(({c}-{a * 3600:.0f})/{FADE},0,1)*clip(({b * 3600 + FADE:.0f}-{c})/{FADE},0,1)'
fmt = 'aformat=sample_rates=44100:channel_layouts=stereo'
print(f"[1:a]{fmt},volume='{vol}*cos(PI/2*{day})':eval=frame[n];[2:a]{fmt},volume='{vol}*sin(PI/2*{day})':eval=frame[d];"
      f"[n][d]amix=inputs=2:duration=longest:normalize=0[a]")
