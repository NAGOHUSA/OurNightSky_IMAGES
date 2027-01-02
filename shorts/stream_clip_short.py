#!/usr/bin/env python3
"""Shorts made from the live stream's own content (Greg, 2027-01-02: "Can we start making shorts from the content on the
channel? Like news stories, interesting webcam captures, and the daily lessons? Also maybe some shorts that show how the
channel engagement works with QR codes, chats and the app. Make this part of the daily routine.")

Four source types, all real channel content, nothing AI-generated:
  news    the Space News desk on the stream page (?scene=news), with the headline that is on air
  camera  a sky camera catch: the "Caught on camera" screen (?scene=meteor) plus Greg's ORIGINAL meteor clip, replayed
          in slow motion (frames only, never re-encoded or brightened)
  lesson  the daily Greg & Sam Explain lesson as it plays on the stream (?scene=lesson), cut to one punchy fact
  engage  how viewers play along: the QR code screen ("Your phone is the controller"), Spot Sam in chat, and real
          screen captures of live.ournightsky.us/play on a phone

usage (run on the box or the Mac, NEVER on the Oracle stream server: it renders with headless Chrome):
  python3 shorts/stream_clip_short.py --date 2027-01-02 --out DIR [--kinds news,camera,lesson,engage1,engage2]
         [--plan FILE.json] [--clips FILE.json] [--port 8765] [--nolog] [--stills]
  --plan    optional JSON with hand-written hooks, beats, titles for a day (see shorts/stream-clips/2027-01-02-plan.json).
            Without it the script writes plain automatic copy from the stream's own text.
  --clips   optional JSON listing extra sky camera clips, e.g. new ones copied from the Mac meteor folder or Drive:
            [{"file": "/path/clip.mp4", "date": "Jan 2, 2027, 3:10 AM ET", "title": "..."}]
  --stills  save check frames instead of the mp4
Needs playwright + Chrome (or CHROME_PATH), ffmpeg, Pillow, numpy. Output per Short in DIR:
  <kind>.mp4, <kind>.json (what was used), <kind>-youtube.txt, <kind>-instagram.txt, <kind>-tiktok.txt, <kind>-titles.txt
and contact-<kind>.jpg with check frames. 1080x1920, 30 fps, 12 to 15 s, H.264, under 3.7 MB.
Style rules: hook on screen from frame 0 with a punch-in, beats of 2.5 s or less, Sam on screen the whole time with his own
lines, one checked fact in the middle, a punchline with a sound, fresh music from shorts/music_pool.py, a 2 s LIVE end card
with the like and subscribe line tied to Sam and "Keep looking up!". Safe area: words and Sam stay in y 250 to 1310,
x 75 to 1005, and left of x 890 below y 1030.
Privacy: the stream footer ("This page sponsored by ...") is cut off every capture, the phone page is captured with the
city and leaderboard names hidden, and no viewer names are shown.
"""
import argparse
import pickle
import asyncio
import base64
import datetime
import html
import http.server
import io
import json
import os
import pathlib
import re
import socketserver
import subprocess
import sys
import tempfile
import threading

D = pathlib.Path(__file__).resolve().parent
R = D.parent
sys.path.insert(0, str(D))

try:
    import numpy as np
    from PIL import Image, ImageFilter, ImageEnhance
except ImportError as e:  # pragma: no cover
    raise SystemExit(f'missing library: {e}')

W, H, FPS = 1080, 1920, 30
TOP, BOTTOM, SIDE, RIGHT = 250, 1310, 75, 890
LIVE = 'https://www.youtube.com/@ournightskyus/live'
PLAY = 'https://live.ournightsky.us/play/'
APP = 'https://apps.apple.com/us/app/our-night-sky-devotionals/id6751737620'
TRAILER = 'MP7SDSOf1oc'
KINDS = ['news', 'camera', 'lesson', 'engage1', 'engage2']
STREAM_FOOTER_Y = 684          # the stream page footer with supporter names starts below this line (1280x720 page)


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# ---------------------------------------------------------------- local copy of the stream page
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(port):
    handler = lambda *a, **k: Quiet(*a, directory=str(R), **k)
    try:
        srv = socketserver.TCPServer(('127.0.0.1', port), handler)
    except OSError:
        srv = socketserver.TCPServer(('127.0.0.1', 0), handler)   # port taken: use any free one
        port = srv.server_address[1]
    srv.port = port
    srv.allow_reuse_address = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def chrome_path():
    for p in (os.environ.get('CHROME_PATH'), '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'):
        if p and os.path.exists(p):
            return p
    return None


HIDE_PLAY_JS = r"""
(() => {
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const hide = [];
  while (walk.nextNode()) {
    const t = walk.currentNode.textContent || '';
    if (/Watching from/i.test(t) || /not right\? change city/i.test(t)) hide.push(walk.currentNode.parentElement);
  }
  hide.forEach(e => { e.style.visibility = 'hidden'; });
  // leaderboard cards list viewer names: hide the whole card
  document.querySelectorAll('section,div,article').forEach(c => {
    const h = c.querySelector('h1,h2,h3');
    if (h && /Spotters|Stargazers|leaderboard/i.test(h.textContent || '') && c.textContent.length < 900) c.style.visibility = 'hidden';
  });
})()
"""


class Capture:
    """Headless Chrome captures of the stream page and the play page."""

    def __init__(self, port):
        self.base = f'http://127.0.0.1:{port}'

    async def __aenter__(self):
        from playwright.async_api import async_playwright
        self.pw = await async_playwright().start()
        self.browser = await self.pw.chromium.launch(**({'executable_path': chrome_path()} if chrome_path() else {}),
                                                     args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        return self

    async def __aexit__(self, *a):
        await self.browser.close()
        await self.pw.stop()

    async def record(self, query, secs, fps, until_text=None, selector=None, max_wait=90):
        """Frames of a stream scene. If until_text is given, start once that selector shows the text."""
        pg = await self.browser.new_page(viewport={'width': 1280, 'height': 720})
        cdp = await pg.context.new_cdp_session(pg)
        await pg.goto(f'{self.base}/index.html?{query}', wait_until='load', timeout=60000)
        if until_text and selector:
            waited = 0
            while waited < max_wait:
                try:
                    txt = await pg.evaluate(f'(document.querySelector({json.dumps(selector)})||{{}}).textContent||""')
                except Exception:
                    txt = ''
                if until_text.strip().lower() in txt.strip().lower():
                    break
                await pg.wait_for_timeout(500)
                waited += .5
            else:
                await pg.close()
                raise SystemExit(f'the stream page never showed: {until_text}')
        frames, stamps = [], []
        loop = asyncio.get_event_loop()
        t0 = loop.time()
        while loop.time() - t0 < secs:
            t = loop.time()
            shot = await cdp.send('Page.captureScreenshot', {'format': 'jpeg', 'quality': 92})
            im = Image.open(io.BytesIO(base64.b64decode(shot['data']))).convert('RGB')
            frames.append(im.crop((0, 0, 1280, STREAM_FOOTER_Y)))
            stamps.append(loop.time() - t0)
            await asyncio.sleep(max(0, 1 / fps - (loop.time() - t)))
        await pg.close()
        return Clip(frames, stamps, f'stream ?{query}')

    async def record_until(self, query, js_condition, secs, fps, max_wait=120):
        """Frames of a stream scene, starting once a JavaScript condition is true (e.g. Sam's visit bubble is on)."""
        pg = await self.browser.new_page(viewport={'width': 1280, 'height': 720})
        cdp = await pg.context.new_cdp_session(pg)
        await pg.goto(f'{self.base}/index.html?{query}', wait_until='load', timeout=60000)
        waited = 0.0
        while waited < max_wait:
            try:
                if await pg.evaluate(js_condition):
                    break
            except Exception:
                pass
            await pg.wait_for_timeout(250)
            waited += .25
        await pg.wait_for_timeout(700)
        frames, stamps = [], []
        loop = asyncio.get_event_loop()
        t0 = loop.time()
        while loop.time() - t0 < secs:
            t = loop.time()
            shot = await cdp.send('Page.captureScreenshot', {'format': 'jpeg', 'quality': 92})
            frames.append(Image.open(io.BytesIO(base64.b64decode(shot['data']))).convert('RGB').crop((0, 0, 1280, STREAM_FOOTER_Y)))
            stamps.append(loop.time() - t0)
            await asyncio.sleep(max(0, 1 / fps - (loop.time() - t)))
        await pg.close()
        return Clip(frames, stamps, f'stream ?{query}')

    async def phone(self, url=PLAY):
        """Capture individual cards on the play page, since its live cards change and move."""
        pg = await self.browser.new_page(viewport={'width': 430, 'height': 932}, device_scale_factor=2, is_mobile=True)
        await pg.goto(url, wait_until='load', timeout=60000)
        await pg.wait_for_timeout(4000)
        await pg.evaluate(HIDE_PLAY_JS)
        shots = []
        groups = [
            ['You pick what', 'Live game', 'Light up the map'],
            ['Spot Sam!'],
            ['Your sky right now'],
        ]
        js = r"""(names) => {
          const els = [...document.querySelectorAll('h1,h2,h3,h4,div,b,strong')];
          for (const name of names) {
            const hits = els.filter(e => e.offsetParent !== null && (e.innerText || '').includes(name));
            hits.sort((a,b) => (a.innerText||'').length - (b.innerText||'').length);
            if (!hits.length) continue;
            let c = hits[0];
            while (c.parentElement && c.getBoundingClientRect().width < 330) c = c.parentElement;
            while (c.parentElement) {
              const r = c.getBoundingClientRect(), q = c.parentElement.getBoundingClientRect();
              if (q.width > c.parentElement.parentElement.getBoundingClientRect().width) break;
              const st = getComputedStyle(c);
              if (st.backgroundColor !== 'rgba(0, 0, 0, 0)' && r.height > 80) break;
              if (q.height > 700) break;
              c = c.parentElement;
            }
            c.scrollIntoView({block:'center'});
            const r = c.getBoundingClientRect();
            return {x:r.x, y:r.y, width:r.width, height:r.height, name:name};
          }
          return null;
        }"""
        for names in groups:
            r = await pg.evaluate(js, names)
            if not r:
                raise SystemExit('play page card not found: ' + ', '.join(names))
            await pg.wait_for_timeout(300)
            await pg.evaluate(HIDE_PLAY_JS)
            # element screenshot keeps the whole card even if it is taller than the visible area
            img = Image.open(io.BytesIO(await pg.screenshot(full_page=True))).convert('RGB')
            scroll = await pg.evaluate('window.scrollY')
            x, y = max(0, r['x'] - 6), max(0, r['y'] + scroll - 6)
            box = (int(x * 2), int(y * 2), min(img.width, int((x + r['width'] + 12) * 2)), min(img.height, int((y + r['height'] + 12) * 2)))
            shots.append(img.crop(box))
        text = await pg.evaluate('document.body.innerText')
        await pg.close()
        return shots, text

class Clip:
    def __init__(self, frames, stamps, name):
        self.frames, self.stamps, self.name = frames, stamps, name

    def at(self, t):
        if not self.frames:
            raise SystemExit(f'no frames captured for {self.name}')
        i = min(range(len(self.stamps)), key=lambda k: abs(self.stamps[k] - t))
        return self.frames[i]

    def __len__(self):
        return len(self.frames)


def video_frames(path, fps=15):
    if pathlib.Path(path).suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp'):
        im = Image.open(path).convert('RGB')
        im.thumbnail((1920, 1920))
        return Clip([im.copy(), im.copy()], [0, 0], str(path))
    """Decode a clip to frames (read only; the original file is never changed)."""
    probe = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                     '-of', 'csv=p=0', str(path)], text=True).strip().split(',')
    w, h = int(probe[0]), int(probe[1])
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path), '-vf', f'fps={fps}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    n = len(raw) // (w * h * 3)
    arr = np.frombuffer(raw, np.uint8)[:n * w * h * 3].reshape(n, h, w, 3)
    frames = [Image.fromarray(arr[i]) for i in range(n)]
    return Clip(frames, [i / fps for i in range(n)], str(path))


def camera_rect(screen, t0):
    """The video window of the Caught on camera screen: the bright camera picture inside the dark page."""
    f = screen.at(t0 + 0.5).convert('L')
    a = np.asarray(f).astype(int)
    rows = [y for y in range(120, STREAM_FOOTER_Y) if a[y, 60:960].mean() > 55]
    if not rows:
        return [36, 188, 976, 638]
    top, bot = rows[0], rows[-1]
    mid = (top + bot) // 2
    cols = [x for x in range(0, 1000) if a[top + 8:bot - 8, x].mean() > 55]
    left, right = (cols[0], cols[-1]) if cols else (36, 976)
    return [int(left), int(top), int(right) + 1, int(bot) + 1]


def meteor_event(clip):
    """Second where a sky camera clip changes most against its first frames: the meteor or flash."""
    small = [np.asarray(f.convert('L').resize((240, 135))).astype(int) for f in clip.frames]
    base = np.median(np.stack(small[:max(2, min(5, len(small)))]), axis=0)
    score = [int(((s - base) > 28).sum()) for s in small]
    k = int(np.argmax(score))
    return clip.stamps[k], score[k]


# ---------------------------------------------------------------- overlays (Sam, captions, end card), same look as photo_short.py
LOOKS = [
    {'hook': '#ffe14d', 'style': 'plain', 'side': 'left', 'sam': 300, 'fact': ('#101a46', '#7ee8fa'), 'punch': '#ffe14d'},
    {'hook': '#ffffff', 'style': 'banner', 'side': 'right', 'sam': 310, 'fact': ('#3a1030', '#ff9ad5'), 'punch': '#7ee8fa'},
    {'hook': '#7ee8fa', 'style': 'outline', 'side': 'left', 'sam': 320, 'fact': ('#0f3326', '#9dffb0'), 'punch': '#ffd166'},
    {'hook': '#ffd166', 'style': 'banner', 'side': 'right', 'sam': 300, 'fact': ('#101a46', '#ffd166'), 'punch': '#ff9ad5'},
]
CTA = "Like and subscribe. It's like petting Sam!"

CSS = """*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;font-family:Outfit,sans-serif;color:#fff;overflow:hidden;position:relative}
.big{position:absolute;top:255px;left:75px;right:75px;text-align:center;font-weight:700;font-size:92px;line-height:1.02;letter-spacing:-2px;
-webkit-text-stroke:3px #080b20;paint-order:stroke fill;text-shadow:0 6px 0 #080b20,0 8px 24px #000;text-wrap:balance}
.hook{font-size:92px;line-height:.98}
.hookwrap{position:absolute;top:255px;left:75px;right:75px;text-align:center}
.hook.banner{position:relative;top:0;left:auto;right:auto;display:inline-block;background:var(--hc);color:#0a1030;padding:14px 34px 22px;border-radius:30px;text-shadow:none;-webkit-text-stroke:0;box-shadow:0 10px 30px #000a;width:max-content;max-width:900px;transform:rotate(-2deg)}
.hook.outline{-webkit-text-stroke:14px #0a1030;text-shadow:0 0 26px #ffffff55,0 8px 24px #000}
.factbox{position:absolute;top:255px;left:75px;right:75px;text-align:center;border:5px solid;border-radius:40px;padding:22px 32px 28px;box-shadow:0 10px 30px #000a}
.label{font-size:36px;font-weight:700;letter-spacing:3px;margin-bottom:8px}
.fact{font-size:54px;line-height:1.06;font-weight:700;text-wrap:balance}
#sam{position:absolute}#sam svg{width:100%;height:auto;display:block;filter:drop-shadow(0 6px 14px #000)}
#b{position:absolute;background:#fff;color:#0a1030;border-radius:40px;padding:24px 30px;font-size:56px;line-height:1.08;font-weight:700;box-shadow:0 8px 26px #000a;text-wrap:balance}
#b.p{font-size:62px}
.credit{position:absolute;font-size:24px;white-space:nowrap;font-weight:700;color:#fff;text-shadow:0 2px 8px #000,0 0 3px #000;max-width:520px}
.tag{position:absolute;font-size:30px;font-weight:700;color:#0a1030;background:#ffe14d;padding:6px 18px;border-radius:18px}
.end{position:absolute;inset:0;background:rgba(3,6,20,.70)}
.live{position:absolute;top:260px;left:50%;transform:translateX(-50%);background:#e8264f;color:#fff;font-weight:700;font-size:64px;padding:14px 44px;border-radius:44px;white-space:nowrap}
.live i{display:inline-block;width:26px;height:26px;border-radius:50%;background:#fff;margin-right:18px;vertical-align:middle}
.et{position:absolute;top:385px;left:70px;right:70px;text-align:center;font-weight:700;font-size:92px;line-height:1.05;text-shadow:0 4px 18px #000}
.cta{position:absolute;top:625px;left:75px;right:75px;text-align:center}
.cta span{display:inline-block;background:#fff;color:#0a1030;font-weight:700;font-size:52px;line-height:1.1;padding:20px 34px;border-radius:36px;box-shadow:0 8px 26px #000a;text-wrap:balance}
.es{position:absolute;top:790px;left:50px;right:50px;text-align:center;font-weight:700;font-size:70px;color:#ffe14d;text-shadow:0 4px 14px #000}
.url{position:absolute;top:905px;left:50px;right:50px;text-align:center;font-weight:700;font-size:50px;text-shadow:0 4px 14px #000}
.esam{position:absolute;left:50%;bottom:620px;transform:translateX(-50%);width:300px}.esam svg{width:300px;height:auto;display:block}
"""


def trim(im):
    box = im.getbbox()
    return (im.crop(box), box[0], box[1]) if box else (Image.new('RGBA', (1, 1)), 0, 0)


def sam_svg(pose):
    sam = (R / 'chars/sam.svg').read_text()
    if pose == 'surprised':
        sam = sam.replace('</svg>', '<ellipse cx="200" cy="252" rx="17" ry="21" fill="#7a2338"/><ellipse cx="200" cy="262" rx="10" ry="8" fill="#e8748a"/></svg>')
    return sam


async def overlays(spec):
    from playwright.async_api import async_playwright
    font = "@font-face{font-family:Outfit;font-weight:700;src:url(data:font/woff2;base64,%s)}" % base64.b64encode((D / 'outfit-latin-700-normal.woff2').read_bytes()).decode()
    look = LOOKS[spec['look']]
    e = html.escape
    left = look['side'] == 'left'
    sam_w = 235
    sam_left = 80 if left else 880 - sam_w
    sam_bottom = 1920 - 1305                      # Sam's feet at y=1305
    bub_left = sam_left + sam_w + 20 if left else 90
    bub_right = 865 if left else sam_left - 20
    css = CSS + f"""
:root{{--hc:{look['hook']}}}
#sam{{left:{sam_left}px;bottom:{sam_bottom}px;width:{sam_w}px}}
#b{{left:{bub_left}px;width:{bub_right - bub_left}px;bottom:{1920 - 1290}px}}
#b.p{{background:{look['punch']}}}
.hook{{color:{look['hook']}}}
.factbox{{background:{look['fact'][0]};border-color:{look['fact'][1]}}}.label{{color:{look['fact'][1]}}}
.credit{{top:1000px;{('left:340px' if left else 'left:80px')};text-align:left;max-width:530px}}
"""
    pages = []
    for b in spec['beats']:
        if b['type'] == 'h':
            if look['style'] == 'banner':
                pages.append(f'<div class="hookwrap"><div class="big hook banner">{e(b["text"])}</div></div>')
            else:
                pages.append(f'<div class="big hook {look["style"]}">{e(b["text"])}</div>')
        elif b['type'] == 'f':
            pages.append(f'<div class="factbox"><div class="label">TRUE SPACE FACT</div><div class="fact">{e(b["text"])}</div></div>')
        elif b['type'] in ('s', 'p'):
            pages.append(f'<div id="b" class="{"p" if b["type"] == "p" else ""}">{e(b["text"])}</div>')
        else:
            pages.append(f'<div class="big">{e(b["text"])}</div>')
    pages.append(f'<div id="sam">{sam_svg(spec.get("pose", "happy"))}</div>')
    pages.append(f'<div class="credit">{e(spec.get("credit", ""))}</div>')
    title = '<br>'.join(e(x) for x in spec.get('end_title', 'See it live\nwith Greg & Sam!').split('\n'))
    pages.append('<div class="end"></div><div class="live"><i></i>LIVE 24/7</div><div class="et">' + title + '</div>'
                 f'<div class="cta"><span>{e(spec.get("cta", CTA))}</span></div>'
                 '<div class="es">Keep looking up!</div><div class="url">youtube.com/@ournightskyus/live</div>'
                 f'<div class="esam">{sam_svg("happy")}</div>')
    out = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(**({'executable_path': chrome_path()} if chrome_path() else {}), args=['--no-sandbox'])
        pg = await browser.new_page(viewport={'width': W, 'height': H})
        hat = '.shat{display:none}.xhat{display:none}'
        for body in pages:
            await pg.set_content(f'<style>{font}{hat}{css}</style>{body}')
            await pg.evaluate('document.fonts.load("700 60px Outfit").then(()=>document.fonts.ready)')
            out.append(Image.open(io.BytesIO(await pg.screenshot(omit_background=True))).convert('RGBA').copy())
        await browser.close()
    n = len(spec['beats'])
    caps = []
    for b, im in zip(spec['beats'], out[:n]):
        sp = trim(im)
        if b['type'] in ('s', 'p'):
            caps.append(constrain(sp, (80, 1040, 880, 1300), center=False))
        else:
            caps.append(constrain(sp, (80, 255, 1000, PIC_TOP - 12), center=True))
    return {'caps': caps, 'sam': trim(out[n]), 'credit': trim(out[n + 1]) if spec.get('credit') else None, 'end': out[n + 2]}


def constrain(sprite, region, center=True):
    """Keep every caption inside its own band, above the picture or beside Sam."""
    im, x, y = sprite
    box = im.getchannel('A').point(lambda a: 255 if a >= 128 else 0).getbbox()
    if not box:
        return sprite
    l, tp, r, bt = box
    L, T, Rt, B = region
    k = min(1.0, (Rt - L) / (r - l), (B - T) / (bt - tp))
    if k < 1:
        im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.Resampling.LANCZOS)
        l, tp, r, bt = [v * k for v in box]
    if center:
        return im, round((L + Rt) / 2 - (l + r) / 2), round((T + B) / 2 - (tp + bt) / 2)
    x = min(max(x, L - l), Rt - r)
    y = min(max(y, T - tp), B - bt)
    return im, round(x), round(y)


def paste(frame, sprite, scale=1.0):
    im, x, y = sprite
    if scale != 1.0:
        nw, nh = max(1, round(im.width * scale)), max(1, round(im.height * scale))
        x += (im.width - nw) / 2
        y += (im.height - nh) / 2
        im = im.resize((nw, nh), Image.Resampling.BILINEAR)
    frame.paste(im, (round(x), round(y)), im)


def pop(t):
    if t >= .25:
        return 1.0
    return .8 + .2 * (t / .25)


# ---------------------------------------------------------------- picture layout
PIC_TOP, PIC_BOT = 455, 990          # the captured picture sits here; captions above, Sam and bubble below (down to 1300)


def fit_crop(im, crop, zoom=1.0, focus=(0.5, 0.5)):
    x, y, w, h = crop if crop else (0, 0, im.width, im.height)
    x, y = max(0, x), max(0, y)
    w, h = min(w, im.width - x), min(h, im.height - y)
    if zoom > 1.0:
        nw, nh = w / zoom, h / zoom
        cx, cy = x + focus[0] * w, y + focus[1] * h
        x = min(max(cx - nw / 2, x), x + w - nw)
        y = min(max(cy - nh / 2, y), y + h - nh)
        w, h = nw, nh
    return im.crop((int(x), int(y), int(x + w), int(y + h)))


def rounded(im, r=28):
    from PIL import ImageDraw
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    return m


class Renderer:
    def __init__(self, spec, lay, sources):
        self.spec, self.lay, self.sources = spec, lay, sources

    def source_frame(self, b, lt):
        src = self.sources[b.get('src', self.spec['kind'])]
        t = b.get('t', 0) + lt * b.get('speed', 1.0)
        if b.get('loop'):
            span = b['loop']
            t = b.get('t', 0) + ((lt * b.get('speed', 1.0)) % span)
        return src.at(t)

    def picture(self, b, lt, punch=1.0):
        parts = b.get('parts')
        canvas_w = W - 2 * SIDE
        if parts:   # side by side, e.g. the stream's QR screen and the phone page
            ims = []
            for p in parts:
                src = self.sources[p['src']]
                ims.append(fit_crop(src.at(p.get('t', 0) + lt * p.get('speed', 1.0)), p.get('crop'), p.get('zoom', 1.0) * punch, tuple(p.get('focus', (0.5, 0.5)))))
            gap = 24
            avail_h = PIC_BOT - PIC_TOP
            # scale each to the same height, then shrink together to fit the width
            hgt = avail_h
            widths = [im.width * hgt / im.height for im in ims]
            total = sum(widths) + gap * (len(ims) - 1)
            if total > canvas_w:
                k = canvas_w / total
                hgt, widths, total = hgt * k, [w * k for w in widths], canvas_w
            out = []
            x = (W - total) / 2
            y0 = PIC_TOP + (avail_h - hgt) / 2
            for im, w in zip(ims, widths):
                out.append((im.resize((max(1, int(w)), max(1, int(hgt))), Image.Resampling.LANCZOS), int(x), int(y0)))
                x += w + gap
            return out
        if b.get('stack'):      # vertical stack of parts of the same screen, so each part is larger on a phone
            ims = []
            for q in b['stack']:
                src = self.sources[q['src']]
                ims.append(fit_crop(src.at(q.get('t', 0) + lt * q.get('speed', 1.0)), q.get('crop'), q.get('zoom', 1.0), tuple(q.get('focus', (0.5, 0.5)))))
            gap = 12
            avail_h = PIC_BOT - PIC_TOP
            width = min(canvas_w, (avail_h - gap * (len(ims) - 1)) / sum(im.height / im.width for im in ims))
            heights = [max(1, int(width * im.height / im.width)) for im in ims]
            y = PIC_TOP + (avail_h - sum(heights) - gap * (len(ims) - 1)) // 2
            out = []
            for im, hh in zip(ims, heights):
                out.append((im.resize((max(1, int(width)), hh), Image.Resampling.LANCZOS), int((W - width) / 2), int(y)))
                y += hh + gap
            return out
        im = fit_crop(self.source_frame(b, lt), b.get('crop'), b.get('zoom', 1.0) * punch, tuple(b.get('focus', (0.5, 0.5))))
        avail_h = PIC_BOT - PIC_TOP
        k = min(canvas_w / im.width, avail_h / im.height)
        im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.Resampling.LANCZOS)
        return [(im, (W - im.width) // 2, PIC_TOP + (avail_h - im.height) // 2)]

    def background(self, pics):
        im = pics[0][0]
        # blur a small copy and scale it up: same look, much faster
        bw, bh = W // 8, H // 8
        k = max(bw / im.width, bh / im.height)
        bg = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.Resampling.BILINEAR)
        l, tp = (bg.width - bw) // 2, (bg.height - bh) // 2
        bg = bg.crop((l, tp, l + bw, tp + bh)).filter(ImageFilter.GaussianBlur(5))
        bg = ImageEnhance.Brightness(bg).enhance(.38)
        bg = Image.blend(bg, Image.new('RGB', (bw, bh), (6, 10, 32)), .45)
        return bg.resize((W, H), Image.Resampling.BILINEAR)

    def at(self, t):
        sp, lay = self.spec, self.lay
        beats = sp['beats']
        end = t >= sp['body']
        i = next((k for k, b in enumerate(beats) if t < b['t1']), len(beats) - 1)
        b = beats[i]
        lt = t - b['t0']
        punch = 1.0
        if i == 0 and not end:
            if t < .17:
                punch = 1 + .22 * (t / .17)
            elif t < .5:
                punch = 1.22 - .10 * ((t - .17) / .33)
            else:
                punch = 1.12
        elif not end:
            punch = 1 + .03 * lt / b['sec']
        if sp['kind'] != 'camera':
            # keep text on the stream screens fully visible; only a quick opening pulse
            punch = 1 + .06 * (1 - abs(t - .15) / .15) if i == 0 and t < .3 else 1.0
        pics = self.picture(b, lt if not end else b['sec'], punch)
        fr = self.background(pics)
        for im, x, y in pics:
            fr.paste(im, (x, y), rounded(im))
        if end:
            fr.paste(lay['end'], (0, 0), lay['end'])
            return fr
        paste(fr, lay['sam'])
        if lay['credit']:
            paste(fr, lay['credit'])
        cap = lay['caps'][i]
        paste(fr, cap, 1.0 if i == 0 else pop(lt))
        return fr


def write_video(spec, rend, wav, out):
    n = int(round(spec['total'] * FPS))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', str(wav), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-maxrate', '1900k', '-bufsize', '3800k',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-af', 'pan=stereo|c0=c0|c1=c0,loudnorm=I=-14:TP=-2:LRA=11,aresample=44100',
           '-ac', '2', '-ar', '44100', '-t', f'{spec["total"]:.3f}', '-movflags', '+faststart', str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(rend.at(i / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit('ffmpeg failed')
    if out.stat().st_size >= 3_700_000:
        tmp = out.with_suffix('.small.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(out), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26',
                        '-maxrate', '1400k', '-bufsize', '2800k', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', str(tmp)], check=True)
        tmp.replace(out)



# ---------------------------------------------------------------- what the day offers
def load_news():
    return json.loads((R / 'news/today.json').read_text())['stories']


def load_lessons():
    return json.loads((R / 'lessons/feed.json').read_text())['lessons']


def lesson_for(date):
    ls = [l for l in load_lessons() if l['date'] <= date]
    return max(ls, key=lambda l: l['date']) if ls else load_lessons()[0]


def meteor_list():
    txt = (R / 'meteors/meteors.js').read_text()
    body = txt[txt.index('['):txt.rindex(']') + 1]
    try:
        items = json.loads(body)
    except json.JSONDecodeError:
        items = []
        for m in re.finditer(r'\{[^{}]*\}', body):
            try:
                items.append(json.loads(m.group(0)))
            except json.JSONDecodeError:
                pass
    return [m for m in items if str(m.get('file', '')).startswith('meteor-') and not re.match(r'meteor-\d\d\.mp4$', m['file'])]


def used_clips():
    used = set()
    for f in ('jokes.tsv',):
        p = D / f
        if p.exists():
            used |= set(re.findall(r'meteor-[\w-]+\.mp4', p.read_text()))
    logf = D / 'stream-clips' / 'used.tsv'
    if logf.exists():
        used |= set(re.findall(r'meteor-[\w-]+\.mp4', logf.read_text()))
    return used


def pick_camera(extra):
    cands = list(extra or []) + [{'file': 'meteors/' + m['file'], 'date': m.get('date', ''), 'title': m.get('title', '')} for m in sorted(meteor_list(), key=lambda m: m['file'] if re.match(r'meteor-\d{4}-', m['file']) else '', reverse=True)]
    used = used_clips() | PREVIOUS
    for c in cands:
        p = pathlib.Path(c['file'])
        p = p if p.is_absolute() else R / p
        if p.exists() and p.name not in used:
            return {**c, 'path': p}
    for c in cands:
        p = pathlib.Path(c['file'])
        p = p if p.is_absolute() else R / p
        if p.exists():
            return {**c, 'path': p, 'reused': True}
    raise SystemExit('no sky camera clip found')


def sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text or '') if s.strip()]


def short(text, n):
    text = text.strip()
    return text if len(text) <= n else text[:n - 1].rsplit(' ', 1)[0] + '...'


def auto_copy(kind, ctx):
    """Plain copy from the stream's own text, used when no --plan entry exists. Review it before scheduling."""
    if kind == 'news':
        s = ctx['story']
        fact = short(sentences(s['text'])[0], 40)
        return {'hook': short(s['headline'].upper(), 32), 'lines': [short(s.get('sam', 'Sam read the news!'), 40)],
                'fact': fact, 'punch': 'Sam says: stay tuned!', 'titles': [short(s['headline'], 55)],
                'about': s['headline'] + '. ' + s['text'], 'credit': 'Space News on our live stream'}
    if kind == 'lesson':
        l = ctx['lesson']
        idea = sentences(l.get('idea', ''))
        fact = short(idea[-1] if idea else l['title'], 40)
        sam = next((t for who, t in l.get('script', []) if who == 's'), 'Science is ruff!')
        return {'hook': short(l['title'].upper(), 32), 'lines': [short(sam, 40)], 'fact': fact, 'punch': 'Keep looking up, says Sam!',
                'titles': [short(l['title'], 55)], 'about': l.get('about', ''), 'credit': f"Greg & Sam Explain: {l['title']}"}
    if kind == 'camera':
        c = ctx['clip']
        return {'hook': 'OUR SKY CAMERA CAUGHT THIS', 'lines': ['Did you see it?!'], 'fact': 'A meteor is a bit of space dust burning up',
                'punch': 'I blinked. Classic me.', 'titles': [short('Sky Camera Catch: ' + (c.get('title') or 'a real meteor'), 55)],
                'about': f"Caught on our sky camera, {c.get('date', '')}.", 'credit': f"Greg's sky camera, {c.get('date', '')}".strip(', ')}
    if kind == 'engage1':
        return {'hook': 'YOUR PHONE IS THE CONTROLLER', 'lines': ['Scan the QR code on the stream!'], 'fact': 'Vote, trivia and Spot Sam, right from your phone',
                'punch': 'I run this stream. Mostly.', 'titles': ['Your Phone Is the Controller'], 'about': 'Scan the QR code on the live stream to play along.',
                'credit': 'Our live stream and live.ournightsky.us/play'}
    return {'hook': 'SAM IS HIDING ON THE STREAM', 'lines': ['Type SAM in chat when you see me!'], 'fact': 'Spot Sam: first to spot him gets 5 stars',
            'punch': 'Found me? Good human!', 'titles': ['Spot Sam on Our Live Stream'], 'about': 'Type SAM in chat or tap Spot Sam on your phone.',
            'credit': 'Our live stream and live.ournightsky.us/play'}


def build_spec(kind, date, copy, ctx):
    beats_txt = [('h', copy['hook'])]
    lines = list(copy.get('lines', []))
    beats_txt.append(('s', lines[0] if lines else 'Look!'))
    beats_txt.append(('f', copy['fact']))
    if len(lines) > 1:
        beats_txt.append(('t', lines[1]))
    beats_txt.append(('p', copy['punch']))
    n = len(beats_txt)
    end_sec = 2.0
    body = 12.6 if n <= 4 else 13.0
    secs = {'h': 1.8}
    rest = body - 1.8
    each = round(rest / (n - 1), 3)
    beats, t = [], 0.0
    for typ, text in beats_txt:
        s = 1.8 if typ == 'h' else each
        beats.append({'type': typ, 'text': text, 'sec': s, 't0': t, 't1': round(t + s, 3)})
        t = round(t + s, 3)
    look = (datetime.date.fromisoformat(date).toordinal() + KINDS.index(kind)) % len(LOOKS)
    spec = {'kind': kind, 'date': date, 'beats': beats, 'body': t, 'total': round(t + end_sec, 3), 'look': look,
            'credit': copy.get('credit', ''), 'sfx': copy.get('sfx', 'rimshot'), 'pose': copy.get('pose', 'surprised' if kind in ('camera', 'news') else 'happy'),
            'end_title': copy.get('end_title', 'See it live\nwith Greg & Sam!'), 'cta': copy.get('cta', CTA)}
    for i, b in enumerate(beats):
        b.setdefault('move', 'cut' if i == 0 else 'whip')
        assert len(b["text"]) <= 60, f'{kind}: text too long ({len(b["text"])}): {b["text"]}'
        assert not re.search('[\u2013\u2014]', b['text']), f'long dash in {b["text"]}'
    return spec


def place_sources(kind, spec, ctx):
    """Which captured source and crop each beat shows."""
    beats = spec['beats']
    n = len(beats)
    if kind == 'news':
        t0 = ctx['news_t0']
        head = {'src': 'news', 'crop': [766, 176, 466, 196], 't': t0}
        both = {'stack': [{'src': 'news', 'crop': [40, 250, 704, 275], 't': t0},
                          {'src': 'news', 'crop': [768, 178, 462, 112], 't': t0}]}
        desk = {'src': 'news', 'crop': [40, 128, 704, 397], 't': t0}
        seq = [both, head, desk, both]
        for i, b in enumerate(beats):
            b.update(seq[i % len(seq)])
    elif kind == 'lesson':
        full = [40, 113, 946, 528]
        ts = ctx['lesson_times']
        for i, b in enumerate(beats):
            b.update(src='lesson', crop=full, t=ts[min(i, len(ts) - 1)], speed=1.0)
    elif kind == 'camera':
        ev = ctx['event']
        x0, y0, x1, y1 = ctx['cam_rect']
        fx, fy = ctx['event_xy']
        w, h = ctx.get('clip_size', [1920, 1080])
        full = [0, 0, w, h]
        # a wide close-up around the event, keeping the original proportions
        zw, zh = w * .55, h * .55
        zx = min(max(fx * w - zw / 2, 0), w - zw)
        zy = min(max(fy * h - zh / 2, 0), h - zh)
        zoom = [int(zx), int(zy), int(zw), int(zh)]
        start = max(0, ev - .15)
        seq = [
            {'src': 'clip', 'crop': zoom, 't': start, 'speed': .3, 'loop': 1.0},
            {'src': 'camclip', 'crop': [x0, y0, x1 - x0, y1 - y0], 't': max(0, ev - .4), 'speed': .4, 'loop': 1.6},
            {'src': 'clip', 'crop': zoom, 't': max(0, ev - .2), 'speed': .25, 'loop': 1.0},
            {'src': 'clip', 'crop': full, 't': max(0, ev - .4), 'speed': .4, 'loop': 1.6},
        ]
        if ctx.get('still'):
            seq = [{'src': 'clip', 'crop': full, 't': 0}, {'src': 'clip', 'crop': [int(w*.1), int(h*.1), int(w*.8), int(h*.8)], 't': 0},
                   {'src': 'clip', 'crop': full, 't': 0}, {'src': 'clip', 'crop': [int(w*.15), int(h*.15), int(w*.7), int(h*.7)], 't': 0}]
        for i, b in enumerate(beats):
            b.update(seq[i % len(seq)])
    elif kind == 'engage1':
        app = [488, 130, 748, 390]
        seq = [
            {'src': 'app', 'crop': app, 't': 0},
            {'stack': [{'src': 'app', 'crop': [495, 140, 505, 105], 't': 0}, {'src': 'app', 'crop': [500, 290, 510, 135], 't': 0}]},
            {'parts': [{'src': 'app', 'crop': [1022, 252, 205, 215], 't': 0}, {'src': 'phone_spot', 'crop': None, 't': 0}]},
            {'stack': [{'src': 'phone_spot', 't': 0}, {'src': 'phone0', 't': 0}]},
        ]
        for i, b in enumerate(beats):
            b.update(seq[i % len(seq)])
    else:
        full = [0, 250, 820, 390]
        seq = [
            {'src': 'spot', 'crop': full, 't': 0},
            {'stack': [{'src': 'spot', 'crop': [0, 300, 430, 245], 't': 0}, {'src': 'phone_spot', 't': 0}]},
            {'src': 'phone_sky', 't': 0},
            {'src': 'spot', 'crop': full, 't': 0},
        ]
        for i, b in enumerate(beats):
            b.update(seq[i % len(seq)])
    # a plan may override crops per beat: "shots": [{...}, ...]
    return spec


# ---------------------------------------------------------------- captions
def links_tail():
    p = D / 'links.txt'
    if not p.exists():
        return ''
    txt = p.read_text()
    i = txt.find('📱')
    return txt[i:].strip() if i >= 0 else ''


def captions(kind, copy, spec, related):
    titles = list(copy.get('titles') or [''])
    base = titles[0].rstrip('. ')
    fallbacks = {
        'news': ['Space News: ' + base, base + ' with Greg & Sam'],
        'camera': ['Caught on Our Sky Camera: ' + base, 'Sam Reacts to Our Sky Camera Catch'],
        'lesson': ['Greg & Sam Explain: ' + base, 'Sam Wants to Know: ' + base],
        'engage1': ['Your Phone Is the Controller', 'Scan the Code and Play Along Live'],
        'engage2': ['Can You Spot Sam on Our Live Stream?', 'Type SAM When You See Him'],
    }
    for f in fallbacks[kind]:
        if len(titles) >= 3:
            break
        if f not in titles:
            titles.append(f if len(f) <= 70 else short(f, 68))
    about = copy.get('about', '').strip()
    yt = copy.get('youtube') or (
        f"{LIVE}\n\n"
        f"{about}\n\n"
        "Like and subscribe. It's like petting Sam!\n\n"
        + links_tail())
    if not yt.startswith('🔴') and LIVE not in yt.split('\n')[0]:
        yt = f"{LIVE}\n\n" + yt
    ig = copy.get('instagram') or (
        f"{titles[0]}\n\n{about}\n\nWatch the live stream with Greg & Sam: link in bio.\n"
        "Like and follow. It's like petting Sam!\n\nKeep looking up!\n\n"
        "#OurNightSky #astronomy #nightsky #GregAndSam #shorts")
    tt = copy.get('tiktok') or (
        f"{titles[0]} Watch live with Greg & Sam, link in bio. Like and follow, it's like petting Sam! Keep looking up! "
        "#OurNightSky #space #astronomy")
    meta = (f"Title: {titles[0]}\n\nDescription:\n{yt}\n\nRelated video: {related}\n"
            "Audience: No, it's not made for kids\nVisibility: draft only, not uploaded\n")
    tl = '\n'.join(f"{i + 1}. {t}  ({len(t)} characters)" for i, t in enumerate(titles[:3]))
    tl += f"\n\nThumbnail concept: {copy.get('thumbnail', 'A frame from this Short with Sam, in the current thumbnail style.')}\n"
    for txt in (yt, ig, tt, tl):
        assert not re.search('[\u2013\u2014]', txt), 'long dash in caption'
    return meta, ig, tt, tl


def related_for(kind, copy):
    if copy.get('related'):
        return copy['related']
    if kind == 'camera':
        if copy.get('_date', '') <= '2027-01-14':
            if copy.get('_still'):
                return 'matching long video for this telescope target (see RELATED VIDEO TEST in CLAUDE.md)'
            return 'woCSJHaObjE (meteor guide), or a newer matching public meteor guide (Related video test through Jan 14, 2027)'
        return 'channel trailer ' + TRAILER + ' (or the matching long video if the Related video test was kept)'
    if kind == 'lesson' and copy.get('lesson_yt'):
        return str(copy['lesson_yt'])
    return 'channel trailer ' + TRAILER


# ---------------------------------------------------------------- gather the day's sources
async def gather(kinds, date, port, extra_clips, plan):
    sources, ctx = {}, {}
    async with Capture(port) as cap:
        if 'news' in kinds:
            stories = load_news()
            idx = plan.get('news', {}).get('story')
            if idx is None:
                idx = next((i for i, s in enumerate(stories) if s['headline'] not in PREVIOUS), 0)
            story = stories[idx]
            ctx['story'] = story
            log('news: capturing', story['headline'])
            clip = await cap.record('scene=news', 6, 3, until_text=story['headline'], selector='#nwH')
            sources['news'] = clip
            ctx['news_t0'] = 1.0
        if 'lesson' in kinds:
            l = lesson_for(date)
            ctx['lesson'] = l
            log('lesson: capturing', l['title'])
            ts = plan.get('lesson', {}).get('times') or [4, 14, 25, 36]
            clip = await cap.record('scene=lesson&mw=day', min(float(l.get('sec', 90)) - 4, max(ts) + 4), 1.5)
            sources['lesson'] = clip
            ctx['lesson_times'] = ts
        if 'camera' in kinds:
            c = pick_camera(extra_clips)
            if plan.get('camera', {}).get('file'):
                p = pathlib.Path(plan['camera']['file'])
                p = p if p.is_absolute() else R / p
                c = {'file': str(p), 'path': p, 'date': plan['camera'].get('date', ''), 'title': plan['camera'].get('title', '')}
            ctx['clip'] = c
            log('camera: clip', c['path'].name)
            clip = video_frames(c['path'])
            sources['clip'] = clip
            ev, score = meteor_event(clip)
            ctx['event'] = ev
            log(f'camera: event at {ev:.2f} s (score {score})')
            screen = await cap.record('scene=meteor', 4, 3)
            sources['camscreen'] = screen
            # first moment the camera picture is showing on the stream screen
            ctx['cam_t0'] = 0
            for i, f in enumerate(screen.frames):
                g = np.asarray(f.convert('L').crop((200, 300, 800, 560))).mean()
                if g > 60:
                    ctx['cam_t0'] = screen.stamps[i]
                    break
            rect = camera_rect(screen, ctx['cam_t0'])
            ctx['cam_rect'] = rect
            framed = []
            base_screen = screen.at(ctx['cam_t0'] + 0.5).copy()
            x0, y0, x1, y1 = rect
            for f in clip.frames:
                bg = base_screen.copy()
                bg.paste(f.resize((x1 - x0, y1 - y0), Image.Resampling.LANCZOS), (x0, y0))
                framed.append(bg)
            sources['camclip'] = Clip(framed, list(clip.stamps), 'clip inside the Caught on camera screen')
            w, h = clip.frames[0].size
            # zoom on the event: find where it happened
            small = [np.asarray(f.convert('L')).astype(int) for f in clip.frames]
            base = np.median(np.stack(small[:4]), axis=0)
            k = min(range(len(clip.stamps)), key=lambda i: abs(clip.stamps[i] - ev))
            d = small[k] - base
            ys, xs = np.nonzero(d > 40)
            cx, cy = (float(np.median(xs)), float(np.median(ys))) if len(xs) else (w / 2, h / 2)
            cw, ch = w * .42, h * .42
            x0 = min(max(cx - cw / 2, 0), w - cw)
            y0 = min(max(cy - ch / 2, 0), h - ch)
            ctx['clip_zoom'] = [int(x0), int(y0), int(cw), int(ch)]
            ctx['clip_size'] = [w, h]
            ctx['still'] = c['path'].suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp')
            ctx['event_xy'] = [round(cx / w, 3), round(cy / h, 3)]
        if 'engage1' in kinds or 'engage2' in kinds:
            shots, text = await cap.phone()
            sources['phone0'] = Clip([shots[0]], [0], 'play page top')
            # Spot Sam card and sky report buttons, found by scrolling; fall back to fixed shots
            spot = next((s for s in shots if True), shots[0])
            sources['phone_spot'] = Clip([shots[min(1, len(shots) - 1)]], [0], 'play page spot sam')
            sources['phone_sky'] = Clip([shots[min(2, len(shots) - 1)]], [0], 'play page sky reports')
            ctx['phone_shots'] = len(shots)
        if 'engage1' in kinds:
            sources['app'] = await cap.record_until('scene=app', r"""(() => [...document.querySelectorAll('div,span,p')].some(e => {
              if ((e.innerText || '').trim() !== 'Scan to play') return false;
              const r = e.getBoundingClientRect();
              if (r.width < 1 || r.height < 1) return false;
              for (let n = e; n; n = n.parentElement) {
                const s = getComputedStyle(n);
                if (s.display === 'none' || s.visibility === 'hidden' || Number(s.opacity) < .9) return false;
              }
              return true;
            }))()""", 3, 2)
        if 'engage2' in kinds:
            g = await cap.record_until('scene=gallery&sam=3&awake=1', "(()=>{const e=document.getElementById('samB');return !!e && e.classList.contains('on')})()", 3.0, 4)
            log(f'engage2: Spot Sam frames {len(g)}')
            sources['spot'] = g
            sources['map'] = await cap.record('scene=map', 3, 1)
    return sources, ctx


def crop_phone(sources):
    """Phone captures are already individual cards from live.ournightsky.us/play."""
    return None


TAB, NL = chr(9), chr(10)
PREVIOUS = set()


def history_path(args):
    return pathlib.Path(args.history) if args.history else pathlib.Path(args.out).resolve().parent / 'stream-clips-history.tsv'


async def run(args):
    import music_pool
    import photo_short
    date = args.date
    kinds = KINDS if args.kinds == 'all' else [k.strip() for k in args.kinds.split(',')]
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    plan = json.loads(pathlib.Path(args.plan).read_text()) if args.plan else {}
    extra = json.loads(pathlib.Path(args.clips).read_text()) if args.clips else []
    srv = serve(args.port)
    if srv:
        args.port = srv.port
    try:
        if args.cache and pathlib.Path(args.cache).exists():
            with open(args.cache, 'rb') as f:
                sources, ctx = pickle.load(f)
            log('using saved captures from', args.cache)
        else:
            global PREVIOUS
            PREVIOUS = set()
            if history_path(args).exists():
                for line in history_path(args).read_text().splitlines()[1:]:
                    row = line.split('	')
                    if len(row) >= 3 and row[0] != date:
                        PREVIOUS.add(row[2])
            sources, ctx = await gather(kinds, date, args.port, extra, plan)
            crop_phone(sources)
            if args.cache:
                pathlib.Path(args.cache).parent.mkdir(parents=True, exist_ok=True)
                with open(args.cache, 'wb') as f:
                    pickle.dump((sources, ctx), f, protocol=4)
    finally:
        if srv:
            srv.shutdown()
    report = []
    used_music = set()
    for kind in kinds:
        copy = {**auto_copy(kind, ctx), **plan.get(kind, {})}
        spec = build_spec(kind, date, copy, ctx)
        place_sources(kind, spec, ctx)
        for b, o in zip(spec['beats'], copy.get('shots', [])):
            b.update(o)
        key = f"streamclip|{date}|{kind}|{spec['beats'][0]['text']}"
        music = music_pool.pick(date, copy.get('music'), key)
        if not copy.get('music'):
            hist_rows = []
            if history_path(args).exists():
                hist_rows = [l.split('	') for l in history_path(args).read_text().splitlines()[1:]]
            d0 = datetime.date.fromisoformat(date)
            recent = {}
            rows = [(r[0], r[1]) for r in music_pool._log_rows()] + [(r[0], r[4]) for r in hist_rows if len(r) > 4]
            for day, m in rows:
                try:
                    if abs((d0 - datetime.date.fromisoformat(day)).days) <= 3:
                        recent[m] = recent.get(m, 0) + 1
                except ValueError:
                    pass
            if music in used_music:
                options = [m for m in music_pool.STYLES if m not in used_music]
                start = (d0.toordinal() + len(used_music)) % len(options)
                options = options[start:] + options[:start]
                music = min(options, key=lambda m: recent.get(m, 0))
        used_music.add(music)
        spec['music'] = music
        lay = await overlays(spec)
        rend = Renderer(spec, lay, sources)
        stem = out / kind
        if args.stills:
            ts = [0.1] + [b['t0'] + b['sec'] / 2 for b in spec['beats'][1:]] + [spec['body'] + 1.0]
            ims = [rend.at(t) for t in ts]
            sheet = Image.new('RGB', (270 * len(ims), 480))
            for i, im in enumerate(ims):
                sheet.paste(im.resize((270, 480)), (270 * i, 0))
            sheet.save(out / f'contact-{kind}.jpg', quality=90)
            report.append(f'{kind}: stills')
            continue
        with tempfile.TemporaryDirectory() as td:
            wav = pathlib.Path(td) / 'a.wav'
            photo_short.audio(spec, wav)
            write_video(spec, rend, wav, stem.with_suffix('.mp4'))
        ts = [0.1] + [b['t0'] + b['sec'] / 2 for b in spec['beats'][1:]] + [spec['body'] + 1.0]
        ims = [rend.at(t) for t in ts]
        sheet = Image.new('RGB', (270 * len(ims), 480))
        for i, im in enumerate(ims):
            sheet.paste(im.resize((270, 480)), (270 * i, 0))
        sheet.save(out / f'contact-{kind}.jpg', quality=90)
        copy['_date'] = date
        if kind == 'camera':
            copy['_still'] = ctx.get('still', False)
        if kind == 'lesson' and ctx['lesson'].get('yt'):
            copy.setdefault('lesson_yt', ctx['lesson']['yt'])
        related = related_for(kind, copy)
        meta, ig, tt, tl = captions(kind, copy, spec, related)
        stem.with_name(f'{kind}-youtube.txt').write_text(meta)
        stem.with_name(f'{kind}-instagram.txt').write_text(ig.strip() + '\n')
        stem.with_name(f'{kind}-tiktok.txt').write_text(tt.strip() + '\n')
        stem.with_name(f'{kind}-titles.txt').write_text(tl)
        info = {'kind': kind, 'date': date, 'music': spec['music'], 'beats': [(b['type'], b['text'], b['sec']) for b in spec['beats']],
                'total': spec['total'], 'related': related}
        if kind == 'news':
            info['story'] = ctx['story']['headline']
        if kind == 'lesson':
            info['lesson'] = ctx['lesson']['slug']
        if kind == 'camera':
            info['clip'] = pathlib.Path(ctx['clip']['path']).name
            info['event_s'] = ctx['event']
        stem.with_suffix('.json').write_text(json.dumps(info, indent=1))
        if not args.nolog:
            music_pool.log_use(date, spec['music'], key, stem.with_suffix('.mp4'))
            hp = history_path(args)
            source = info.get('story') or info.get('lesson') or info.get('clip') or kind
            new = not hp.exists()
            with hp.open('a') as f:
                if new:
                    f.write(TAB.join(['date', 'kind', 'source', 'file', 'music']) + NL)
                f.write(TAB.join([date, kind, source, str(stem.with_suffix('.mp4')), spec['music']]) + NL)
        mb = stem.with_suffix('.mp4').stat().st_size / 1e6
        line = f"{kind}: {stem.with_suffix('.mp4')} {spec['total']:.1f} s, {mb:.2f} MB, music {spec['music']}"
        print(line)
        report.append(line)
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--date', default=datetime.date.today().isoformat())
    ap.add_argument('--out', required=True)
    ap.add_argument('--kinds', default='all')
    ap.add_argument('--plan')
    ap.add_argument('--clips')
    ap.add_argument('--port', type=int, default=8791)
    ap.add_argument('--nolog', action='store_true')
    ap.add_argument('--stills', action='store_true')
    ap.add_argument('--cache', help='save captures to this local file and reuse them on a re-render; delete it to capture again')
    ap.add_argument('--history', help='history of rendered Shorts (default: stream-clips-history.tsv beside the output folder)')
    args = ap.parse_args()
    asyncio.run(run(args))


if __name__ == '__main__':
    main()

