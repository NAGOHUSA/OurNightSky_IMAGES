#!/usr/bin/env python3
"""Make a catchy 1280x720 YouTube thumbnail (JPEG under 2 MB) from thumbs/thumb.html.
usage: python3 thumbs/make_thumb.py --bg FRAME.jpg --t1 "GEMINIDS" --t2 "PEAK TONIGHT" [--kicker "LIVE NOW"] [--calm] --out thumb.jpg
Themes: moon (crescent close-up; use for any Moon topic), blood-moon (ONLY lunar eclipses), eclipse (solar), meteor, comet, planets, christmas (star over a nativity silhouette), stars, nebula, galaxy.
Since 2026-12-27 --kicker "LIVE NOW" always shows Greg AND Sam plus five small pictures of what we watch (meteors, volcanoes, storms, quakes, the Sun). The camera wall below is --old-look only.
Camera wall (Greg, 2026-12-22): --kicker "LIVE NOW" (the live stream's own thumbnails) puts six fresh pictures from the stream's cameras on the right,
so people see how much is on; keep t1/t2 to about 7 letters a word there. --no-wall turns it off. The red dot is only on pictures that are live this minute; the meteor and Moon tiles are Greg's own earlier captures. Pictures too dark, too old or missing are swapped for the next one.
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
a.add_argument('--pose', default='random', help='cam-wave, cam-point, sampeek, duo, rocket or random (default: a different one each time)');a.add_argument('--kicker', default=''); a.add_argument('--calm', action='store_true'); a.add_argument('--no-wall', action='store_true'); a.add_argument('--old-look', action='store_true'); a.add_argument('--out', default='thumb.jpg')
o = a.parse_args()
import datetime as _dt
_d = _dt.date.today()
def sam_hat(d):
    # same calendar as the stream page (samHat in index.src.html)
    import datetime as D
    md = (d.month, d.day)
    if md == (11, 15): return 'bday'  # Sam's birthday
    if (d.month == 12 and d.day > 25) or md == (1, 1): return 'ny'  # party hats Dec 26-Jan 1 (Greg, 2026-12-25)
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
XMAS = _d.month == 12 and _d.day <= 25
if o.kicker.upper().startswith('LIVE') and not o.old_look:   # the live stream: bold look since 2026-12-22 (thumbs/make_bold.py)
    import sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import make_bold
    _b = o.bg if (not o.bg or o.bg.startswith('http')) else 'data:image/jpeg;base64,' + base64.b64encode(open(o.bg, 'rb').read()).decode()
    asyncio.run(make_bold.live(o.theme, o.t1, o.t2, o.kicker, o.out, _b, HAT, XMAS)); raise SystemExit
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
W = 'https://volcview.wr.usgs.gov/ashcam-api/images/webcams/'; N = 'https://cdn.star.nesdis.noaa.gov/'; P = 'https://services.swpc.noaa.gov/images/animations/'
ME = pathlib.Path(__file__).resolve().parent.parent
# label, picture, fit (round pictures), kind: cam = must be fresh and bright enough. Only cameras that are on the stream (LW in index.src.html). Groups: one from each
WALL = [[('VOLCANO', W+'kilauea-v1-cam/current.jpg', 0, 'glow'), ('VOLCANO', W+'kilauea-v3-cam/current.jpg', 0, 'glow'), ('HEAT CAM', W+'kilauea-f1-cam/current.jpg', 0, 'glow')],
  [('EARTH', N+'GOES19/ABI/FD/GEOCOLOR/678x678.jpg', 1, ''), ('PACIFIC', N+'GOES18/ABI/FD/GEOCOLOR/678x678.jpg', 1, '')],
  [('METEOR CAM', str(ME/'meteors'/'meteor-01.mp4'), 0, 'clip')],
  [('THE SUN', P+'suvi/primary/304/latest.png', 1, ''), ('THE SUN', P+'suvi/primary/171/latest.png', 1, '')],
  [('SNOW CAM', W+'ys-lake/current.jpg', 0, 'cam'), ('SNOW CAM', W+'rainier-puyallup-PR04/current.jpeg', 0, 'cam'), ('HOT SPRING', W+'ys-bbsn/current.jpg', 0, 'cam'), ('USA', N+'GOES19/ABI/CONUS/GEOCOLOR/1250x750.jpg', 0, '')],
  [('TELESCOPE', str(ME/'gallery'/'seestar'/'moon-2025-10-06.jpg'), 0, 'file'), ('TELESCOPE', str(ME/'gallery'/'seestar'/'moon-2026-02-27.jpg'), 0, 'file')]]
def wall_pic(u, kind):
    import io, time, subprocess, email.utils, urllib.request
    from PIL import Image, ImageStat
    if kind == 'clip':   # the brightest moment of a real meteor from Greg's own camera
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', u, '-vf', 'format=gbrp,lagfun=decay=1,format=yuvj420p', '-update', '1', '-q:v', '3', '-f', 'image2', '-y', '/tmp/wall_clip.jpg']); d = open('/tmp/wall_clip.jpg', 'rb').read()
    elif kind == 'file': d = open(u, 'rb').read()
    else:
        q = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 OurNightSky'}), timeout=25); d = q.read()
        t = q.headers.get('last-modified')
        if kind and (not t or time.time() - email.utils.parsedate_to_datetime(t).timestamp() > 5400): return None
    im = Image.open(io.BytesIO(d)).convert('RGB'); w, h = im.size
    if kind == 'cam' and (ImageStat.Stat(im.convert('L')).mean[0] < 45 or ImageStat.Stat(im.convert('L')).stddev[0] < 14): return None   # night or fog
    if kind == 'glow':   # crop in on what shines (dark picture) so it reads at phone size
        g = im.convert('L').crop((0, int(h*.08), w, int(h*.92))); m = ImageStat.Stat(g).mean[0]
        if m < 45:
            b = g.point(lambda v: 255 if v > 150 else 0).getbbox()
            if not b: return None
            cx, cy = (b[0]+b[2])//2, (b[1]+b[3])//2 + int(h*.08); cw = max(w//3, min(w, int((b[2]-b[0])*2.2))); ch = cw*2//3; x = max(0, min(w-cw, cx-cw//2)); y = max(0, min(h-ch, cy-ch//2)); im = im.crop((x, y, x+cw, y+ch))
    if h > w * 1.3: im = im.crop((0, (h - int(w*.72))//2, w, (h + int(w*.72))//2))
    im.thumbnail((900, 900)); o_ = io.BytesIO(); im.save(o_, 'JPEG', quality=88); return 'data:image/jpeg;base64,' + base64.b64encode(o_.getvalue()).decode()
def wall():
    out = []
    for grp in WALL:
        for lab, u, fit, kind in grp:
            try: d = wall_pic(u, kind)
            except Exception as e: print('wall:', lab, 'skipped', type(e).__name__); d = None
            if d: out.append([lab, d, fit, kind not in ('clip', 'file')]); break
    return out if len(out) == 6 else []
WALLP = wall() if o.kicker.upper().startswith('LIVE') and not o.no_wall else []
if WALLP and o.pose in ('duo', 'rocket'): o.pose = 'sampeek'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        url = pathlib.Path(__file__).with_name('thumb.html').resolve().as_uri() + '?' + urllib.parse.urlencode(
            {'t1': o.t1, 't2': o.t2, 'kicker': o.kicker, 'pose': 'cam' if o.pose.startswith('cam') else o.pose, **({'xmas': '1'} if XMAS else {}), **({'hat': HAT} if HAT else {}), **({'calm': '1'} if o.calm else {}), **({'wall': '1'} if WALLP else {})})
        await pg.goto(url)
        if bg: await pg.evaluate("u=>{for(const id of ['bg','hero'])document.getElementById(id).style.backgroundImage=`url(\"${u}\")`}", bg)
        if WALLP: await pg.evaluate("w=>{const g=document.getElementById('wall');for(const [n,u,f,live] of w){const d=document.createElement('div');if(f)d.className='fit';d.style.backgroundImage=`url(\"${u}\")`;const s=document.createElement('span');s.textContent=n;d.append(s);if(live)d.append(document.createElement('i'));g.append(d)}}", WALLP)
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
