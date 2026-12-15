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
a.add_argument('--kicker', default=''); a.add_argument('--calm', action='store_true'); a.add_argument('--out', default='thumb.jpg')
o = a.parse_args()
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
            {'t1': o.t1, 't2': o.t2, 'kicker': o.kicker, **({'calm': '1'} if o.calm else {})})
        await pg.goto(url)
        if bg: await pg.evaluate("u=>{for(const id of ['bg','hero'])document.getElementById(id).style.backgroundImage=`url(\"${u}\")`}", bg)
        cam = (pathlib.Path(__file__).resolve().parent.parent / 'chars' / 'cam.svg').read_text().replace('class="c-root"', 'class="c-root wave"')
        await pg.evaluate("s=>{document.getElementById('cam').innerHTML=s}", cam)
        await pg.wait_for_timeout(2500)
        await pg.wait_for_function('window.READY===true', timeout=20000); await pg.wait_for_timeout(500)
        await pg.screenshot(path=o.out, type='jpeg', quality=90); await b.close()
    print('ok', o.out, os.path.getsize(o.out), 'bytes')
asyncio.run(main())
