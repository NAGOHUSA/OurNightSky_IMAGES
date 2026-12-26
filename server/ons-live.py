#!/usr/bin/env python3
"""Runs the channel's broadcasts through the YouTube API. Every minute, from ons-live.timer.

- Not live although the server is sending (two checks in a row): create a broadcast, attach the stream, go live.
- At the quiet times in SWITCH_AT, or after 11 hours at the latest: create the next broadcast first, then end the old one and go live on the new one, so each
  replay stays under YouTube's 12-hour archive limit. The video feed itself never stops.
- Title, description, tags, category, settings and thumbnail are copied from the broadcast before.
- Once per new broadcast: post the welcome message (live.ournightsky.us and the app) in its live chat. The API cannot pin it.
If anything fails before the next broadcast is ready, the current one is left alone.
Needs /etc/ons/yt-live-oauth.json, written by ons-signin.py. (Not yt-oauth.json: that name switches on the weekly uploader.)
State: ~/.ons-live.json   Log: journalctl -u ons-live   Try without changes: ons-live.py --dry"""
import datetime as dt
import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

AUTH = pathlib.Path(os.environ.get('ONS_AUTH', '/etc/ons/yt-live-oauth.json'))
STATE = pathlib.Path(os.environ.get('ONS_STATE', '/home/ubuntu/.ons-live.json'))
API = os.environ.get('ONS_API', 'https://www.googleapis.com')
TOKEN = os.environ.get('ONS_TOKEN_URL', 'https://oauth2.googleapis.com/token')
THUMB = os.environ.get('ONS_THUMB', 'https://i.ytimg.com')
PAUSE = float(os.environ.get('ONS_PAUSE', '5'))
MAX_AGE = 11 * 3600   # safety net; normally the times below come first
# Quiet times, Eastern (Greg, 2026-12-26). Viewers peak 9 AM to 1 PM and 6 to 10 PM. Three a day, because no gap may reach
# 12 hours. Twenty minutes off the hour and half hour on purpose: the New Year fireworks play on those.
SWITCH_AT = ((1, 20), (5, 40), (14, 40))
ET = ZoneInfo('America/New_York')
APPS = os.environ.get('ONS_APPS', 'https://raw.githubusercontent.com/NAGOHUSA/ONSLIVE/main/data/apps.json')
DRY = '--dry' in sys.argv
COPY = ('enableDvr', 'enableEmbed', 'recordFromStart', 'latencyPreference', 'closedCaptionsType', 'projection')


class ApiError(Exception):
    def __init__(self, code, reason):
        super().__init__(f'{code} {reason}')
        self.code, self.reason = code, reason


def http(method, url, body=None, headers=None):
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        raw = e.read().decode('utf8', 'replace')
        try:
            j = json.loads(raw)['error']
            reason = j if isinstance(j, str) else f"{j['errors'][0].get('reason')}: {j.get('message', '')[:160]}"
        except Exception:
            reason = 'no details'
        raise ApiError(e.code, reason) from None


class YouTube:
    def __init__(self):
        c = json.loads(AUTH.read_text())
        form = urllib.parse.urlencode({k: c[k] for k in ('client_id', 'client_secret', 'refresh_token')} | {'grant_type': 'refresh_token'})
        self.auth = {'Authorization': 'Bearer ' + json.loads(http('POST', TOKEN, form.encode()))['access_token']}

    def call(self, method, path, body=None, **q):
        h = dict(self.auth)
        if body is not None:
            h['Content-Type'] = 'application/json'
            body = json.dumps(body).encode()
        elif method == 'POST':
            body = b''
        return json.loads(http(method, f'{API}/youtube/v3/{path}?{urllib.parse.urlencode(q)}', body, h) or b'{}')

    def broadcasts(self, **q):
        return self.call('GET', 'liveBroadcasts', part='id,snippet,status,contentDetails', maxResults=50, **q).get('items', [])


def stamp(t):
    return dt.datetime.fromisoformat(t.replace('Z', '+00:00')).timestamp()


def remember(yt, b, s):
    """Keep what the next broadcast needs, read from the one that is live now."""
    s['id'], s['stream'] = b['id'], b['contentDetails'].get('boundStreamId') or s.get('stream')
    s['since'] = stamp(b['snippet']['actualStartTime']) if b['snippet'].get('actualStartTime') else s.get('since', time.time())
    v = yt.call('GET', 'videos', part='snippet', id=b['id']).get('items')
    sn = v[0]['snippet'] if v else b['snippet']
    s['meta'] = {'title': sn['title'], 'description': sn.get('description', ''), 'tags': sn.get('tags', []),
                 'categoryId': sn.get('categoryId', '28'), 'settings': {k: b['contentDetails'][k] for k in COPY if k in b['contentDetails']}}


def sending(yt, s):
    """ID of the stream YouTube is receiving right now, or None."""
    act = [x['id'] for x in yt.call('GET', 'liveStreams', part='id,status', mine='true', maxResults=50).get('items', [])
           if x['status']['streamStatus'] == 'active']
    return s['stream'] if s.get('stream') in act else (act[0] if act else None)


def thumbnail(yt, old, new):
    for name in ('maxresdefault', 'sddefault', 'hqdefault'):
        try:
            img = http('GET', f'{THUMB}/vi/{old}/{name}.jpg')
        except ApiError:
            continue
        if 5000 < len(img) < 2_000_000:
            http('POST', f'{API}/upload/youtube/v3/thumbnails/set?videoId={new}&uploadType=media', img, yt.auth | {'Content-Type': 'image/jpeg'})
            return


def prepare(yt, s, stream):
    """A broadcast that is ready to go live on this stream: the one we already made, or a new one."""
    if s.get('next'):
        got = yt.broadcasts(id=s['next'])
        if got and got[0]['status']['lifeCycleStatus'] in ('created', 'ready'):
            if got[0]['contentDetails'].get('boundStreamId') != stream:
                yt.call('POST', 'liveBroadcasts/bind', id=s['next'], part='id', streamId=stream)
            return s['next']
        s.pop('next')
    if time.time() - s.get('made', 0) < 600:
        raise RuntimeError('made a broadcast less than 10 minutes ago; waiting before making another')
    m = s['meta']
    now = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    b = yt.call('POST', 'liveBroadcasts', part='id,snippet,status,contentDetails', body={
        'snippet': {'title': m['title'], 'description': m['description'], 'scheduledStartTime': now},
        'status': {'privacyStatus': 'public', 'selfDeclaredMadeForKids': False},
        'contentDetails': m['settings'] | {'enableAutoStart': True, 'enableAutoStop': False, 'monitorStream': {'enableMonitorStream': False}}})
    s['next'], s['made'] = b['id'], time.time()
    save(s)
    yt.call('POST', 'liveBroadcasts/bind', id=b['id'], part='id', streamId=stream)
    # Nice to have: a failure here must not keep the channel dark.
    for what, fn in (('tags', lambda: yt.call('PUT', 'videos', part='snippet', body={'id': b['id'], 'snippet': {
                         k: m[k] for k in ('title', 'description', 'tags', 'categoryId')}})),
                     ('thumbnail', lambda: thumbnail(yt, s['id'], b['id']))):
        try:
            fn()
        except Exception as e:
            print(f'could not copy {what}:', e)
    return b['id']


def bounce(s):
    """Stop and start the feed. YouTube can sit on "Preparing stream" for ever when a broadcast is attached to a feed that is
    already running (seen Dec 15 and Dec 26, 2026); a fresh connection clears it. Only ever called while nothing is live."""
    if time.time() - s.get('bounced', 0) < 240:
        return False
    s['bounced'] = time.time()
    save(s)
    print('YouTube is stuck on "Preparing stream": restarting the feed')
    subprocess.run(['sudo', '-n', 'systemctl', 'stop', 'ons-stream'], timeout=90, check=False)
    time.sleep(3 * PAUSE)
    subprocess.run(['sudo', '-n', 'systemctl', 'start', 'ons-stream'], timeout=60, check=True)
    return True


def go_live(yt, s, new):
    begun = time.time()
    for n in range(36):
        b = yt.broadcasts(id=new)
        state = b[0]['status']['lifeCycleStatus'] if b else 'missing'
        if state == 'live':
            s.pop('next', None)
            remember(yt, b[0], s)
            print(f'LIVE after {time.time() - begun:.0f} s: https://youtu.be/{new}')
            return
        if state in ('ready', 'testing') and n % 3 == 0:
            try:
                yt.call('POST', 'liveBroadcasts/transition', id=new, part='id,status', broadcastStatus='live')
            except ApiError as e:
                print(f'going live, {state}:', e)
        if n == 5:
            bounce(s)
        time.sleep(PAUSE)
    raise RuntimeError(f'{new} did not go live (last state: {state}); trying again next minute')


def welcome():
    """Chat text, 200 characters at most. The app wording follows the same flag as the website (on once Google Play has the app)."""
    try:
        app = 'free iPhone and Android app there' if json.loads(http('GET', APPS)).get('android') is True else 'free iPhone app there (Android coming soon!)'
    except Exception:
        app = 'free app there'
    return ('\U0001F52D More night sky fun with Greg & Sam: live.ournightsky.us \U0001F4F1 Get our ' + app
            + ', play along and track comets. \U0001F3EB Teachers, put your class on the map!')


def greet(yt, b, s):
    """Post the welcome message once per broadcast. A failure here must never disturb the stream."""
    if 'greeted' not in s:   # first run of this version: this broadcast already has its message, pinned by hand
        s['greeted'] = b['id']
    chat = b['snippet'].get('liveChatId')
    if DRY or s['greeted'] == b['id'] or not chat:
        return
    if s.get('greet_for') != b['id']:
        s['greet_for'], s['greet_tries'] = b['id'], 0
    s['greet_tries'] += 1
    try:
        yt.call('POST', 'liveChat/messages', part='snippet', body={'snippet': {
            'liveChatId': chat, 'type': 'textMessageEvent', 'textMessageDetails': {'messageText': welcome()}}})
        s['greeted'] = b['id']
        print('posted the welcome message in live chat')
    except ApiError as e:    # YouTube said no: try again next minute, three times in all
        print('welcome message:', e)
        if s['greet_tries'] >= 3:
            s['greeted'] = b['id']
    except Exception as e:   # no clear answer, so it may have been posted: never risk posting it twice
        print('welcome message, no clear answer:', e)
        s['greeted'] = b['id']


def quiet_time(since, now):
    """True in the 45 minutes after one of the switch times, unless this broadcast is under 2 hours old."""
    if now - since < 2 * 3600:
        return False
    d = dt.datetime.fromtimestamp(now, ET)
    return any(0 <= now - d.replace(hour=h, minute=m, second=0, microsecond=0).timestamp() < 45 * 60 for h, m in SWITCH_AT)


def save(s):
    tmp = STATE.with_suffix('.tmp')
    tmp.write_text(json.dumps(s))
    tmp.replace(STATE)


def step(yt, s):
    live = [b for b in yt.broadcasts(broadcastStatus='active', broadcastType='all') if b['status']['lifeCycleStatus'] in ('live', 'liveStarting')]
    # Only the 24/7 stream is ours to manage: ignore a broadcast on any other stream key.
    mine = [b for b in live if not s.get('stream') or b['contentDetails'].get('boundStreamId') in (None, s['stream'])]
    if mine:
        b = max(mine, key=lambda x: x['snippet'].get('actualStartTime', ''))
        s['dark'] = 0
        if b['status']['lifeCycleStatus'] != 'live':
            if DRY:
                return 'starting'
            go_live(yt, s, b['id'])
            return 'back live'
        remember(yt, b, s)
        age = time.time() - s['since']
        if age < MAX_AGE and not quiet_time(s['since'], time.time()):
            greet(yt, b, s)
            return f"live {b['id']}, {age / 3600:.1f} h"
        if DRY:
            return 'would start the next broadcast now'
        stream = sending(yt, s)
        if not stream:
            return 'due for the next broadcast, but YouTube is not receiving video; leaving it alone'
        print(f"{b['id']} has run {age / 3600:.1f} h; starting the next broadcast")
        new = prepare(yt, s, stream)
        yt.call('POST', 'liveBroadcasts/transition', id=b['id'], part='id', broadcastStatus='complete')
        go_live(yt, s, new)
        return 'started the next broadcast'
    stream = sending(yt, s)
    if not stream:
        return 'not live, and YouTube is receiving no video (ons-stream restarts itself)'
    s['dark'] = s.get('dark', 0) + 1
    if s['dark'] < 2:
        return 'sending but not live; checking once more'
    if not s.get('meta'):
        return 'not live, and no earlier broadcast to copy the title from'
    if DRY:
        return 'would create a broadcast and go live'
    print('sending but not live: creating a broadcast')
    go_live(yt, s, prepare(yt, s, stream))
    s['dark'] = 0
    return 'back live'


def main():
    if not AUTH.exists():
        return
    s = json.loads(STATE.read_text()) if STATE.exists() else {}
    try:
        s['status'] = step(YouTube(), s)
    except Exception as e:   # leave things as they are and look again next minute
        s['status'] = f'problem: {e}'
    s['checked'] = time.strftime('%F %T UTC', time.gmtime())
    if not s['status'].startswith('live') or DRY:
        print(s['status'])
    if not DRY:
        save(s)


if __name__ == '__main__':
    main()
