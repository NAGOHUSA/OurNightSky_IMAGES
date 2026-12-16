#!/usr/bin/env python3
"""Logs public views and likes of the newest uploads to shorts/results.tsv (YouTube's own feed, no key). Run once a day.
Compare Shorts at the SAME age: `python3 shorts/results.py --report` prints views at the reading nearest 24 hours."""
import csv, datetime as dt, pathlib, re, sys, urllib.request, html
F = pathlib.Path(__file__).with_name('results.tsv')
HEAD = ['read_utc', 'video', 'published_utc', 'age_h', 'views', 'likes', 'title']
rows = list(csv.DictReader(F.open(), delimiter='\t')) if F.exists() else []
if '--report' in sys.argv:
    best = {}
    for r in rows:
        if 12 <= float(r['age_h']) <= 48 and '#Shorts' in r['title']:
            b = best.get(r['video'])
            if not b or abs(float(r['age_h']) - 24) < abs(float(b['age_h']) - 24): best[r['video']] = r
    for r in sorted(best.values(), key=lambda r: -int(r['views'])): print(f"{int(r['views']):>6} views  {r['age_h']:>5} h  {r['likes']:>3} likes  {r['title']}")
    sys.exit()
t = urllib.request.urlopen(urllib.request.Request('https://www.youtube.com/feeds/videos.xml?channel_id=UCSkspmJPDddA9Hjt60BsWgg', headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read().decode()
now = dt.datetime.now(dt.timezone.utc)
for e in t.split('<entry>')[1:]:
    g = lambda p: html.unescape(re.search(p, e)[1])
    pub = dt.datetime.fromisoformat(g('<published>(.*?)<'))
    rows.append(dict(zip(HEAD, [f'{now:%Y-%m-%d %H:%M}', g('<yt:videoId>(.*?)<'), f'{pub:%Y-%m-%d %H:%M}', f'{(now - pub).total_seconds() / 3600:.1f}', g(r'views="(\d+)'), g(r'starRating count="(\d+)'), g('<title>(.*?)<')])))
with F.open('w', newline='') as f:
    w = csv.DictWriter(f, HEAD, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(rows)
print('logged', len(t.split('<entry>')) - 1)
