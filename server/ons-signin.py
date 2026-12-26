#!/usr/bin/env python3
"""One-time YouTube sign-in for ons-live.py.  usage: sudo python3 ons-signin.py client.json   (sudo: /etc/ons belongs to root)
Within about a minute of signing in, ons-live.py ends a broadcast that is over 11 h old and starts the next one.
client.json = the OAuth client file downloaded from Google Cloud (type "TVs and Limited Input devices").
Prints a code for Greg to enter at google.com/device, checks it is the right channel, and saves the sign-in to
/etc/ons/yt-live-oauth.json (readable only by the server's user). Never prints a secret."""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

CHANNEL, OUT = 'UCSkspmJPDddA9Hjt60BsWgg', '/etc/ons/yt-live-oauth.json'


def post(url, **f):
    try:
        return json.load(urllib.request.urlopen(url, urllib.parse.urlencode(f).encode(), timeout=30))
    except urllib.error.HTTPError as e:
        return json.load(e)


if not os.access(os.path.dirname(OUT), os.W_OK):
    sys.exit('Cannot save to /etc/ons. Run this with sudo.')
c = json.load(open(sys.argv[1]))
c = c.get('installed') or c.get('web') or c
d = post('https://oauth2.googleapis.com/device/code', client_id=c['client_id'], scope='https://www.googleapis.com/auth/youtube')
if 'user_code' not in d:
    sys.exit(f"Google refused: {d.get('error')} {d.get('error_description', '')}")
print(f"Open {d['verification_url']} and enter: {d['user_code']}  (good for {d['expires_in'] // 60} minutes)", flush=True)
end, wait = time.time() + d['expires_in'], d.get('interval', 5)
while time.time() < end:
    time.sleep(wait)
    t = post('https://oauth2.googleapis.com/token', client_id=c['client_id'], client_secret=c['client_secret'],
             device_code=d['device_code'], grant_type='urn:ietf:params:oauth:grant-type:device_code')
    if 'refresh_token' in t:
        break
    if t.get('error') == 'slow_down':
        wait += 5
    elif t.get('error') != 'authorization_pending':
        sys.exit(f"Sign-in stopped: {t.get('error')}")
else:
    sys.exit('The code expired; run this again.')
r = urllib.request.Request('https://www.googleapis.com/youtube/v3/channels?part=id,snippet&mine=true', headers={'Authorization': 'Bearer ' + t['access_token']})
ch = json.load(urllib.request.urlopen(r, timeout=30)).get('items', [])
if not ch or ch[0]['id'] != CHANNEL:
    sys.exit(f"That account's channel is {ch[0]['snippet']['title'] if ch else 'none'}, not Our Night Sky. Nothing saved.")
fd = os.open(OUT, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
if os.geteuid() == 0:   # ons-live.py runs as the normal user and must be able to read it
    os.fchown(fd, int(os.environ.get('SUDO_UID', 1000)), int(os.environ.get('SUDO_GID', 1000)))
with os.fdopen(fd, 'w') as f:
    json.dump({'client_id': c['client_id'], 'client_secret': c['client_secret'], 'refresh_token': t['refresh_token']}, f)
print('Signed in to', ch[0]['snippet']['title'])
