#!/usr/bin/env python3
"""Runs the channel's broadcasts through the YouTube API. Every minute, from ons-live.timer.

- Not live although the server is sending (two checks in a row): create a broadcast, attach the stream, go live.
- At the quiet times in SWITCH_AT, or after 11 hours at the latest: create the next broadcast first, then end the old one and go live on the new one, so each
  replay stays under YouTube's 12-hour archive limit. The video feed itself never stops.
- Title, description, tags, category, settings and thumbnail are copied from the broadcast before.
- Once per Eastern date, the first new broadcast at or after 1:20 AM ET gets that date's prepared title and thumbnail from
  thumbs/live/next/ (plan.json plus <date>.jpg), if a nightly job has put them there (Greg, 2027-01-02). Otherwise it copies as before.
- Once per new broadcast: post the welcome message (live.ournightsky.us and the app) in its live chat. The API cannot pin it.
- After a broadcast ends: the replay gets its own title and picture (REPLAY and the date, no LIVE), see replays(). It stays public.
If anything fails before the next broadcast is ready, the current one is left alone.
Needs /etc/ons/yt-live-oauth.json, written by ons-signin.py. (Not yt-oauth.json: that name switches on the weekly uploader.)
State: ~/.ons-live.json   Log: journalctl -u ons-live   Try without changes: ons-live.py --dry"""
import datetime as dt
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

# Public YouTube playlist "Live Stream Replays": every finished public replay is added here. Empty = do not add.
REPLAY_PLAYLIST = os.environ.get('ONS_REPLAY_PLAYLIST', 'PLUbfG3asF5V4')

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
PLAY = os.environ.get('ONS_PLAY', 'https://ons-play.round-surf-f7de.workers.dev')
LOCAL_JS = pathlib.Path(os.environ.get('ONS_LOCAL_JS', str(pathlib.Path(__file__).resolve().parent.parent / 'local.js')))   # server only: the samkey
DRY = '--dry' in sys.argv
PICS = pathlib.Path(__file__).resolve().parent.parent / 'thumbs' / 'replay'   # made by thumbs/make_replay.py

# Live titles stay short (Greg, 2026-12-29): "<event> Tonight <emoji> Night Sky Live Cam 24/7" and nothing after it, about 55 characters.
# ons-live.py copies the title of the broadcast before, so a long title written on YouTube (daily refresh, quiz switch, by hand) used to
# carry on to every later broadcast. Now each new broadcast gets the short form, and the live one is shortened too if it grows long.
LIVE_TAIL = 'Night Sky Live Cam 24/7'
LIVE_MAX = 60          # hard cap, characters as YouTube counts them (an emoji counts twice)
LIVE_FALLBACK = 'Night Sky Tonight 🔭 ' + LIVE_TAIL
LIVE_FORM = re.compile(r"^(.{2,40}?) Tonight(?: (\S+))? " + LIVE_TAIL + '$')
LEAD_WORDS = {'a', 'an', 'the', 'last', 'first', 'quarter', 'bright', 'full', 'half', 'new', 'big', 'great', 'waxing', 'waning'}
LIVE_EMOJI = re.compile('[\u2190-\u21FF\u2300-\u23FF\u2600-\u27BF\U0001F000-\U0001FAFF]\uFE0F?')


def yt_len(t):
    """Title length as YouTube counts it: UTF-16 units, so an emoji such as 🌗 counts as 2."""
    return len(t.encode('utf-16-le')) // 2


def live_title(title):
    """The short live title for a copied or current one. A title already in the short form and within the cap stays as it is."""
    title = ' '.join((title or '').split())
    m = LIVE_FORM.match(title)
    if m and yt_len(title) <= LIVE_MAX and not LIVE_EMOJI.search(m[1]) and (not m[2] or LIVE_EMOJI.fullmatch(m[2])):
        return title
    head = re.split(r'\s+Tonight\b', title, maxsplit=1, flags=re.I)[0] if re.search(r'\sTonight\b', title, re.I) else title
    if head == title:   # no "Tonight": the event is the text before the first emoji, "|" or the channel words
        cut = [x.start() for x in (LIVE_EMOJI.search(title), re.search(r'\s\|\s|\bNight Sky\b|\bLive Cam\b', title)) if x]
        head = title[:min(cut)] if cut else ''
    event = LIVE_EMOJI.sub('', head)
    event = re.sub(r'\b(countdown|live|now)\b', '', event, flags=re.I)
    event = ' '.join(event.split()).strip(' :,|-&')
    emoji = LIVE_EMOJI.search(title[len(head):]) or LIVE_EMOJI.search(title)
    if not event or len(event) < 3 or 'replay' in title.lower():
        return LIVE_FALLBACK
    tail = f" Tonight{(' ' + emoji[0]) if emoji else ''} {LIVE_TAIL}"
    words, dropped = event.split(), False
    while len(words) > 2 and (yt_len(' '.join(words) + tail) > LIVE_MAX or (dropped and words[0].lower() in LEAD_WORDS)):
        if words[0].lower() in LEAD_WORDS:   # keep the subject: drop a leading "Last", "Bright"... (and "Quarter" after "Last")
            words, dropped = words[1:], True
        else:
            words = words[:-1]
    new = ' '.join(words) + tail
    return new if len(words[0]) >= 3 and yt_len(new) <= LIVE_MAX else LIVE_FALLBACK


# Quadrantids 2027: new broadcasts from Jan 3, 2:40 PM ET through the early hours of Jan 4.
QUAD_LIVE_TITLE = 'Quadrantid Meteor Shower Tonight ☄️ Night Sky Live Cam 24/7'
QUAD_LIVE_FROM = dt.datetime(2027, 1, 3, 14, 40, tzinfo=ET).timestamp()
QUAD_LIVE_UNTIL = dt.datetime(2027, 1, 4, 5, 40, tzinfo=ET).timestamp()


def scheduled_live_title(title, now=None, early=0):
    now = time.time() if now is None else now
    if QUAD_LIVE_FROM - early <= now < QUAD_LIVE_UNTIL - early:
        return QUAD_LIVE_TITLE
    if now >= QUAD_LIVE_UNTIL - early and title == QUAD_LIVE_TITLE:
        return LIVE_FALLBACK
    return live_title(title)


# 2,000 subscribers (Greg, 2027-01-01): one new main broadcast gets the celebration title.
SUBS2K_LIVE_TITLE = '2,000 Subscribers Tonight 🎉 Night Sky Live Cam 24/7'
SUBS2K_URL = 'https://ons-supporters.round-surf-f7de.workers.dev/api/milestone'


def subscriber_live_title(s, title):
    """Optional celebration title. Any failure leaves the normal title and never stops a broadcast."""
    try:
        if title == QUAD_LIVE_TITLE:
            return title
        normal = live_title(LIVE_FALLBACK) if title == SUBS2K_LIVE_TITLE else title
        if s.get('subs2k_title') or DRY or s.get('dark', 0) >= 2:
            return normal
        now = time.time()
        day = dt.datetime.fromtimestamp(now, ET).date()
        if day in (dt.date(2027, 1, 3), dt.date(2027, 1, 4)) and 'quadrantid' in title.lower():
            return normal
        req = urllib.request.Request(SUBS2K_URL, headers={'User-Agent': 'ons-live/1', 'Accept': 'application/json'})
        with urllib.request.urlopen(req, timeout=3) as r:
            d = json.loads(r.read().decode('utf-8'))
        if d.get('subs2k') is True:
            at = dt.datetime.fromisoformat(d['at'].replace('Z', '+00:00')).timestamp()
            if -60 <= now - at < 48 * 3600 and 'replay' not in (s.get('meta') or {}).get('title', '').lower():
                return SUBS2K_LIVE_TITLE
        return normal
    except Exception as e:
        print('could not check subscriber celebration title:', type(e).__name__)
        return live_title(LIVE_FALLBACK) if title == SUBS2K_LIVE_TITLE else title


# Overnight live refresh (Greg, 2027-01-02): the daily title and thumbnail change moves to the 1:20 AM ET switch, not 6:24 AM.
# A nightly job on the box renders thumbs/live/next/<YYYY-MM-DD>.jpg and writes that date into thumbs/live/next/plan.json:
#   {"2027-01-03": {"title": "Venus Before Dawn Tonight 🌅 Night Sky Live Cam 24/7", "thumb": "2027-01-03.jpg"}}
# Nothing is rendered on the server. Any problem here falls back to copying the broadcast before, and never stops a switch.
NEXT_DIR = pathlib.Path(os.environ.get('ONS_LIVE_NEXT', str(pathlib.Path(__file__).resolve().parent.parent / 'thumbs' / 'live' / 'next')))


def prepared_live(s, now=None):
    """That Eastern date's prepared title and thumbnail, or None. Only from 1:20 AM ET, and only once per date."""
    try:
        now = time.time() if now is None else now
        d = dt.datetime.fromtimestamp(now, ET)
        if (d.hour, d.minute) < (1, 20):
            return None
        day = d.date().isoformat()
        if s.get('daily_refresh') == day:
            return None
        item = json.loads((NEXT_DIR / 'plan.json').read_text()).get(day)
        if not isinstance(item, dict):
            return None
        title = ' '.join(str(item.get('title', '')).split())
        if not title or live_title(title) != title or 'replay' in title.lower():
            print(f'prepared live title for {day} is not in the short form; copying instead')
            title = ''
        if title and d.month == 1 and d.day > 1 and 'new year' in title.lower():
            title = ''   # New Year wording never after Jan 1
        pic = None
        name = pathlib.Path(str(item.get('thumb') or f'{day}.jpg')).name
        f = NEXT_DIR / name
        if f.is_file():
            data = f.read_bytes()
            if 5000 < len(data) < 2_000_000 and data[:2] == b'\xff\xd8':
                pic = data
        if not title and not pic:
            return None
        return {'date': day, 'title': title, 'thumb': pic}
    except FileNotFoundError:
        return None
    except Exception as e:
        print('could not read the prepared live refresh:', type(e).__name__)
        return None


def set_prepared_thumb(yt, vid, pic):
    http('POST', f'{API}/upload/youtube/v3/thumbnails/set?videoId={vid}&uploadType=media', pic, yt.auth | {'Content-Type': 'image/jpeg'})


def shorten_live(yt, b, s):
    """Shorten the title of the live broadcast if it breaks the rule. Title only; description, tags and category stay. Never raises."""
    try:
        title = s.get('meta', {}).get('title', '')
        short = live_title(title)
        if not title or short == title or 'replay' in title.lower():
            return
        key = b['id'] + '|' + title
        if time.time() - s.get('short_try', {}).get(key, 0) < 1800:   # failed before: try again in 30 minutes
            return
        if DRY:
            print(f'would shorten live title to: {short}')
            return
        v = yt.call('GET', 'videos', part='snippet', id=b['id']).get('items')
        if not v:
            return
        sn = v[0]['snippet']
        keep = {k: sn[k] for k in ('title', 'description', 'tags', 'categoryId') if k in sn}
        yt.call('PUT', 'videos', part='snippet', body={'id': b['id'], 'snippet': keep | {'title': short}})
        s['meta']['title'] = short
        print(f'live title shortened: {title!r} -> {short!r}')
    except Exception as e:
        s.setdefault('short_try', {})[b['id'] + '|' + s.get('meta', {}).get('title', '')] = time.time()
        print('could not shorten the live title:', e)
REPLAYS_FROM = '2026-12-26T15:00:00Z'   # the first run also looks after the replays since then (Greg, 2026-12-28)
COPY = ('enableDvr', 'enableEmbed', 'recordFromStart', 'latencyPreference', 'closedCaptionsType', 'projection')
# Titles for the replays from before the switch times (Greg said yes, 2026-12-28). Done once; their pictures stay.
OLD_TITLES = {'zluIOgcEd3o': 'Night Sky Replay, Dec 13 Overnight: Comets, Voyager & Roman Telescope',
              'pPdMh-vF80g': 'Night Sky Replay, Dec 13 Daytime: Space Weather, Comets & Voyager',
              'swlsUl6A96c': 'Night Sky Replay, Dec 13 Evening: Geminid Night, Comets & Voyager',
              'C8bTw7iTXYw': 'Night Sky Replay, Dec 14 Morning: Christmas Sky, Stars & Meteors',
              'YGAQlAN_CSo': 'Night Sky Replay, Dec 14 Midday: Christmas Countdown, Stars & Meteors',
              'WGJXE1-kWXY': 'Night Sky Replay, Dec 14 Evening: Geminid Meteors & Christmas Countdown',
              'XNTSjMMysEI': 'Night Sky Replay, Dec 15 Daytime: Geminids & Christmas Countdown (Short)'}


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
        self._cache = {}

    def call(self, method, path, body=None, **q):
        key = (method, path, tuple(sorted(q.items())))
        if method == 'GET' and key in self._cache:
            return self._cache[key]
        h = dict(self.auth)
        if body is not None:
            h['Content-Type'] = 'application/json'
            body = json.dumps(body).encode()
        elif method == 'POST':
            body = b''
        data = json.loads(http(method, f'{API}/youtube/v3/{path}?{urllib.parse.urlencode(q)}', body, h) or b'{}')
        if method == 'GET':
            self._cache[key] = data
        else:
            self._cache.clear()
        return data

    def broadcasts(self, **q):
        return self.call('GET', 'liveBroadcasts', part='id,snippet,status,contentDetails', maxResults=50, **q).get('items', [])


def stamp(t):
    return dt.datetime.fromisoformat(t.replace('Z', '+00:00')).timestamp()


def remember(yt, b, s):
    """Keep what the next broadcast needs, read from the one that is live now."""
    if s.get('id') and s['id'] != b['id']:   # the one before has ended, by a switch or a crash
        queue(s, s['id'])
    s['id'], s['stream'] = b['id'], b['contentDetails'].get('boundStreamId') or s.get('stream')
    s['since'] = stamp(b['snippet']['actualStartTime']) if b['snippet'].get('actualStartTime') else s.get('since', time.time())
    v = yt.call('GET', 'videos', part='snippet', id=b['id']).get('items')
    sn = v[0]['snippet'] if v else b['snippet']
    s['meta'] = {'title': sn['title'], 'description': sn.get('description', ''), 'tags': sn.get('tags', []),
                 'categoryId': sn.get('categoryId', '28'), 'settings': {k: b['contentDetails'][k] for k in COPY if k in b['contentDetails']}}


def vertical_stream_id(s):
    return (s.get('vertical') or {}).get('stream')


def sending(yt, s):
    """ID of the stream YouTube is receiving right now, or None. Never the vertical stream."""
    skip = vertical_stream_id(s)
    act = [x['id'] for x in yt.call('GET', 'liveStreams', part='id,status', mine='true', maxResults=50).get('items', [])
           if x['status']['streamStatus'] == 'active' and x['id'] != skip]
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
    prep = prepared_live(s)   # overnight refresh, once per Eastern date from 1:20 AM (Greg, 2027-01-02)
    base = prep['title'] if prep and prep['title'] else s['meta']['title']
    m = s['meta'] | {'title': subscriber_live_title(s, scheduled_live_title(base))}   # short live title (Greg, 2026-12-29)
    m['description'] = discord_link(shop_link(m['description']))   # shop URL, plus the Discord invite if it is missing
    now = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    b = yt.call('POST', 'liveBroadcasts', part='id,snippet,status,contentDetails', body={
        'snippet': {'title': m['title'], 'description': m['description'], 'scheduledStartTime': now},
        'status': {'privacyStatus': 'public', 'selfDeclaredMadeForKids': False},
        'contentDetails': m['settings'] | {'enableAutoStart': True, 'enableAutoStop': False, 'monitorStream': {'enableMonitorStream': False}}})
    s['next'], s['made'] = b['id'], time.time()
    if m['title'] == SUBS2K_LIVE_TITLE:
        s['subs2k_title'] = True
    save(s)
    yt.call('POST', 'liveBroadcasts/bind', id=b['id'], part='id', streamId=stream)
    # Nice to have: a failure here must not keep the channel dark.
    for what, fn in (('tags', lambda: yt.call('PUT', 'videos', part='snippet', body={'id': b['id'], 'snippet': {
                         k: m[k] for k in ('title', 'description', 'tags', 'categoryId')}})),
                     ('thumbnail', lambda: thumbnail(yt, s['id'], b['id']))):
        try:
            if what == 'thumbnail' and prep and prep['thumb']:
                try:
                    set_prepared_thumb(yt, b['id'], prep['thumb'])
                    print(f"new broadcast gets the prepared live thumbnail for {prep['date']}")
                    continue
                except Exception as e:
                    print('could not set the prepared thumbnail, copying instead:', e)
            fn()
        except Exception as e:
            print(f'could not copy {what}:', e)
    if prep:
        s['daily_refresh'] = prep['date']
        save(s)
        print(f"overnight refresh for {prep['date']}: {m['title']!r}")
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
        app = 'iPhone and Android app' if json.loads(http('GET', APPS)).get('android') is True else 'iPhone app'
    except Exception:
        app = 'app'
    # Greg, 2026-12-29: the app is how you play along with the stream, never "the devotional app"
    return ('\U0001F4F1 Play along with Greg & Sam! Catch Sam, vote on what plays next and answer trivia in our free ' + app
            + ' or at live.ournightsky.us \U0001F3EB Teachers, put your class on the map!')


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


def queue(s, vid):
    q = s.setdefault('replays', [])
    if all(x['id'] != vid for x in q):
        q.append({'id': vid, 'after': time.time() + 600, 'tries': 0})


# ---------------------------------------------------------------- replay chapters (Greg approved, 2026-12-30)
# Finished EVENING replays get chapters in their description, worked out from the known Eastern schedule and the broadcast's
# real start and end. They go into the same videos.update call that gives the replay its title, so no extra quota is used.
# The schedule is a plan, not a log: the telescope only goes live on clear evenings, so its chapter says "weather permitting".
SHOP_URL = 'https://live.ournightsky.us/shop/'
OLD_SHOP = re.compile(r'https?://(?:www\.)?ournightsky\.printify\.me/?', re.I)
CHAPTER_MARK = '⏱️ Chapters'
GAMES = pathlib.Path(__file__).resolve().parent.parent / 'games-data.js'
CHAPTERS_FROM = '2026-12-30'   # evening replays of Dec 30 and later (the ones finished from Dec 31 on) get chapters; older ones stay as they are
LAT, LON = 32.46, -83.73        # same place as sched-data.js, used only to find when it gets dark


def shop_link(desc):
    """The shop link in descriptions is live.ournightsky.us/shop (the Printify address is the old one)."""
    return OLD_SHOP.sub(SHOP_URL, desc or '')


# Our Night Sky Discord (2026-12-30). Invite never expires. Age note must appear wherever we invite people.
DISCORD_URL = 'https://discord.gg/MkpgCucFbf'
DISCORD_MARK = 'discord.gg/MkpgCucFbf'
DISCORD_AGE = 'Family-friendly community, ages 13+. New members agree to our house rules and tap verify to join the chat.'
DISCORD_CTA = 'Pull up a blanket and join the Our Night Sky Discord: ' + DISCORD_URL
QUAD_NOTE = 'First watch party: Quadrantids, Sunday Jan 3 around 10:25 PM ET, on the Watch Party Stage.'
QUAD_UNTIL = dt.datetime(2027, 1, 4, tzinfo=ET)   # midnight Eastern, Jan 4


def discord_block(now=None):
    now = now or dt.datetime.now(ET)
    lines = [DISCORD_CTA, DISCORD_AGE]
    if now < QUAD_UNTIL:
        lines.append(QUAD_NOTE)
    return '\n'.join(lines)


def discord_link(desc, now=None):
    """Keep the Discord invite and the 13+ note in a live or replay description. Adds them if missing."""
    desc = desc or ''
    now = now or dt.datetime.now(ET)
    if now >= QUAD_UNTIL and QUAD_NOTE in desc:
        desc = desc.replace('\n' + QUAD_NOTE, '').replace(QUAD_NOTE + '\n', '').replace(QUAD_NOTE, '')
    if DISCORD_MARK in desc or DISCORD_URL in desc:
        if DISCORD_AGE not in desc:
            needle = DISCORD_URL if DISCORD_URL in desc else DISCORD_MARK
            desc = desc.replace(needle, needle + '\n' + DISCORD_AGE, 1)
        if now < QUAD_UNTIL and QUAD_NOTE not in desc and DISCORD_AGE in desc:
            desc = desc.replace(DISCORD_AGE, DISCORD_AGE + '\n' + QUAD_NOTE, 1)
        return desc
    block = discord_block(now)
    i = desc.rfind('Keep looking up!')
    if i >= 0:
        new = desc[:i] + block + '\n\n' + desc[i:]
    else:
        m = re.search(r'(?im)^.*(?:support|buymeacoffee\.com/ournightsky).*$', desc)
        if m:
            new = desc[:m.end()] + '\n' + block + desc[m.end():]
        else:
            new = desc.rstrip() + '\n\n' + block + '\n'
    return new if len(new) <= 5000 else desc


def dark_minute(day):
    """Minutes after midnight Eastern when the Sun is 8 degrees down that evening (schedDark in sched-data.js)."""
    import math
    r = math.pi / 180
    noon = dt.datetime(day.year, day.month, day.day, 12, tzinfo=dt.timezone.utc).timestamp()
    n = (noon - dt.datetime(day.year, 1, 1, tzinfo=dt.timezone.utc).timestamp()) / 86400 + 1
    g = 2 * math.pi / 365 * (n - 1)
    q = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    d = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g)
         - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    h = math.acos((math.sin(-8 * r) - math.sin(LAT * r) * math.sin(d)) / (math.cos(LAT * r) * math.cos(d))) / r
    utc = 720 - 4 * LON - q + 4 * h
    off = dt.datetime.fromtimestamp(noon, ET).utcoffset().total_seconds() / 60
    return round((utc + off) / 5) * 5


def quiz_night(day):
    """True if that Saturday has a question set in SHOW_SETS (games-data.js)."""
    try:
        text = GAMES.read_text()
    except OSError:
        return False
    block = text[text.find('SHOW_SETS'):] if 'SHOW_SETS' in text else ''
    return re.search(r"[\'\"]" + day.isoformat() + r"[\'\"]\s*:", block) is not None


def hms(sec):
    sec = int(sec)
    h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f'{h}:{m:02d}:{s:02d}' if h else f'{m}:{s:02d}'


def replay_chapters(start, end):
    """[(offset seconds, label)] for an evening broadcast, first at 0:00, each at least 10 s after the one before and before the end."""
    s_et, e_et = dt.datetime.fromtimestamp(start, ET), dt.datetime.fromtimestamp(end, ET)
    day = s_et.date()
    midnight = dt.datetime(day.year, day.month, day.day, tzinfo=ET)
    at = lambda minute: midnight.timestamp() + minute * 60
    dark = dark_minute(day)
    quiz = s_et.weekday() == 5 and quiz_night(day)
    marks = []
    if dark > 7 * 60:
        marks.append((dark, 'Meteor Watch on the sky camera'))
    marks.append((18 * 60 + 30, "Greg's telescope, around 6:30 PM (weather permitting)"))
    marks.append((19 * 60 + 30, 'Comet Case Files'))
    if quiz:
        marks.append((20 * 60, 'Cosmic Quiz Show'))
    marks.append((20 * 60 + (51 if quiz else 45), 'Mystery Object: the answer'))
    marks.append((21 * 60, 'Evening prayer'))
    marks.sort()
    if start < at(dark):
        first = 'Earth Watch, Greg & Sam Explain and the sky'
    elif start < at(18 * 60 + 30):
        first = 'Meteor Watch on the sky camera'
    else:
        first = 'The night sky, live'
    out = [(0, first)]
    for minute, label in marks:
        t = at(minute)
        off = t - start
        if off < 10 or t > end - 10:
            continue
        if off - out[-1][0] < 10:
            continue
        if label.startswith('Meteor Watch') and first.startswith('Meteor Watch'):
            continue
        out.append((int(off), label))
    return out if len(out) >= 3 else []


def with_chapters(desc, chapters):
    """Description with the chapter list added before "Keep looking up!", or unchanged if it already has chapters."""
    desc = desc or ''
    if not chapters or CHAPTER_MARK in desc or re.search(r'(?m)^\s*0:00\b', desc):
        return desc
    block = CHAPTER_MARK + '\n' + '\n'.join(f'{hms(o)} {label}' for o, label in chapters) + '\n\n'
    i = desc.rfind('Keep looking up!')
    new = desc[:i] + block + desc[i:] if i >= 0 else desc.rstrip() + '\n\n' + block.rstrip() + '\n'
    return new if len(new) <= 5000 else desc


def replay_description(desc, part, mid, start, end):
    """The description a finished broadcast should get: shop link fixed, Discord invite added, and chapters for evening replays."""
    new = discord_link(shop_link(desc))
    if part == 'evening' and mid.date().isoformat() >= CHAPTERS_FROM:
        new = with_chapters(new, replay_chapters(start, end))
    return new


def replay_title(live, start, end):
    """(title, part of the day, date) for a finished broadcast. Only the evening names the sky event: the other two did not show it."""
    mid = dt.datetime.fromtimestamp((start + end) / 2, ET)
    part = 'overnight' if mid.hour < 6 else 'daytime' if mid.hour < 15 else 'evening'
    day = f'{mid:%b} {mid.day}'
    if part == 'overnight':
        about = 'Meteor Cam, Stars & Space Views'
    elif part == 'daytime':
        about = 'Sky Cams, Space Views & Our Planet'
    else:
        m = re.match(r'(.+?)\s+Tonight\b', live, re.I)
        about = m[1].strip(' :,|-') if m else ''
        if not 5 <= len(about) <= 50 or re.search(r'\blive\b', about, re.I):
            about = 'Moon, Stars & Telescope Views'
        quiz = mid.replace(hour=20, minute=0, second=0, microsecond=0).timestamp()
        if mid.weekday() == 5 and start <= quiz and end >= quiz + 3000:   # Saturday, 8 to 8:50 PM
            about += ' + Cosmic Quiz Show'
    return f'Night Sky Replay, {day} {part.title()}: {about}', part, mid


def replay_picture(part, mid, shift=0):
    """A ready-made picture (a different photo eight days running) with the date written beside the REPLAY badge."""
    pic = PICS / f'{part}-{(mid.toordinal() + shift) % 8}.jpg'
    with tempfile.TemporaryDirectory() as d:
        out = pathlib.Path(d) / 'r.jpg'
        text = f'{mid:%b} {mid.day}'.upper()
        draw = f"drawtext=fontfile={PICS}/Anton-Regular.ttf:text='{text}':x=292:y=68-text_h/2:fontsize=62:fontcolor=white:borderw=7:bordercolor=0x060814"
        try:
            subprocess.run(['nice', '-n', '15', 'ffmpeg', '-v', 'error', '-y', '-i', str(pic), '-vf', draw, '-frames:v', '1', '-q:v', '2', str(out)],
                           timeout=30, check=True, stdin=subprocess.DEVNULL)
            return out.read_bytes()
        except Exception as e:   # the picture without its date still beats LIVE NOW
            print('could not write the date on the replay picture:', e)
            return pic.read_bytes()


def playlist_insert_body(vid):
    return {'snippet': {'playlistId': REPLAY_PLAYLIST, 'resourceId': {'kind': 'youtube#video', 'videoId': vid}}}


def add_replay_to_playlist(yt, s, vid, privacy):
    """Add one finished public replay to "Live Stream Replays", once. Never raises: a failure waits and tries again later."""
    try:
        if not REPLAY_PLAYLIST or DRY or vid == s.get('id'):
            return
        pending = s.setdefault('playlist_pending', {})
        added = s.setdefault('playlist_added', {}).setdefault(REPLAY_PLAYLIST, [])
        if vid in added:
            pending.pop(vid, None)
            return
        if privacy != 'public':
            pending.pop(vid, None)
            print(f'replay {vid}: not added to the playlist ({privacy or "privacy unknown"})')
            return
        # 1 unit: someone may have added it by hand, or an earlier insert reached YouTube although its answer was lost.
        try:
            have = yt.call('GET', 'playlistItems', part='id', playlistId=REPLAY_PLAYLIST, videoId=vid, maxResults=1).get('items', [])
            if not have:
                yt.call('POST', 'playlistItems', part='snippet', body=playlist_insert_body(vid))   # 50 units, once per replay
            added.append(vid)
            pending.pop(vid, None)
            save(s)
            print(f'replay {vid}: ' + ('already in' if have else 'added to') + ' Live Stream Replays')
        except Exception as e:
            tries = pending.get(vid, {}).get('tries', 0) + 1
            if tries >= 4:
                pending.pop(vid, None)
                print(f'replay {vid}: could not add to the playlist, giving up:', e)
            else:
                pending[vid] = {'tries': tries, 'after': time.time() + 1800}
                print(f'replay {vid}: could not add to the playlist, trying again in 30 minutes:', e)
            save(s)
    except Exception as e:
        print('replay playlist:', e)


def retry_replay_playlist(yt, s):
    """Try one waiting playlist addition again. Separate from renaming and thumbnails; never raises."""
    try:
        if not REPLAY_PLAYLIST or DRY:
            return
        for vid, w in list(s.get('playlist_pending', {}).items()):
            if w.get('after', 0) <= time.time():
                try:
                    v = yt.call('GET', 'videos', part='status', id=vid).get('items', [])
                except Exception as e:
                    w['tries'] += 1
                    w['after'] = time.time() + 1800
                    if w['tries'] >= 4:
                        s['playlist_pending'].pop(vid, None)
                    print(f'replay {vid}: could not check it for the playlist:', e)
                    return
                add_replay_to_playlist(yt, s, vid, v[0].get('status', {}).get('privacyStatus') if v else None)
                return
    except Exception as e:
        print('replay playlist retry:', e)


def replays(yt, s):
    """Give one finished broadcast its own title and picture. Never touches the live one, never hides or deletes, never disturbs the stream."""
    if DRY:
        return
    try:
        if not s.get('replays_seen'):

            skip = vertical_stream_id(s)
            for b in yt.broadcasts(broadcastStatus='completed', broadcastType='all'):
                bound = b['contentDetails'].get('boundStreamId')
                if bound == skip:
                    continue
                if b['snippet'].get('actualStartTime', '') >= REPLAYS_FROM and bound in (None, s.get('stream')):
                    queue(s, b['id'])
            s['replays_seen'] = True
        if not s.get('old_titles'):
            s.setdefault('replays', []).extend({'id': i, 'after': 0, 'tries': 0, 'title': n} for i, n in OLD_TITLES.items())
            s['old_titles'] = True
        now = time.time()
        due = [x for x in s.get('replays', []) if x['after'] <= now and x['id'] != s['id']]
        if not due:
            retry_replay_playlist(yt, s)
            return
        x = due[0]
        x['tries'] += 1
        x['after'] = now + 1800   # when something fails: again in half an hour, eight times in all
        if x['tries'] > 8:
            print(f"replay {x['id']}: giving up")
            s['replays'].remove(x)
            return
        save(s)
        b = yt.broadcasts(id=x['id'])
        v = yt.call('GET', 'videos', part='snippet,status', id=x['id']).get('items')   # same 1 unit; status says whether it is public
        if not b or not v:   # deleted by hand
            s['replays'].remove(x)
            return
        sn, when = v[0]['snippet'], b[0]['snippet']
        if b[0]['status']['lifeCycleStatus'] != 'complete' or not when.get('actualEndTime'):
            return
        if x.get('title'):   # a hand-written title, picture unchanged
            keep = {k: sn[k] for k in ('description', 'tags', 'categoryId', 'defaultLanguage', 'defaultAudioLanguage') if k in sn}
            yt.call('PUT', 'videos', part='snippet', body={'id': x['id'], 'snippet': keep | {'title': x['title']}})
            print(f"replay {x['id']}: {x['title']}")
            s['replays'].remove(x)
            add_replay_to_playlist(yt, s, x['id'], v[0].get('status', {}).get('privacyStatus'))
            return
        title, part, mid = replay_title(sn['title'], stamp(when['actualStartTime']), stamp(when['actualEndTime']))
        if not x.get('titled'):
            if 'replay' not in sn['title'].lower():   # a title someone wrote by hand stays
                used, base, n = s.setdefault('replay_titles', []), title, 2
                while title in used:                  # two in one part of the day, after a crash
                    title, n = base.replace(':', f' Part {n}:', 1), n + 1
                x['shift'] = n - 2
                keep = {k: sn[k] for k in ('description', 'tags', 'categoryId', 'defaultLanguage', 'defaultAudioLanguage') if k in sn}
                try:
                    desc = replay_description(sn.get('description', ''), part, mid, stamp(when['actualStartTime']), stamp(when['actualEndTime']))
                except Exception as e:   # chapters are a bonus: the title and picture still go on
                    print('replay chapters skipped:', e)
                    desc = sn.get('description', '')
                if desc != sn.get('description', ''):
                    keep['description'] = desc
                    print(f"replay {x['id']}: description gets " + ('chapters' if CHAPTER_MARK in desc else 'the shop link'))
                yt.call('PUT', 'videos', part='snippet', body={'id': x['id'], 'snippet': keep | {'title': title}})
                s['replay_titles'] = (used + [title])[-20:]
                print(f"replay {x['id']}: {title}")
            x['titled'] = True
        http('POST', f"{API}/upload/youtube/v3/thumbnails/set?videoId={x['id']}&uploadType=media", replay_picture(part, mid, x.get('shift', 0)),
             yt.auth | {'Content-Type': 'image/jpeg'})
        print(f"replay {x['id']}: new picture")
        s['replays'].remove(x)
        add_replay_to_playlist(yt, s, x['id'], v[0].get('status', {}).get('privacyStatus'))
    except Exception as e:
        print('replay title or picture:', e)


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
    # Only the 24/7 stream is ours to manage: ignore a broadcast on any other stream key, including the vertical one.
    skip = vertical_stream_id(s)
    mine = [b for b in live if b['contentDetails'].get('boundStreamId') != skip
            and (not s.get('stream') or b['contentDetails'].get('boundStreamId') in (None, s['stream']))]
    if mine:
        b = max(mine, key=lambda x: x['snippet'].get('actualStartTime', ''))
        s['dark'] = 0
        if b['status']['lifeCycleStatus'] != 'live':
            if DRY:
                return 'starting'
            go_live(yt, s, b['id'])
            return 'back live'
        remember(yt, b, s)
        shorten_live(yt, b, s)
        age = time.time() - s['since']
        if age < MAX_AGE and not quiet_time(s['since'], time.time()):
            greet(yt, b, s)
            replays(yt, s)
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


# ---------------------------------------------------------------- vertical Shorts stream (opt-in)
# Off until /etc/ons/vertical.enable exists (or ONS_VERTICAL=1). The Mac mini encodes; this file only
# talks to YouTube. A failure here must never stop the main 24/7 broadcast.
VERTICAL_ENABLE = pathlib.Path(os.environ.get('ONS_VERTICAL_ENABLE', '/etc/ons/vertical.enable'))
VERTICAL_KEYFILE = pathlib.Path(os.environ.get('ONS_VERTICAL_KEYFILE', '/etc/ons/vertical-stream.env'))
VERTICAL_KEYFILE_FALLBACK = pathlib.Path(os.environ.get('ONS_VERTICAL_KEYFILE_FALLBACK', '/home/ubuntu/.ons-vertical-stream'))
VERTICAL_TITLE_STREAM = 'Our Night Sky Vertical'
# Thirty minutes BEFORE the main switches (1:20, 5:40, 14:40). YouTube sends /live to the broadcast
# that started most recently, so the main show must start after the vertical one and reclaim /live.
VERTICAL_SWITCH_AT = ((0, 50), (5, 10), (14, 10))
# After the main slot, keep a short handoff so a late main switch can still reclaim /live.
VERTICAL_HANDOFF = 45 * 60
VERT_TAIL = 'Vertical Sky Cam | Our Night Sky'
VERT_FALLBACK = 'Night Sky Tonight 🌠 ' + VERT_TAIL
LIVE_MAIN = 'https://www.youtube.com/@ournightskyus/live'


def vertical_on():
    path = pathlib.Path(os.environ.get('ONS_VERTICAL_ENABLE', str(VERTICAL_ENABLE)))
    return os.environ.get('ONS_VERTICAL') == '1' or path.exists()


def vertical_title(main_title):
    """Short vertical title: '<event> Tonight 🌠 Vertical Sky Cam | Our Night Sky', 60 YouTube characters at most."""
    short = live_title(main_title)
    m = LIVE_FORM.match(short)
    event = m[1] if m else 'Night Sky'
    event = LIVE_EMOJI.sub('', event)
    event = ' '.join(event.split()).strip(' :,|-')
    if not event or len(event) < 3:
        return VERT_FALLBACK
    tail = f' Tonight 🌠 {VERT_TAIL}'
    words = event.split()
    while len(words) > 1 and yt_len(' '.join(words) + tail) > LIVE_MAX:
        if words[0].lower() in LEAD_WORDS:
            words = words[1:]
        else:
            words = words[:-1]
    new = ' '.join(words) + tail
    return new if words and yt_len(new) <= LIVE_MAX else VERT_FALLBACK


def main_watch_url(main_id):
    return f'https://www.youtube.com/watch?v={main_id}' if main_id else ''


def vertical_description(main_id=None):
    watch = main_watch_url(main_id)
    head = (watch + '\n' if watch else '') + LIVE_MAIN
    desc = (
        head + '\n\n'
        'Vertical sky camera from Our Night Sky. The full 24/7 show with Greg and Sam is at the links above.\n\n'
        'Play along: https://live.ournightsky.us/play/\n'
        'App: https://apps.apple.com/us/app/our-night-sky-devotionals/id6751737620\n'
        'Support: https://buymeacoffee.com/ournightsky\n'
        'Shop: ' + SHOP_URL + '\n'
    )
    return discord_link(shop_link(desc))


def _slot_ts(now, hm):
    d = dt.datetime.fromtimestamp(now, ET)
    return d.replace(hour=hm[0], minute=hm[1], second=0, microsecond=0).timestamp()


def vertical_lead_window(now):
    """(vertical slot, main slot) if now is in a handoff window, else None.
    Window runs from the vertical switch until 45 minutes after the following main switch."""
    for vhm, mhm in zip(VERTICAL_SWITCH_AT, SWITCH_AT):
        vslot, mslot = _slot_ts(now, vhm), _slot_ts(now, mhm)
        if vslot <= now < mslot + VERTICAL_HANDOFF:
            return vslot, mslot
    return None


def vertical_quiet_time(since, now):
    if now - since < 2 * 3600:
        return False
    d = dt.datetime.fromtimestamp(now, ET)
    return any(0 <= now - d.replace(hour=h, minute=m, second=0, microsecond=0).timestamp() < 45 * 60
               for h, m in VERTICAL_SWITCH_AT)


def vertical_may_start(s, now):
    """True only when a new vertical broadcast would not stay newer than the main show.
    Start only in the handoff before a main switch, and only if that main switch has not happened yet."""
    if not s.get('id') or not s.get('since'):
        return False
    if now < (s.get('vertical') or {}).get('backoff_until', 0):
        return False
    win = vertical_lead_window(now)
    if not win:
        return False
    vslot, mslot = win
    # Main already started for this cycle, or started after the vertical slot: a new vertical would steal /live.
    if s['since'] >= vslot or s['since'] >= mslot:
        return False
    return True


def vertical_ahead_of_main(vs, s):
    if not vs.get('since') or not s.get('since'):
        return False
    return vs['since'] >= s['since']


def vertical_must_yield(vs, s, now):
    """True when the live vertical broadcast is newer than main and the handoff is over."""
    if not vertical_ahead_of_main(vs, s):
        return False
    win = vertical_lead_window(now)
    if not win:
        return True
    _vslot, mslot = win
    # Main of this cycle has already started, so /live should already be the main show.
    if s.get('since', 0) >= mslot:
        return True
    # Still waiting for the main switch, and the grace after that slot has not expired.
    return now >= mslot + VERTICAL_HANDOFF


def write_vertical_key(address, key):
    """Write ingest URL and key to a root-only file. Never print or log the key."""
    body = f'YT_VERTICAL_URL={address}\nYT_VERTICAL_KEY={key}\n'
    for path, mode in ((VERTICAL_KEYFILE, 0o600), (VERTICAL_KEYFILE_FALLBACK, 0o600)):
        try:
            fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
            with os.fdopen(fd, 'w') as f:
                f.write(body)
            try:
                os.chmod(path, 0o600)
            except OSError:
                pass
            print('wrote the vertical ingest file')
            return str(path)
        except OSError:
            continue
    print('could not write the vertical ingest file')
    return None


def ensure_vertical_stream(yt, vs):
    """Create the reusable vertical liveStream once. Returns its id."""
    if vs.get('stream'):
        return vs['stream']
    items = yt.call('GET', 'liveStreams', part='id,snippet,cdn,status', mine='true', maxResults=50).get('items', [])
    for x in items:
        if x.get('snippet', {}).get('title') == VERTICAL_TITLE_STREAM:
            vs['stream'] = x['id']
            info = (x.get('cdn') or {}).get('ingestionInfo') or {}
            if info.get('streamName') and info.get('ingestionAddress'):
                write_vertical_key(info['ingestionAddress'], info['streamName'])
            return vs['stream']
    created = yt.call('POST', 'liveStreams', part='id,snippet,cdn,contentDetails,status', body={
        'snippet': {'title': VERTICAL_TITLE_STREAM},
        'cdn': {'ingestionType': 'rtmp', 'resolution': 'variable', 'frameRate': 'variable'},
        'contentDetails': {'isReusable': True}})
    vs['stream'] = created['id']
    info = (created.get('cdn') or {}).get('ingestionInfo') or {}
    if info.get('streamName') and info.get('ingestionAddress'):
        write_vertical_key(info['ingestionAddress'], info['streamName'])
    print('created the vertical live stream')
    return vs['stream']


def vertical_sending(yt, vs):
    if not vs.get('stream'):
        return None
    items = yt.call('GET', 'liveStreams', part='id,status', mine='true', maxResults=50).get('items', [])
    for x in items:
        if x['id'] == vs['stream'] and x['status']['streamStatus'] == 'active':
            return vs['stream']
    return None


def vertical_prepare(yt, s, vs, stream):
    if vs.get('next'):
        got = yt.broadcasts(id=vs['next'])
        if got and got[0]['status']['lifeCycleStatus'] in ('created', 'ready'):
            if got[0]['contentDetails'].get('boundStreamId') != stream:
                yt.call('POST', 'liveBroadcasts/bind', id=vs['next'], part='id', streamId=stream)
            return vs['next']
        vs.pop('next', None)
    if time.time() - vs.get('made', 0) < 600:
        raise RuntimeError('made a vertical broadcast less than 10 minutes ago; waiting')
    title = vertical_title(scheduled_live_title((s.get('meta') or {}).get('title') or '', early=30 * 60))
    desc = vertical_description(s.get('id'))
    now = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    b = yt.call('POST', 'liveBroadcasts', part='id,snippet,status,contentDetails', body={
        'snippet': {'title': title, 'description': desc, 'scheduledStartTime': now},
        'status': {'privacyStatus': 'public', 'selfDeclaredMadeForKids': False},
        'contentDetails': {'enableAutoStart': True, 'enableAutoStop': False,
                           'monitorStream': {'enableMonitorStream': False},
                           'enableDvr': True, 'recordFromStart': True, 'latencyPreference': 'normal'}})
    vs['next'], vs['made'] = b['id'], time.time()
    vs['meta'] = {'title': title, 'description': desc}
    vs['linked_main'] = s.get('id')
    yt.call('POST', 'liveBroadcasts/bind', id=b['id'], part='id', streamId=stream)
    try:
        yt.call('PUT', 'videos', part='snippet', body={'id': b['id'], 'snippet': {
            'title': title, 'description': desc, 'categoryId': '28',
            'tags': ['night sky', 'sky camera', 'meteors', 'Our Night Sky', 'live']}})
    except Exception as e:
        print('could not set vertical tags:', e)
    return b['id']


def delete_upcoming_vertical(yt, main_id, vid, why):
    """Delete a vertical broadcast only if it is still Upcoming (created/ready) with no actualStartTime and not the main show."""
    b = yt.broadcasts(id=vid)
    if not b:
        return True
    if b[0]['status']['lifeCycleStatus'] not in ('created', 'ready') or b[0]['snippet'].get('actualStartTime') or (main_id and vid == main_id):
        return False
    yt.call('DELETE', 'liveBroadcasts', id=vid)
    print(f'removed vertical {vid}: {why}')
    return True


def vertical_go_live(yt, vs, new):
    begun = time.time()
    state = 'missing'
    for n in range(12):
        b = yt.broadcasts(id=new)
        state = b[0]['status']['lifeCycleStatus'] if b else 'missing'
        if state == 'live':
            vs.pop('next', None)
            vs['id'] = new
            vs['since'] = stamp(b[0]['snippet']['actualStartTime']) if b[0]['snippet'].get('actualStartTime') else time.time()
            print(f'vertical LIVE after {time.time() - begun:.0f} s: https://youtu.be/{new}')
            return
        if state in ('ready', 'testing') and n % 3 == 0:
            try:
                yt.call('POST', 'liveBroadcasts/transition', id=new, part='id,status', broadcastStatus='live')
            except ApiError as e:
                print(f'vertical going live, {state}:', e)
        time.sleep(PAUSE)
    # Remove immediately so an Upcoming vertical broadcast does not break YouTube's channel-wide player,
    # and back off for an hour so vertical_step will not immediately recreate one in the same handoff window.
    try:
        if delete_upcoming_vertical(yt, vs.get('linked_main'), new, 'it did not go live'):
            vs.pop('next', None)
    except Exception as e:
        print('could not remove the failed vertical broadcast:', e)
    vs['dark'] = 0
    vs['backoff_until'] = max(vs.get('backoff_until', 0), time.time() + 3600)
    raise RuntimeError(f'vertical {new} did not go live (last state: {state})')


def vertical_replays(yt, vs):
    """Give one finished vertical broadcast a replay title. Never touches the live one."""
    if DRY:
        return
    try:
        now = time.time()
        due = [x for x in vs.get('replays', []) if x['after'] <= now and x['id'] != vs.get('id')]
        if not due:
            return
        x = due[0]
        x['tries'] = x.get('tries', 0) + 1
        x['after'] = now + 1800
        if x['tries'] > 8:
            vs['replays'].remove(x)
            return
        b = yt.broadcasts(id=x['id'])
        v = yt.call('GET', 'videos', part='snippet,status', id=x['id']).get('items')
        if not b or not v:
            vs['replays'].remove(x)
            return
        if b[0]['status']['lifeCycleStatus'] != 'complete' or not b[0]['snippet'].get('actualEndTime'):
            return
        sn = v[0]['snippet']
        if 'replay' not in sn['title'].lower():
            start = stamp(b[0]['snippet']['actualStartTime'])
            end = stamp(b[0]['snippet']['actualEndTime'])
            mid = dt.datetime.fromtimestamp((start + end) / 2, ET)
            title = f"Vertical Sky Cam Replay, {mid:%b} {mid.day}"
            if yt_len(title) > LIVE_MAX:
                title = title[:LIVE_MAX]
            keep = {k: sn[k] for k in ('description', 'tags', 'categoryId') if k in sn}
            yt.call('PUT', 'videos', part='snippet', body={'id': x['id'], 'snippet': keep | {'title': title}})
            print(f"vertical replay {x['id']}: {title}")
        vs['replays'].remove(x)
    except Exception as e:
        print('vertical replay:', e)


def queue_vertical(vs, vid):
    q = vs.setdefault('replays', [])
    if vid and all(x['id'] != vid for x in q):
        q.append({'id': vid, 'after': time.time() + 600, 'tries': 0})


def refresh_vertical_link(yt, s, vs):
    """If the main broadcast id changed, put the new watch URL first. One videos.update, only when needed."""
    main_id = s.get('id')
    vid = vs.get('id')
    if DRY or not main_id or not vid or vs.get('linked_main') == main_id:
        return
    desc = vertical_description(main_id)
    title = (vs.get('meta') or {}).get('title') or vertical_title((s.get('meta') or {}).get('title') or '')
    try:
        yt.call('PUT', 'videos', part='snippet', body={'id': vid, 'snippet': {
            'title': title, 'description': desc, 'categoryId': '28',
            'tags': ['night sky', 'sky camera', 'meteors', 'Our Night Sky', 'live']}})
        vs['linked_main'] = main_id
        vs.setdefault('meta', {})['description'] = desc
        print(f'vertical description now points at main {main_id}')
    except Exception as e:
        print('could not refresh the vertical description:', e)


def end_vertical(yt, vs, bid, why):
    if DRY:
        return f'would end vertical {bid}: {why}'
    yt.call('POST', 'liveBroadcasts/transition', id=bid, part='id', broadcastStatus='complete')
    queue_vertical(vs, bid)
    vs.pop('id', None)
    vs.pop('since', None)
    print(f'ended vertical {bid}: {why}')
    return f'ended vertical broadcast so the main show keeps /live ({why})'


def vertical_step(yt, s):
    """Manage the vertical broadcasts. Opt-in. Never raises to the caller.
    /live follows the newest live broadcast, so a vertical start is allowed only in the
    handoff before a main switch, and a vertical that stays newer than main is ended."""
    vs = s.setdefault('vertical', {})
    stream = ensure_vertical_stream(yt, vs)
    now = time.time()
    live = [b for b in yt.broadcasts(broadcastStatus='active', broadcastType='all')
            if b['status']['lifeCycleStatus'] in ('live', 'liveStarting')
            and b['contentDetails'].get('boundStreamId') == stream]
    if live:
        b = max(live, key=lambda x: x['snippet'].get('actualStartTime', ''))
        vs['dark'] = 0
        if vs.get('id') and vs['id'] != b['id']:
            queue_vertical(vs, vs['id'])
        vs['id'] = b['id']
        if b['snippet'].get('actualStartTime'):
            vs['since'] = stamp(b['snippet']['actualStartTime'])
        else:
            vs.setdefault('since', now)
        if b['status']['lifeCycleStatus'] != 'live':
            if not vertical_may_start(s, now) and vertical_ahead_of_main(vs, s):
                return end_vertical(yt, vs, b['id'], 'vertical started after the main show')
            if DRY:
                return 'vertical starting'
            vertical_go_live(yt, vs, b['id'])
            return 'vertical back live'
        if vertical_must_yield(vs, s, now):
            return end_vertical(yt, vs, b['id'], 'vertical is newer than the main show')
        refresh_vertical_link(yt, s, vs)
        age = now - vs.get('since', now)
        due = age >= MAX_AGE or vertical_quiet_time(vs.get('since', now), now)
        if not due:
            vertical_replays(yt, vs)
            return f"vertical live {b['id']}, {age / 3600:.1f} h"
        if not vertical_may_start(s, now):
            if age >= MAX_AGE:
                return end_vertical(yt, vs, b['id'], 'vertical is too old to wait for the next handoff')
            vertical_replays(yt, vs)
            return f"vertical live {b['id']}, waiting for the next handoff before a main switch"
        if DRY:
            return 'would start the next vertical broadcast now'
        if not vertical_sending(yt, vs):
            return 'vertical due for the next broadcast, but YouTube is not receiving video; leaving it alone'
        print(f"vertical {b['id']} has run {age / 3600:.1f} h; starting the next broadcast")
        new = vertical_prepare(yt, s, vs, stream)
        yt.call('POST', 'liveBroadcasts/transition', id=b['id'], part='id', broadcastStatus='complete')
        queue_vertical(vs, b['id'])
        vertical_go_live(yt, vs, new)
        return 'started the next vertical broadcast'
    if not vertical_sending(yt, vs):
        return 'vertical not live, and YouTube is receiving no vertical video'
    if not vertical_may_start(s, now):
        return 'vertical waiting for the next handoff before a main switch'
    vs['dark'] = vs.get('dark', 0) + 1
    if vs['dark'] < 2:
        return 'vertical sending but not live; checking once more'
    if DRY:
        return 'would create a vertical broadcast and go live'
    print('vertical sending but not live: creating a broadcast')
    vertical_go_live(yt, vs, vertical_prepare(yt, s, vs, stream))
    vs['dark'] = 0
    return 'vertical back live'


def publish_live(s):
    """Tell the website and the app which broadcast is the 24/7 show (GET /api/live on the play Worker). YouTube's channel-wide
    player breaks when a second broadcast waits as Upcoming (Dec 31, 2026). Only a confirmed live main show is sent, at once
    when it changes, else every 4 minutes. Never raises, never logs the key."""
    if DRY or not s.get('id') or not str(s.get('status', '')).startswith(('live ', 'back live', 'started the next broadcast')):
        return
    now, p = time.time(), s.get('published') or {}
    if p.get('id') == s['id'] and now - p.get('at', 0) < 240:
        return
    try:
        m = re.search(r'samkey["\']?\s*:\s*["\']([^"\']+)', LOCAL_JS.read_text())
        if not m:
            raise RuntimeError('no samkey in local.js')
        http('POST', PLAY + '/api/livesave', json.dumps({'key': m[1], 'id': s['id']}).encode(),
             {'Content-Type': 'application/json', 'User-Agent': 'ons-live/1'})
        s['published'] = {'id': s['id'], 'at': now}
        s.pop('publish_problem', None)
    except Exception as e:
        why = f'{type(e).__name__}: {e}'
        if s.get('publish_problem') != why:   # say it once, not every minute
            print('could not publish the live id:', why)
        s['publish_problem'] = why


def clear_stuck_vertical(yt, s):
    """Remove a vertical broadcast that this file made and that never went live within 10 minutes. Left as Upcoming it breaks
    YouTube's channel-wide player, which the iPhone app uses. Never touches one that is live, starting or finished."""
    vs = s.get('vertical') or {}
    vid = vs.get('next')
    if DRY or not vid or time.time() - vs.get('made', 0) < 600:
        return
    try:
        if delete_upcoming_vertical(yt, s.get('id'), vid, 'it never went live'):
            vs.pop('next', None)
            vs['dark'] = 0
            vs['backoff_until'] = max(vs.get('backoff_until', 0), time.time() + 3600)
    except Exception as e:
        print('could not remove the stuck vertical broadcast:', e)


def chapters_dry(args):
    """--chapters-dry START END [description file]: show the chapters an evening replay from START to END (Eastern, 'YYYY-MM-DD HH:MM')
    would get. Reads and writes nothing on YouTube."""
    start, end = (dt.datetime.fromisoformat(a).replace(tzinfo=ET).timestamp() for a in args[:2])
    desc = pathlib.Path(args[2]).read_text() if len(args) > 2 else 'Keep looking up!\n'
    title, part, mid = replay_title('Jupiter Tonight 🪐 Night Sky Live Cam 24/7', start, end)
    print(f'{title}  ({part}, {(end - start) / 3600:.1f} h)')
    for off, label in replay_chapters(start, end):
        print(f'  {hms(off)} {label}')
    new = replay_description(desc, part, mid, start, end)
    print('--- description changed' if new != desc else '--- description unchanged')
    if new != desc:
        print(new)


def main():
    if '--playlist-dry' in sys.argv:   # --playlist-dry VIDEO_ID [VIDEO_ID ...]: show what would happen, no network, no writes
        for vid in sys.argv[sys.argv.index('--playlist-dry') + 1:]:
            print(json.dumps({'method': 'POST', 'path': 'playlistItems', 'part': 'snippet', 'body': playlist_insert_body(vid)}))
        return
    if '--chapters-dry' in sys.argv:
        i = sys.argv.index('--chapters-dry')
        return chapters_dry(sys.argv[i + 1:])
    if not AUTH.exists():
        return
    s = json.loads(STATE.read_text()) if STATE.exists() else {}
    yt = None
    try:
        yt = YouTube()
        s['status'] = step(yt, s)
    except Exception as e:   # leave things as they are and look again next minute
        s['status'] = f'problem: {e}'
    publish_live(s)
    if (s.get('vertical') or {}).get('next') and yt:   # also when the vertical stream has been switched off
        clear_stuck_vertical(yt, s)
    if vertical_on():
        try:
            s['vertical_status'] = vertical_step(yt or YouTube(), s)
        except Exception as e:   # the main stream stays in charge
            s['vertical_status'] = f'vertical problem: {e}'
            print(s['vertical_status'])
    s['checked'] = time.strftime('%F %T UTC', time.gmtime())
    if not s['status'].startswith('live') or DRY:
        print(s['status'])
    if vertical_on() and s.get('vertical_status') and (DRY or not str(s.get('vertical_status', '')).startswith('vertical live')):
        print(s['vertical_status'])
    if not DRY:
        save(s)


if __name__ == '__main__':
    main()
