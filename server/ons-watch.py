#!/usr/bin/env python3
"""Keeps the channel live. Run every 2 minutes by ons-watch.timer.

1. Dark check: ffmpeg can be sending happily while YouTube shows nothing (Dec 15, 2026: the stream reconnected while the old
   broadcast was still closing, and no new one started). If YouTube says "not live" twice in a row, reconnect cleanly.
2. 11-hour cycle, counted per YouTube broadcast, not per service start: quick restarts continue the same broadcast, and
   YouTube only archives broadcasts under 12 hours.
A clean reconnect = stop, wait GAP seconds so YouTube closes the old broadcast, start.
Only a page that clearly says "not live" counts. Errors and odd pages are ignored, so a YouTube hiccup never cuts the stream."""
import json
import pathlib
import re
import subprocess
import time
import urllib.request

URL = 'https://www.youtube.com/channel/UCSkspmJPDddA9Hjt60BsWgg/live'
STATE = pathlib.Path('/home/ubuntu/.ons-watch.json')
GAP, MAX_AGE, GRACE = 180, 11 * 3600, 300


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout.strip()


def check():
    """('live', video id), ('dark', None) or ('unknown', None)"""
    req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0', 'Accept-Language': 'en-US'})
    try:
        h = urllib.request.urlopen(req, timeout=25).read().decode('utf8', 'replace')
    except Exception as e:
        print('check failed:', e)
        return 'unknown', None
    if '"isLive":true' in h:
        m = re.search(r'"currentVideoEndpoint":.{0,600}?"videoId":"([\w-]{11})"', h, re.S) or re.search(r'"videoId":"([\w-]{11})"', h)
        return 'live', m and m.group(1)
    if 'rel="canonical" href="https://www.youtube.com/channel/UC' in h:
        return 'dark', None
    return 'unknown', None


def reconnect(why, s):
    print('RECONNECT:', why, flush=True)
    subprocess.run(['sudo', 'systemctl', 'stop', 'ons-stream'])
    time.sleep(GAP)
    subprocess.run(['sudo', 'systemctl', 'start', 'ons-stream'])
    s.update(last=time.time(), dark=0)


def main():
    s = json.loads(STATE.read_text()) if STATE.exists() else {}
    now = time.time()
    if sh('systemctl', 'is-active', 'ons-stream') != 'active':
        print('service is not running; systemd handles that')
        return
    started = int(sh('systemctl', 'show', 'ons-stream', '-p', 'ActiveEnterTimestampMonotonic', '--value')) / 1e6
    up = float(pathlib.Path('/proc/uptime').read_text().split()[0]) - started
    st, vid = check()
    if st == 'live':
        s.update(dark=0, fixes=0)
        if vid and vid != s.get('id'):
            s.update(id=vid, since=now - min(up, GRACE))
            print('new broadcast', vid)
        if now - s.get('since', now) > MAX_AGE:
            reconnect(f"broadcast {s.get('id')} reached 11 hours", s)
    elif st == 'dark' and up > GRACE:
        s['dark'] = s.get('dark', 0) + 1
        print('YouTube shows no live stream, check', s['dark'])
        # 3 quick tries, then one every 30 minutes
        if s['dark'] >= 2 and now - s.get('last', 0) > (600 if s.get('fixes', 0) < 3 else 1800):
            s['fixes'] = s.get('fixes', 0) + 1
            reconnect('sending, but not live on YouTube', s)
    s['status'] = st
    s['checked'] = time.strftime('%F %T UTC', time.gmtime())
    STATE.write_text(json.dumps(s))


main()
