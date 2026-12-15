#!/usr/bin/env python3
"""Make a catchy 1280x720 YouTube thumbnail (JPEG under 2 MB) from thumbs/thumb.html.
usage: python3 thumbs/make_thumb.py --bg FRAME.jpg --t1 "GEMINIDS" --t2 "PEAK TONIGHT" [--kicker "LIVE NOW"] [--calm] --out thumb.jpg
Themes: moon (crescent close-up; use for any Moon topic), blood-moon (ONLY lunar eclipses), eclipse (solar), meteor, comet, planets, christmas (star over a nativity silhouette), stars, nebula, galaxy.
Every thumbnail carries the Greg & Sam cam bubble (chars/cam.svg) bottom-left, so viewers learn the faces.
Rules for good thumbnails: 2-5 big words total, t1 = the subject, t2 = the payoff or time ("TONIGHT", "THIS WEEK");
bright, uncluttered background frame (Moon, meteor, colorful sky); never repeat the full title. Needs: pip install playwright && playwright install chromium"""
GB = 'https://raw.githubusercontent.com/NAGOHUSA/OurNightSky_IMAGES/main/images/'
# Greg's own astrophotography (main branch images/), picked for bold, uncluttered thumbnails
THEMES = {'moon': ['night-sky- (23).jpg'], 'blood-moon': ['night-sky- (39).jpg', 'night-sky- (40).jpg'],
  'eclipse': ['night-sky- (26).jpg', 'night-sky- (33).jpg'], 'meteor': ['night-sky- (20).jpg'], 'comet': ['night-sky- (35).jpg', 'night-sky- (43).jpg', 'night-sky- (1).jpg', 'night-sky- (46).jpg'],
  'planets': ['night-sky- (37).jpg', 'night-sky- (38).jpg'], 'christmas': ['night-sky- (38).jpg'], 'stars': ['night-sky- (18).jpg', 'night-sky- (28).jpg'],
  'nebula': ['night-sky- (29).jpg', 'night-sky- (31).jpg', 'night-sky- (44).jpg', 'night-sky- (17).jpg'], 'galaxy': ['night-sky- (22).jpg']}
import random, argparse, asyncio, base64, mimetypes, os, pathlib, urllib.parse
from playwright.async_api import async_playwright
a = argparse.ArgumentParser()
a.add_argument('--bg', default='', help='image file or URL; or use --theme')
a.add_argument('--theme', default='', help='use one of Greg\'s own photos: '+', '.join(sorted(THEMES))); a.add_argument('--t1', required=True); a.add_argument('--t2', default='')
a.add_argument('--pose', default='random', help='cam-wave, cam-point, sampeek, duo, rocket or random (default: a different one each time)');a.add_argument('--kicker', default=''); a.add_argument('--calm', action='store_true'); a.add_argument('--out', default='thumb.jpg')
o = a.parse_args()
import datetime as _dt
_d = _dt.date.today()
def sam_hat(d):
    # same calendar as the stream page (samHat in index.src.html)
    import datetime as D
    md = (d.month, d.day)
    if md == (11, 15): return 'bday'  # Sam's birthday
    if md in ((12, 31), (1, 1)): return 'ny'
    if d.month == 2 and 10 <= d.day <= 14: return 'val'
    if d.month == 3 and 14 <= d.day <= 17: return 'pat'
    y = d.year; a = y % 19; b = y // 100; c = y % 100; e = (19*a + b - b//4 - (b - (b+8)//25 + 1)//3 + 15) % 30; f = (32 + 2*(b % 4) + 2*(c//4) - e - c % 4) % 7; m = (a + 11*e + 22*f) // 451
    east = D.date(y, (e + f - 7*m + 114) // 31, (e + f - 7*m + 114) % 31 + 1)
    if 0 <= (east - d).days <= 6: return 'easter'
    if d.month == 7 and d.day <= 4: return 'jul4'
    if d.month == 10 and d.day >= 20: return 'fall'
    if d.month == 11:
        th = D.date(y, 11, 1); th = th + D.timedelta(days=(3 - th.weekday()) % 7 + 21)
        if -3 <= (d - th).days <= 1: return 'thx'
    return ''
HAT = sam_hat(_d)
XMAS = (_d.month == 12 or (_d.month == 1 and _d.day <= 6)) and HAT != 'ny'
POSES = ['cam-wave', 'cam-point', 'sampeek', 'duo', 'rocket']
if o.pose == 'random':
    try: _last = pathlib.Path(__file__).with_name('.last_pose').read_text().strip()
    except Exception: _last = ''
    o.pose = random.choice([p for p in POSES if p != _last])
    try: pathlib.Path(__file__).with_name('.last_pose').write_text(o.pose)
    except Exception: pass
bg = ''
if o.theme and not o.bg:
    import urllib.parse as _u; o.bg = GB + _u.quote(random.choice(THEMES[o.theme]))
if o.bg:
    if o.bg.startswith('http'): bg = o.bg
    else: bg = f"data:{mimetypes.guess_type(o.bg)[0] or 'image/jpeg'};base64," + base64.b64encode(open(o.bg, 'rb').read()).decode()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        url = pathlib.Path(__file__).with_name('thumb.html').resolve().as_uri() + '?' + urllib.parse.urlencode(
            {'t1': o.t1, 't2': o.t2, 'kicker': o.kicker, 'pose': 'cam' if o.pose.startswith('cam') else o.pose, **({'xmas': '1'} if XMAS else {}), **({'hat': HAT} if HAT else {}), **({'calm': '1'} if o.calm else {})})
        await pg.goto(url)
        if bg: await pg.evaluate("u=>{for(const id of ['bg','hero'])document.getElementById(id).style.backgroundImage=`url(\"${u}\")`}", bg)
        C = pathlib.Path(__file__).resolve().parent.parent / 'chars'
        import re as _re
        def pre(t, k): t = _re.sub(r'id="([^"]+)"', lambda m: f'id="{k}{m.group(1)}"', t); return _re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{k}{m.group(1)})', t)
        cam = (C / 'cam.svg').read_text().replace('class="c-root"', 'class="c-root ' + ('point' if o.pose == 'cam-point' else 'wave') + (' xmas' if XMAS else '') + (' hat-' + HAT if HAT else '') + '"')
        await pg.evaluate("a=>{document.getElementById('cam').innerHTML=a[0];document.getElementById('samT').innerHTML=a[1];document.getElementById('gregT').innerHTML=a[2]}", [pre(cam, 'c_'), pre((C / 'sam.svg').read_text(), 's_'), pre((C / 'greg.svg').read_text(), 'g_')])
        await pg.wait_for_timeout(2500)
        await pg.wait_for_function('window.READY===true', timeout=20000); await pg.wait_for_timeout(500)
        await pg.screenshot(path=o.out, type='jpeg', quality=90); await b.close()
    print('ok', o.pose, o.out, os.path.getsize(o.out), 'bytes')
asyncio.run(main())
