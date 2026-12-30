#!/usr/bin/env python3
"""Upload the weekly video to YouTube as a scheduled (private until publish) video.
usage: yt_upload.py video.mp4 START_DAY END_DAY chapters.txt
Needs /etc/ons/yt-oauth.json = {"client_id","client_secret","refresh_token"} (YouTube Data API, scope youtube.upload)."""
import json, sys, datetime as dt, urllib.request, urllib.parse, os
vid, start, end, chap = sys.argv[1:5]
cfg = json.load(open('/etc/ons/yt-oauth.json'))
tok = json.load(urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token',
    data=urllib.parse.urlencode({'client_id': cfg['client_id'], 'client_secret': cfg['client_secret'],
    'refresh_token': cfg['refresh_token'], 'grant_type': 'refresh_token'}).encode())))['access_token']
s, e = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
rng = f"{s:%b} {s.day}–{e.day}, {e.year}" if s.month == e.month else f"{s:%b} {s.day} – {e:%b} {e.day}, {e.year}"
title = f"This Week's Night Sky · {rng} | Live Sky Cam Highlights"
chapters = open(chap).read().strip()
desc = (f"One clip from each night of our 24/7 Night Sky Live Cam, {rng}: the sky over America, "
        "the Moon and planets, space weather, comet hunting and Scripture under the stars.\n\n"
        f"CHAPTERS\n{chapters}\n\n"
        "Watch the sky live 24/7 on this channel.\n"
        "Our Night Sky: Devotionals app: https://apps.apple.com/us/app/our-night-sky-devotionals/id6751737620\n"
        "Subscribe to the newsletter: https://ournightsky.us/subscribe\n"
        "Support the stream: https://buymeacoffee.com/ournightsky\n"
        "Greg & Sam's shop (shirts, hats and stickers): https://live.ournightsky.us/shop/\n"
        "Pull up a blanket and join the Our Night Sky Discord: https://discord.gg/MkpgCucFbf\n"
        "Family-friendly community, ages 13+. New members agree to our house rules and tap verify to join the chat.\n\n"
        "Keep looking up!\n\n#NightSky #Astronomy #LiveSkyCam")
# publish Sunday 4:30 PM Eastern (21:30 UTC in winter, 20:30 in summer)
pub = dt.datetime.combine(e + dt.timedelta(days=1), dt.time(16, 30))
import zoneinfo; pub = pub.replace(tzinfo=zoneinfo.ZoneInfo('America/New_York')).astimezone(dt.timezone.utc)
meta = {'snippet': {'title': title, 'description': desc, 'categoryId': '28',
                    'tags': ['night sky', 'live sky cam', 'astronomy', 'this week in the night sky', 'stargazing',
                             'moon', 'planets', 'space weather', 'comet', 'christian astronomy']},
        'status': {'privacyStatus': 'private', 'publishAt': pub.strftime('%Y-%m-%dT%H:%M:%SZ'),
                   'selfDeclaredMadeForKids': False}}
size = os.path.getsize(vid)
init = urllib.request.Request('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',
    data=json.dumps(meta).encode(), method='POST',
    headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json; charset=UTF-8',
             'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': str(size)})
url = urllib.request.urlopen(init).headers['Location']
with open(vid, 'rb') as f:
    r = urllib.request.urlopen(urllib.request.Request(url, data=f.read(), method='PUT',
        headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'video/mp4'}))
v = json.load(r)
print(f"uploaded https://youtu.be/{v['id']} scheduled {meta['status']['publishAt']}: {title}")
