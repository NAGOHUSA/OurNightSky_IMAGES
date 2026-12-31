#!/usr/bin/env python3
"""Fast, funny Shorts from Greg's own astrophotos: a hook on the very first frame, quick cuts between crops of one photo,
Sam's setup and punchline, one science fact in the middle, and a short live plug. 1080x1920, 30 fps, 12 to 15 s,
H.264 (x264 veryfast), under 3.7 MB.
usage: python3 shorts/photo_short.py photo.json out.mp4 [--still 0.1,8,13 still.jpg]
       (needs playwright + chromium, ffmpeg, Pillow, numpy)

photo.json (Greg, 2026-12-30: fast paced, with a hook, and funny):
 {"date": "2027-01-06",                        day it goes public (Sam wears the Christmas hat Nov 28 to Dec 25)
  "src": "shorts/photos/mac-img-1054.jpg",    one of Greg's own photos (shorts/photos/, gallery/seestar/, gallery/instagram/). NEVER anyone else's.
  "credit": "Greg's Seestar S50, Nov 30, 2024",
  "hook": "SAM'S NEW JOB: STAR SITTER",       curiosity or joke hook, at most 32 characters. On screen from the first frame, with a zoom punch-in.
  "hook_sec": 1.8,                            1.5 to 2.5 s
  "beats": [
    {"type": "s", "text": "So many baby stars in Orion!",   "sec": 1.8, "zoom": 1.5, "focus": [0.40, 0.60]},
    {"type": "f", "text": "Orion Nebula: 1,500 light-years", "sec": 2.4, "zoom": 1.1, "focus": [0.45, 0.55], "move": "whip"},
    {"type": "s", "text": "I'll get them all to sleep!",     "sec": 1.8, "zoom": 1.8, "focus": [0.62, 0.34]},
    {"type": "s", "text": "Hush now, little star...",        "sec": 1.6, "zoom": 1.3, "focus": [0.35, 0.65]},
    {"type": "p", "text": "Nap time! ...Mine. Good night!",  "sec": 2.4, "zoom": 1.1, "focus": [0.45, 0.60]}
  ],
  "focus": [0.42, 0.60],                      optional: opening crop center, 0 to 1 across and down the photo
  "zoom": 1.0,                                optional: opening zoom (1 = whole width or height filled)
  "fit": false,                               optional true: show the whole photo on a blurred copy (automatic for square and landscape photos)
  "sfx": "rimshot",                           punchline sound: rimshot (with Sam's yips), boing or bark
  "end_sec": 2.0                              live 24/7 end card, 1.5 to 2.5 s
 }
 - Each beat is a new shot. type: "t" = big text at the top, "s" = Sam's speech bubble, "f" = the science fact (exactly one,
   in the middle; check it against NASA first), "p" = Sam's punchline (exactly one, the last beat). Either Sam line or a "t" line can set up the joke.
 - Text: at most 40 characters. sec: 1.5 to 2.5. Total with the end card: 12 to 15 s.
 - zoom (1 to 3) and focus (0 to 1 in the original photo) pick the crop. Left out, the crops alternate automatically.
 - move: "cut" (default, hard cut) or "whip" (quick whip pan from the previous crop).
Fresh and varied (Greg, 2026-12-30: "mix up the music each time, let's get Greg involved sometimes, keep each short new and fresh"):
  "music": "funk",       optional: brightpop, chiptune, funk, surf, pizzicato, synthwave, ukulele, ska, disco, march, bossa, ragtime, calypso or electro. Left out, shorts/music_pool.py
                         picks one that was not used in the 6 days before "date" (logged in shorts/music_log.tsv).
  "greg": true,          optional: cartoon Greg (blue planets tee) stands on the right and talks. Beats of type "g" are Greg's bubbles.
                         Left out, Greg joins about 1 photo Short in 3 (by date and photo). Use him as the straight man or explainer.
  "look": 0-5,           optional layout: hook style, colors, Sam's side and size, fact card style. Left out, it changes every Short,
                         never the same as the previous photo Short in the log.
  "cta": "...",          optional Sam line on the end card (at most 60 characters). Default "Hit like and subscribe. It's like petting me!"
  "end_title": "...",    optional end card headline (default "See the real sky\nwith Greg & Sam!").
  "sam_pose": "...",     optional: happy, surprised or wink (Sam's face). Left out, it changes with the look.
  --nolog                do not write shorts/music_log.tsv (for tests and samples).
Every end card has the like and subscribe line tied to Sam, the LIVE 24/7 link and "Keep looking up!". Never tie likes to prizes.
Music and sound effects are generated here, with the rimshot and yips from shorts/cartoon.py. No long dashes in any text."""
import asyncio
import base64
import datetime
import html
import json
import math
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import wave

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import music_pool
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

D = pathlib.Path(__file__).resolve().parent
R = D.parent
W, H, FPS, SR = 1080, 1920, 30, 44100

# look: hook color, hook style (plain, banner, outline), Sam side, Sam width, fact card colors, punchline bubble color
LOOKS = [
    {'hook': '#ffe14d', 'style': 'plain', 'side': 'left', 'sam': 320, 'fact': ('#101a46', '#7ee8fa'), 'punch': '#ffe14d'},
    {'hook': '#ffffff', 'style': 'banner', 'side': 'right', 'sam': 340, 'fact': ('#3a1030', '#ff9ad5'), 'punch': '#7ee8fa'},
    {'hook': '#7ee8fa', 'style': 'outline', 'side': 'left', 'sam': 360, 'fact': ('#0f3326', '#9dffb0'), 'punch': '#ffd166'},
    {'hook': '#ffd166', 'style': 'banner', 'side': 'right', 'sam': 310, 'fact': ('#101a46', '#ffd166'), 'punch': '#ff9ad5'},
    {'hook': '#ff9ad5', 'style': 'plain', 'side': 'left', 'sam': 330, 'fact': ('#2a1650', '#c9a8ff'), 'punch': '#9dffb0'},
    {'hook': '#ffffff', 'style': 'outline', 'side': 'right', 'sam': 350, 'fact': ('#3b2208', '#ffb347'), 'punch': '#ffe14d'},
]
CTA_LINES = ["Hit like and subscribe. It's like petting me!",
             "Like and subscribe! It's like petting Sam!",
             "Tap like and subscribe. It's like petting me!",
             "Subscribe and like! Sam calls it petting!"]


def plan(j):
    src = pathlib.Path(j['src'])
    src = src if src.is_absolute() else R / src
    assert src.exists(), f'no such photo: {src}'
    assert 'beats' in j, 'use the fast format: "beats" (see the top of shorts/photo_short.py)'
    hook = j['hook']
    assert len(hook) <= 32, 'hook: at most 32 characters'
    focus = j.get('focus', [0.5, 0.5])
    beats = [{'type': 'h', 'text': hook, 'sec': float(j.get('hook_sec', 1.8)), 'zoom': float(j.get('zoom', 1.0)), 'focus': focus, 'move': 'cut'}]
    for b in j['beats']:
        b = dict(b)
        assert b.get('type') in ('t', 's', 'g', 'f', 'p'), f'bad beat type: {b}'
        assert len(b['text']) <= 40, f'too long (40 characters at most): {b["text"]}'
        beats.append(b)
    assert sum(b['type'] == 'f' for b in beats) == 1, 'need exactly one science fact ("f")'
    assert beats[-1]['type'] == 'p' and sum(b['type'] == 'p' for b in beats) == 1, 'need exactly one punchline ("p"), as the last beat'
    t = 0.0
    zooms = [1.45, 1.8, 1.15, 1.65, 1.3]
    for i, b in enumerate(beats):
        b['sec'] = float(b['sec'])
        assert 1.5 <= b['sec'] <= 2.5, f'each beat is 1.5 to 2.5 s: {b["text"]} ({b["sec"]})'
        b.setdefault('zoom', zooms[(i - 1) % len(zooms)])
        b.setdefault('focus', focus)
        b.setdefault('move', 'cut')
        b['zoom'] = float(b['zoom'])
        assert 1.0 <= b['zoom'] <= 3.0, 'zoom: 1 to 3'
        assert b['move'] in ('cut', 'whip'), 'move: cut or whip'
        assert len(b['focus']) == 2 and all(0 <= float(v) <= 1 for v in b['focus']), 'focus: [x, y], 0 to 1'
        b['t0'] = t
        t = round(t + b['sec'], 6)
        b['t1'] = t
    es = float(j.get('end_sec', 2.0))
    assert 1.5 <= es <= 2.5, 'end card: 1.5 to 2.5 s'
    total = round(t + es, 6)
    assert 12 <= total <= 15, f'{total} seconds: keep it between 12 and 15'
    f = next(b for b in beats if b['type'] == 'f')
    assert .25 <= (f['t0'] + f['t1']) / 2 / t <= .75, 'put the science fact in the middle'
    for text in [j.get('credit', '')] + [b['text'] for b in beats]:
        assert not re.search('[\u2013\u2014]', text), f'long dash in: {text}'
    sfx = j.get('sfx', 'rimshot')
    assert sfx in ('rimshot', 'boing', 'bark'), 'sfx: rimshot, boing or bark'
    d = datetime.date.fromisoformat(j['date']) if j.get('date') else datetime.date.today()
    key = f"{j.get('date', '')}|{pathlib.Path(j['src']).name}|{hook}"
    greg = bool(j.get('greg', any(b['type'] == 'g' for b in beats) or (d.toordinal() + sum(map(ord, pathlib.Path(j['src']).name))) % 3 == 0))
    assert greg or not any(b['type'] == 'g' for b in beats), 'a Greg line ("g") needs "greg": true'
    look = j.get('look')
    if look is None:
        look = (d.toordinal() * 5 + sum(map(ord, pathlib.Path(j['src']).name))) % len(LOOKS)
        prev = [r for r in music_pool._log_rows() if len(r) >= 6 and r[2] != key]
        if prev and prev[-1][5] == str(look):
            look = (look + 1) % len(LOOKS)
    look = int(look)
    assert 0 <= look < len(LOOKS), f'look: 0 to {len(LOOKS) - 1}'
    cta = j.get('cta', CTA_LINES[(d.toordinal() + look) % len(CTA_LINES)])
    assert len(cta) <= 60, 'cta: at most 60 characters'
    end_title = j.get('end_title', 'See the real sky\nwith Greg & Sam!')
    for text in (cta, end_title):
        assert not re.search('[\u2013\u2014]', text), f'long dash in: {text}'
    pose = j.get('sam_pose', ['happy', 'surprised', 'wink'][look % 3])
    assert pose in ('happy', 'surprised', 'wink'), 'sam_pose: happy, surprised or wink'
    music = music_pool.pick(j.get('date'), j.get('music'), key)
    return {'key': key, 'date': j.get('date'), 'greg': greg, 'look': look, 'cta': cta, 'end_title': end_title, 'pose': pose, 'music': music,
            'src': src, 'fit': bool(j.get('fit', False)), 'beats': beats, 'credit': j.get('credit', ''), 'body': t, 'total': total, 'sfx': sfx,
            'xhat': (11, 28) <= (d.month, d.day) <= (12, 25)}


CSS = """*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;font-family:Outfit,sans-serif;color:#fff;overflow:hidden;position:relative}
/* Words, Sam and Greg stay between y=250 and y=1310 and left of x=890 low down: YouTube covers the rest (2026-12-31) */
.big{position:absolute;top:250px;left:75px;right:75px;text-align:center;font-weight:700;font-size:104px;line-height:1.02;letter-spacing:-2px;
-webkit-text-stroke:3px #080b20;paint-order:stroke fill;text-shadow:0 6px 0 #080b20,0 8px 24px #000;text-wrap:balance}
.hook{top:250px;font-size:128px;color:#ffe14d;line-height:.98}
.factbox{position:absolute;top:250px;left:75px;right:75px;text-align:center;background:#101a46;border:5px solid #7ee8fa;border-radius:40px;padding:28px 36px 34px;box-shadow:0 10px 30px #000a}
.label{color:#7ee8fa;font-size:40px;font-weight:700;letter-spacing:3px;margin-bottom:10px}
.fact{font-size:78px;line-height:1.06;font-weight:700;text-wrap:balance}
#sam{position:absolute;left:65px;bottom:610px;width:320px}#sam svg{width:320px;height:auto;display:block;filter:drop-shadow(0 6px 14px #000)}
#b{position:absolute;left:365px;bottom:680px;width:560px;background:#fff;color:#0a1030;border-radius:42px;padding:28px 34px;font-size:62px;line-height:1.08;font-weight:700;box-shadow:0 8px 26px #000a;text-wrap:balance}
#b.p{background:#ffe14d;font-size:72px}
.credit{position:absolute;right:190px;bottom:618px;font-size:28px;font-weight:700;color:#fff;text-shadow:0 2px 8px #000,0 0 3px #000}
.end{position:absolute;inset:0;background:rgba(3,6,20,.66)}
.live{position:absolute;top:260px;left:50%;transform:translateX(-50%);background:#e8264f;color:#fff;font-weight:700;font-size:64px;padding:14px 44px;border-radius:44px;white-space:nowrap}
.live i{display:inline-block;width:26px;height:26px;border-radius:50%;background:#fff;margin-right:18px;vertical-align:middle}
.et{position:absolute;top:385px;left:70px;right:70px;text-align:center;font-weight:700;font-size:100px;line-height:1.05;text-shadow:0 4px 18px #000}
.es{position:absolute;top:760px;left:50px;right:50px;text-align:center;font-weight:700;font-size:70px;color:#ffe14d;text-shadow:0 4px 14px #000}
.url{position:absolute;top:875px;left:50px;right:50px;text-align:center;font-weight:700;font-size:52px;text-shadow:0 4px 14px #000}
.esam{position:absolute;left:50%;bottom:170px;transform:translateX(-50%);width:480px}.esam svg{width:480px;height:auto;display:block}
"""


def trim(im):
    box = im.getbbox()
    return (im.crop(box), box[0], box[1]) if box else (Image.new('RGBA', (1, 1)), 0, 0)


def greg_svg():
    """Cartoon Greg from chars/field.svg, in the blue planets tee (never the striped shirt)."""
    import re as _re
    g = _re.search(r'<svg viewBox="0 -40 440 860".*?</svg>', (R / 'chars/field.svg').read_text(), _re.S).group(0)
    return _re.sub(r'<svg [^>]*>', '<svg viewBox="0 -40 440 860" width="440" height="860">', g, count=1)


def sam_pose(sam, pose):
    if pose == 'surprised':
        sam = sam.replace('</svg>', '<ellipse cx="200" cy="252" rx="17" ry="21" fill="#7a2338"/><ellipse cx="200" cy="262" rx="10" ry="8" fill="#e8748a"/></svg>')
    elif pose == 'wink':
        sam = sam.replace('</svg>', '<path d="M150 176 q24 16 48 0" stroke="#1c0f06" stroke-width="9" fill="none" stroke-linecap="round"/>'
                          '<ellipse cx="150" cy="176" rx="30" ry="26" fill="#f6f1e8" opacity="0"/></svg>')
    return sam


async def layers(sp):
    from playwright.async_api import async_playwright
    import io
    font = "@font-face{font-family:Outfit;font-weight:700;src:url(data:font/woff2;base64,%s)}" % base64.b64encode((D / 'outfit-latin-700-normal.woff2').read_bytes()).decode()
    look = LOOKS[sp['look']]
    sam = sam_pose((R / 'chars/sam.svg').read_text(), sp['pose'])
    hat = '.shat{display:none}' + ('' if sp['xhat'] else '.xhat{display:none}')
    e = html.escape
    look = {**look, 'sam': round(look['sam'] * .8)}
    left = look['side'] == 'left' or sp['greg']
    sam_left = 65 if left else 890 - look['sam']
    bub_left = sam_left + look['sam'] + 5 if left else 75
    bub_w = 890 - bub_left if left else sam_left - 85
    bub_bot = 680
    if sp['greg']:
        bub_left, bub_w, bub_bot = 75, 590, 985      # the bubble sits above Sam, Greg stands beside it
    css = CSS + f"""
#sam{{left:{sam_left}px;width:{look['sam']}px}}#sam svg{{width:{look['sam']}px}}
#b{{left:{bub_left}px;width:{bub_w}px;bottom:{bub_bot}px}}
.credit{{{'right:auto;left:335px;max-width:330px;text-wrap:balance' if sp['greg'] else '' if left else 'right:auto;left:75px'}}}
#b.p{{background:{look['punch']}}}
#g{{position:absolute;right:190px;bottom:610px;width:230px}}#g svg{{width:230px;height:auto;display:block;filter:drop-shadow(0 6px 14px #000)}}
#gb{{position:absolute;left:75px;bottom:985px;max-width:590px;background:#d8ecff;color:#0a1030;border:5px solid #3d7bd9;border-radius:42px;padding:26px 32px;font-size:60px;line-height:1.08;font-weight:700;box-shadow:0 8px 26px #000a;text-wrap:balance}}
.hook{{color:{look['hook']}}}
.hook.banner{{display:inline-block;left:50%;right:auto;transform:translateX(-50%) rotate(-2deg);background:{look['hook']};color:#0a1030;padding:18px 40px 26px;border-radius:30px;text-shadow:none;-webkit-text-stroke:0;box-shadow:0 10px 30px #000a;width:max-content;max-width:900px;font-size:112px}}
.hookwrap{{position:absolute;top:255px;left:75px;right:75px;text-align:center}}
.hook.outline{{color:{look['hook']};-webkit-text-stroke:16px #0a1030;text-shadow:0 0 26px {look['hook']}88,0 8px 24px #000}}
.factbox{{background:{look['fact'][0]};border-color:{look['fact'][1]}}}.label{{color:{look['fact'][1]}}}
.cta{{position:absolute;top:625px;left:75px;right:75px;text-align:center}}
.cta span{{display:inline-block;background:#fff;color:#0a1030;font-weight:700;font-size:54px;line-height:1.1;padding:20px 34px;border-radius:36px;box-shadow:0 8px 26px #000a;text-wrap:balance}}
.es{{top:815px}}.url{{top:910px;font-size:48px}}
.esam{{bottom:610px;width:270px}}.esam svg{{width:270px}}
.egreg{{position:absolute;right:250px;bottom:610px;width:165px}}.egreg svg{{width:165px;height:auto;display:block}}
.esam.left{{left:390px}}
"""

    def caption(b):
        if b['type'] == 'h':
            if look['style'] == 'banner':
                return f'<div class="hookwrap"><div class="big hook banner">{e(b["text"])}</div></div>'
            return f'<div class="big hook {look["style"]}">{e(b["text"])}</div>'
        if b['type'] == 't':
            return f'<div class="big">{e(b["text"])}</div>'
        if b['type'] == 'f':
            return f'<div class="factbox"><div class="label">TRUE SPACE FACT</div><div class="fact">{e(b["text"])}</div></div>'
        if b['type'] == 'g':
            return f'<div id="gb">{e(b["text"])}</div>'
        return f'<div id="b" class="{"p" if b["type"] == "p" else ""}">{e(b["text"])}</div>'

    pages = [caption(b) for b in sp['beats']]
    pages.append(f'<div id="sam">{sam}</div>')
    pages.append(f'<div class="credit">{e(sp["credit"])}</div>' if sp['credit'] else '')
    title = '<br>'.join(e(x) for x in sp['end_title'].split('\\n'))
    pages.append('<div class="end"></div><div class="live"><i></i>LIVE 24/7</div><div class="et">' + title + '</div>'
                 f'<div class="cta"><span>{e(sp["cta"])}</span></div>'
                 '<div class="es">Keep looking up!</div><div class="url">youtube.com/@ournightskyus/live</div>'
                 f'<div class="esam{" left" if sp["greg"] else ""}">{sam}</div>'
                 + (f'<div class="egreg">{greg_svg()}</div>' if sp['greg'] else ''))
    if sp['greg']:
        pages.append(f'<div id="g">{greg_svg()}</div>')
    out = []
    async with async_playwright() as p:
        chrome = os.environ.get('CHROME_PATH') or ('/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
        browser = await p.chromium.launch(**({'executable_path': chrome} if chrome else {}), args=['--no-sandbox'])
        pg = await browser.new_page(viewport={'width': W, 'height': H})
        for body in pages:
            await pg.set_content(f'<style>{font}{hat}{css}</style>{body}')
            await pg.evaluate('document.fonts.load("700 60px Outfit").then(()=>document.fonts.ready)')
            png = await pg.screenshot(omit_background=True)
            out.append(Image.open(io.BytesIO(png)).convert('RGBA').copy())
        await browser.close()
    n = len(sp['beats'])
    lay = {'caps': [trim(x) for x in out[:n]], 'sam': trim(out[n]), 'credit': trim(out[n + 1]), 'end': out[n + 2]}
    if sp['greg']:
        lay['greg'] = trim(out[n + 3])
    return lay


class Photo:
    def __init__(self, src, fit=False):
        im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
        self.map = lambda f: f
        if fit or im.height < im.width * 1.45:
            # square or landscape: put the whole photo on a tall canvas over a blurred copy
            cw, ch = 1080, 1920
            canvas = ImageOps.fit(im, (cw, ch), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(70))
            canvas = ImageEnhance.Brightness(canvas).enhance(.30)
            k = min(cw / im.width, ch * .62 / im.height)
            fw, fh = round(im.width * k), round(im.height * k)
            fg = im.resize((fw, fh), Image.Resampling.LANCZOS)
            x0, y0 = (cw - fw) // 2, (ch - fh) // 2
            # soften the edges so the photo blends into its blurred background
            yy = np.minimum(np.arange(fh), np.arange(fh)[::-1]) / max(1, min(100, fh // 8))
            xx = np.minimum(np.arange(fw), np.arange(fw)[::-1]) / max(1, min(100, fw // 8))
            alpha = np.minimum(np.clip(yy, 0, 1)[:, None], np.clip(xx, 0, 1)[None, :])
            canvas.paste(fg, (x0, y0), Image.fromarray((alpha * 255).astype(np.uint8)))
            self.map = lambda f: ((x0 + f[0] * fw) / cw, (y0 + f[1] * fh) / ch)
            im = canvas
        im.thumbnail((2400, 4300), Image.Resampling.LANCZOS)
        self.im = im
        self.cover = max(W / im.width, H / im.height)

    def view(self, b):
        x, y = self.map([float(v) for v in b['focus']])
        return x, y, b['zoom']

    def frame(self, v):
        x, y, z = v
        iw, ih = self.im.size
        s = self.cover * z
        ww, wh = min(iw, W / s), min(ih, H / s)
        l = min(max(x * iw - ww / 2, 0), iw - ww)
        t = min(max(y * ih - wh / 2, 0), ih - wh)
        return self.im.resize((W, H), Image.Resampling.BILINEAR, box=(l, t, l + ww, t + wh))


def paste(frame, sprite, scale=1.0, dx=0, dy=0, anchor='center'):
    im, x, y = sprite
    if scale != 1.0:
        nw, nh = max(1, round(im.width * scale)), max(1, round(im.height * scale))
        oldw, oldh = im.size
        im = im.resize((nw, nh), Image.Resampling.BILINEAR)
        x += (oldw - nw) / 2
        y += (oldh - nh) if anchor == 'bottom' else (oldh - nh) / 2
    x, y = round(x + dx), round(y + dy)
    frame.paste(im, (x, y), im)


def pop(t):
    """Overshoot and settle in about a third of a second."""
    if t >= .36:
        return 1.0
    if t < .10:
        return .45 + .75 * (t / .10)
    if t < .22:
        return 1.20 - .27 * ((t - .10) / .12)
    return .93 + .07 * ((t - .22) / .14)


class Frames:
    def __init__(self, sp, lay):
        self.sp, self.lay = sp, lay
        self.photo = Photo(sp['src'], sp['fit'])
        g = np.zeros((H, W), dtype=np.uint8)
        for y in range(740):
            g[y, :] = int(190 * min(1, max(0, (740 - y) / 330)))
        for y in range(960, H):
            g[y, :] = int(150 * min(1, (y - 960) / 350))
        self.shade = Image.fromarray(g)
        self.black = Image.new('RGB', (W, H), (3, 6, 20))

    def at(self, t):
        sp, lay = self.sp, self.lay
        beats = sp['beats']
        if t >= sp['body']:
            b = beats[-1]
            fr = self.photo.frame(self.photo.view(b))
            fr.paste(lay['end'], (0, 0), lay['end'])
            return fr
        i = next((k for k, b in enumerate(beats) if t < b['t1']), len(beats) - 1)
        b = beats[i]
        lt = t - b['t0']
        x, y, z = self.photo.view(b)
        whip = 0.0
        if i == 0:
            # zoom punch-in during the first half second
            if t < .17:
                z *= 1 + .30 * (t / .17)
            elif t < .5:
                z *= 1.30 - .12 * ((t - .17) / .33)
            else:
                z *= 1.18 + .04 * (t - .5) / max(.1, b['sec'] - .5)
        else:
            z *= 1 + .035 * lt / b['sec']
            if b['move'] == 'whip' and lt < .23:
                u = lt / .23
                e = 1 - (1 - u) ** 3
                px, py, pz = self.photo.view(beats[i - 1])
                x, y, z = px + (x - px) * e, py + (y - py) * e, pz + (z - pz) * e
                whip = 1 - u
        fr = self.photo.frame((x, y, z))
        if whip > .15:
            # horizontal motion blur, with extended edges (no wrapping)
            a = np.asarray(fr, dtype=np.float32)
            shift = max(1, int(12 * whip))
            pad = 5 * shift
            ap = np.pad(a, ((0, 0), (pad, pad), (0, 0)), mode='edge')
            acc = np.zeros_like(a)
            for k in range(-5, 6):
                st = pad + k * shift
                acc += ap[:, st:st + W]
            fr = Image.fromarray((acc / 11).astype(np.uint8))
        if b['type'] == 'p' and lt < .35:
            # a small camera shake on the punchline
            dx = round(14 * math.sin(lt * 90) * (1 - lt / .35))
            if dx:
                a = np.asarray(fr)
                ap = np.pad(a, ((0, 0), (14, 14), (0, 0)), mode='edge')
                fr = Image.fromarray(ap[:, 14 - dx:14 - dx + W])
        fr.paste(self.black, (0, 0), self.shade)
        paste(fr, lay['credit'])

        # Sam is visible from the first frame and bounces at every beat
        sam = lay['sam']
        jump = 0.0
        sc = 1.0
        if i == 0 and t < .5:
            jump = -45 * math.sin(math.pi * min(1, t / .5))
        elif i > 0 and lt < .45:
            u = lt / .45
            height = 150 if b['type'] == 'p' else (85 if b['type'] == 's' else 45)
            jump = -height * math.sin(math.pi * u)
            sc = 1 + (.10 if b['type'] == 'p' else .07) * math.sin(math.pi * u)
        elif b['type'] == 'p' and lt < .8:
            jump = -40 * math.sin(math.pi * (lt - .45) / .35)
        paste(fr, sam, sc, 0, jump, anchor='bottom')
        if sp['greg']:
            g = lay['greg']
            gj = 0.0
            if b['type'] == 'g' and lt < .45:
                gj = -60 * math.sin(math.pi * lt / .45)
            elif i == 0 and t < .5:
                gj = -25 * math.sin(math.pi * t / .5)
            paste(fr, g, 1.0, 0, gj, anchor='bottom')

        cap = lay['caps'][i]
        if i == 0:
            cs = 1 + .06 * math.sin(math.pi * t / .3) if t < .3 else 1.0   # fully readable on frame 0
        else:
            cs = pop(lt)
        paste(fr, cap, cs, 0, 0)
        return fr


def audio(sp, out):
    T = sp['total']
    n = int(T * SR)
    music, fx = np.zeros(n + SR), np.zeros(n + SR)
    rng = np.random.default_rng(4)

    def put(track, t, x, g=1.0):
        i = int(t * SR)
        if i >= len(track):
            return
        x = x[:len(track) - i]
        track[i:i + len(x)] += x * g

    def ts(d):
        return np.arange(int(d * SR)) / SR

    def env(m, a=.004, r=.03):
        e = np.ones(m)
        k, q = int(a * SR), int(r * SR)
        e[:k] = np.linspace(0, 1, k)
        e[-q:] *= np.linspace(1, 0, q)
        return e

    def note(midi):
        return 440 * 2 ** ((midi - 69) / 12)

    def bright(f, d=.32):
        x = ts(d)
        y = np.sin(2 * np.pi * f * x) + .45 * np.sin(2 * np.pi * 2 * f * x) + .22 * np.sin(2 * np.pi * 3 * f * x) + .10 * np.sin(2 * np.pi * 4 * f * x)
        return y * np.exp(-x * 9) * env(len(x), .003, .03)

    track = music_pool.render(sp['music'], T)
    music[:len(track)] += track[:len(music)] * .55

    # opening whoosh and a pop at each new beat
    x = ts(.35)
    put(fx, .0, rng.uniform(-1, 1, len(x)) * np.sin(np.pi * x / .35) ** 2, .10)
    for b in sp['beats'][1:]:
        if b['move'] == 'whip':
            x = ts(.25)
            nz = np.convolve(rng.uniform(-1, 1, len(x)), np.ones(5) / 5, 'same')
            put(fx, b['t0'], nz * np.sin(np.pi * x / .25) ** 2, .30)
        if b['type'] != 'p':
            m = int(.09 * SR)
            put(fx, b['t0'], np.sin(2 * np.pi * np.cumsum(np.linspace(380, 900, m)) / SR) * env(m), .20)

    def drum(f, d, g, t, noise=.3):
        x = ts(d)
        put(fx, t, (np.sin(2 * np.pi * f * x * (1 + .4 * np.exp(-x * 30))) + noise * rng.uniform(-1, 1, len(x))) * np.exp(-x * 16), g)

    def yips(t):
        for k in (0, .25):
            m = int(.13 * SR)
            f = np.concatenate([np.linspace(520, 980, m // 3), np.linspace(980, 430, m - m // 3)])
            ph = 2 * np.pi * np.cumsum(f) / SR
            put(fx, t + k, (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph) + .15 * rng.uniform(-1, 1, m)) * env(m, .01, .05), .18)

    # rimshot and yips: the same sounds as shorts/cartoon.py
    P = sp['beats'][-1]['t0'] + .05
    if sp['sfx'] == 'rimshot':
        drum(190, .25, .55, P)
        drum(130, .3, .60, P + .17)
        m = int(.9 * SR)
        put(fx, P + .38, np.diff(rng.uniform(-1, 1, m + 1)) * np.exp(-np.arange(m) / SR * 5), .22)
        yips(P + .95)
    elif sp['sfx'] == 'boing':
        x = ts(.75)
        f = 180 + 260 * (1 - np.exp(-x * 8)) + 65 * np.sin(2 * np.pi * 13 * x) * np.exp(-x * 3)
        put(fx, P, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 3.5) * env(len(x)), .55)
    else:
        for k in (0, .3):
            x = ts(.22)
            f = 420 + 220 * np.sin(np.pi * x / .22)
            ph = 2 * np.pi * np.cumsum(f) / SR
            put(fx, P + k, (np.sin(ph) + .6 * np.sin(2 * ph) + .35 * np.sin(3 * ph) + .2 * rng.uniform(-1, 1, len(x))) * env(len(x), .008, .08), .32)

    for k, f in enumerate((784, 988, 1175, 1568)):
        x = ts(.5)
        put(fx, sp['body'] + k * .07, np.sin(2 * np.pi * f * x) * np.exp(-x * 7), .10)

    # dip the music under the punchline so the sound effect lands
    duck = np.ones(len(music))
    a, b = int(P * SR), int(min(T, P + .8) * SR)
    duck[a:b] = .35
    y = np.tanh((music * duck + fx)[:n] * 1.3)
    y *= .92 / max(1e-9, np.abs(y).max())
    tail = SR // 5
    y[-tail:] *= np.linspace(1, 0, tail)
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype('<i2').tobytes())


def video(sp, frames, wav, out, crf=22):
    n = int(round(sp['total'] * FPS))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', str(wav), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-maxrate', '1700k', '-bufsize', '3400k',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-af', 'pan=stereo|c0=c0|c1=c0,loudnorm=I=-14:TP=-2:LRA=11,aresample=44100,alimiter=limit=0.79:level=false:latency=true', '-ac', '2', '-ar', '44100',
           '-t', f'{sp["total"]:.3f}', '-movflags', '+faststart', str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for i in range(n):
            p.stdin.write(frames.at(i / FPS).tobytes())
    finally:
        p.stdin.close()
    if p.wait() != 0:
        raise SystemExit('ffmpeg failed')


def main():
    sp = plan(json.loads(pathlib.Path(sys.argv[1]).read_text()))
    frames = Frames(sp, asyncio.run(layers(sp)))
    if '--still' in sys.argv:
        k = sys.argv.index('--still')
        for i, t in enumerate(sys.argv[k + 1].split(',')):
            frames.at(float(t)).save(sys.argv[k + 2].replace('.jpg', f'-{i}.jpg'), quality=93)
        return
    out = pathlib.Path(sys.argv[2])
    with tempfile.TemporaryDirectory() as td:
        wav = pathlib.Path(td) / 'a.wav'
        audio(sp, wav)
        video(sp, frames, wav, out)
        if out.stat().st_size >= 3_700_000:
            tmp = pathlib.Path(td) / 'small.mp4'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(out), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '27',
                            '-maxrate', '1300k', '-bufsize', '2600k', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', str(tmp)], check=True)
            tmp.replace(out) if tmp.stat().st_dev == out.stat().st_dev else out.write_bytes(tmp.read_bytes())
    if '--nolog' not in sys.argv:
        music_pool.log_use(sp['date'], sp['music'], sp['key'], out)
        with (D / 'music_log.tsv').open() as f:
            lines = f.read().splitlines()
        if lines and len(lines[-1].split('\t')) == 5:
            lines[-1] += f"\t{sp['look']}\t{'greg' if sp['greg'] else 'sam'}"
            lines[0] += '\tlook\tgreg' if lines[0].count('\t') == 4 else ''
            (D / 'music_log.tsv').write_text('\n'.join(lines) + '\n')
    print(out, f"{sp['total']:.1f} s, H.264, {out.stat().st_size / 1e6:.2f} MB, music {sp['music']}, look {sp['look']}{', with Greg' if sp['greg'] else ''}")


if __name__ == '__main__':
    main()
