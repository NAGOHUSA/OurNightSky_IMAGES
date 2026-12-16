#!/usr/bin/env python3
"""How much of the free YouTube Data API allowance (10,000 units a day, reset 3 AM ET) the stream page has used today.
Reads the page's own meter (localStorage ons_q) from the browser profile. Read only.   usage: python3 server/ons-quota.py"""
import glob
import os
import re

D = '/home/ubuntu/snap/chromium/common/ons-profile/Default/Local Storage/leveldb/'
files = sorted((f for f in glob.glob(D + '*') if f.endswith(('.log', '.ldb'))), key=os.path.getmtime)
text = b''.join(open(f, 'rb').read() for f in files).decode('latin1')
# The older .ldb files are compressed, so a few characters inside a record can be missing.
hits = re.findall(r'"d":"(20\d\d-\d\d-\d\d)","u":(\d+)(.{0,60})', text, re.S)
if not hits:
    print('no meter reading found (the page writes one within two minutes of starting)')
else:
    day = max(h[0] for h in hits)
    u = max(int(h[1]) for h in hits if h[0] == day)
    over = [m.group(0) for h in hits if h[0] == day and (m := re.search(r'\d\d:\d\d:\d\d[^"]*', h[2]))]
    print(f'Pacific day {day}: the stream page used {u:,} units' + (f'; YouTube first said "used up" at {over[-1]} units (UTC)' if over else '; no "used up" reply'))
