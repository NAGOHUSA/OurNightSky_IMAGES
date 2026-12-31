#!/usr/bin/env python3
"""Greg's photo Shorts: a slow Ken Burns pan over one of Greg's own astrophotos, short fact text, Sam in the corner, then a live plug end card.
1080x1920, 30 fps, 15 to 25 s, H.264 by default (--av1 for AV1), kept under 3.7 MB.
usage: python3 shorts/photo_short.py photo.json out.mp4 [--still 0.5,6,12 still.jpg]     (needs playwright + chromium, ffmpeg; Pillow for square and landscape photos)

photo.json:
 {"date": "2027-01-06",                         the day it goes public (Sam wears the Christmas hat Nov 28 to Dec 25)
  "src": "shorts/photos/mac-img-1054.jpg",   one of Greg's own photos (shorts/photos/, gallery/seestar/, gallery/instagram/). NEVER anyone else's.
  "credit": "Greg's Seestar S50, Nov 30, 2024",  small line at the bottom of the photo. Greg's own photo: say so. Anyone else's needs its credit.
  "hook": "A STAR NURSERY",                     first frame text, at most 28 characters
  "lines": [["t", "This is the Orion Nebula, M42.", 3.5],
            ["t", "NASA puts it about 1,500 light-years away.", 4],
            ["s", "I see a cosmic puppy face!", 3.5]],
     "t" = fact text in the top band, "s" = Sam says it in a bubble. At most 70 characters each. Every fact checked against NASA first.
     The third value is seconds. Hook + lines + end card should total 15 to 25 s.
  "hook_sec": 2.5, "end_sec": 3.5,
  "pan": "up" | "down" | "left" | "right",   direction of the slow move (default up)
  "focus": [0.5, 0.55],                         optional: where the subject sits in the photo (0 to 1 across, 0 to 1 down); the crop stays near it
  "sam_line_end": "Keep looking up!"             optional words on the end card under the live plug
}
The photo is never recolored. Portrait photos fill the frame; square and landscape photos sit on a blurred copy of themselves.
Sam is on screen the whole time (chars/sam.svg). Music: lofi-day.mp3 (made here). No long dashes in any text."""
import asyncio
import datetime
import base64
import html
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

D = pathlib.Path(__file__).resolve().parent
R = D.parent
W, H, FPS = 1080, 1920, 30


def size(p):
    o = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(p)], text=True)
    return [int(x) for x in o.strip().split(',')[:2]]


def plan(j):
    src = pathlib.Path(j['src'])
    src = src if src.is_absolute() else R / src
    assert src.exists(), f'no such photo: {src}'
    hook = j['hook']
    assert len(hook) <= 28, 'hook: at most 28 characters'
    lines = [list(c) for c in j.get('lines', [])]
    assert any(c[0] == 's' for c in lines), 'Sam needs at least one line'
    for who, text, sec in lines:
        assert who in 'ts' and len(text) <= 70, f'bad line or too long: {text}'
    for text in [hook, j.get('credit', '')] + [c[1] for c in lines]:
        assert not re.search('[\u2013\u2014]', text), f'long dash in: {text}'
    assert j.get('pan', 'up') in ('up', 'down', 'left', 'right'), 'pan: up, down, left or right'
    hs, es = float(j.get('hook_sec', 2.5)), float(j.get('end_sec', 3.5))
    total = hs + sum(c[2] for c in lines) + es
    assert 15 <= total <= 25, f'{total} seconds: keep it between 15 and 25'
    w, h = size(src)
    d = datetime.date.fromisoformat(j['date']) if j.get('date') else datetime.date.today()
    return {'xhat': (11, 28) <= (d.month, d.day) <= (12, 25), 'src': src, 'hook': hook, 'lines': lines, 'hs': hs, 'es': es, 'total': total, 'credit': j.get('credit', ''),
            'pan': j.get('pan', 'up'), 'focus': j.get('focus', [0.5, 0.5]), 'pw': w, 'ph': h,
            'portrait': h >= w * 1.45, 'end_sub': j.get('sam_line_end', 'Keep looking up!')}


CSS = """*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;font-family:Outfit,sans-serif;color:#fff;overflow:hidden;position:relative}
.top{position:absolute;left:0;right:0;top:0;height:470px;background:linear-gradient(180deg,rgba(3,6,20,.88) 0%,rgba(3,6,20,.72) 62%,rgba(3,6,20,0) 100%)}
.bot{position:absolute;left:0;right:0;bottom:0;height:520px;background:linear-gradient(0deg,rgba(3,6,20,.85) 0%,rgba(3,6,20,.55) 55%,rgba(3,6,20,0) 100%)}
.pill{position:absolute;top:120px;left:50%;transform:translateX(-50%);background:#ffd166;color:#1a1333;font-weight:700;font-size:44px;padding:12px 36px;border-radius:40px;white-space:nowrap}
.hook{position:absolute;top:215px;left:50px;right:50px;text-align:center;font-weight:700;font-size:112px;line-height:1.05;text-shadow:0 4px 18px #000}
.fact{position:absolute;top:215px;left:60px;right:60px;text-align:center;font-weight:700;font-size:70px;line-height:1.12;text-shadow:0 4px 18px #000,0 0 6px #000}
#sam{position:absolute;left:24px;bottom:150px;width:250px}#sam svg{width:250px;height:auto;display:block;filter:drop-shadow(0 6px 14px #000)}
#b{position:absolute;left:290px;bottom:230px;max-width:720px;background:#fff;color:#0a1030;border-radius:34px;padding:22px 32px;font-size:46px;line-height:1.15;font-weight:700;box-shadow:0 8px 26px #000a}
.credit{position:absolute;right:40px;bottom:70px;font-size:32px;font-weight:700;color:#bfe9e2;text-shadow:0 2px 8px #000}
.end{position:absolute;inset:0;background:rgba(3,6,20,.62)}
.live{position:absolute;top:330px;left:50%;transform:translateX(-50%);background:#e8264f;color:#fff;font-weight:700;font-size:60px;padding:14px 44px;border-radius:44px;white-space:nowrap}
.live i{display:inline-block;width:26px;height:26px;border-radius:50%;background:#fff;margin-right:18px;vertical-align:middle}
.et{position:absolute;top:470px;left:50px;right:50px;text-align:center;font-weight:700;font-size:104px;line-height:1.08;text-shadow:0 4px 18px #000}
.es{position:absolute;top:760px;left:50px;right:50px;text-align:center;font-weight:700;font-size:62px;color:#ffd166;text-shadow:0 4px 14px #000}
.url{position:absolute;top:870px;left:50px;right:50px;text-align:center;font-weight:700;font-size:50px;color:#fff;text-shadow:0 4px 14px #000}
.esam{position:absolute;left:50%;bottom:170px;transform:translateX(-50%);width:520px}.esam svg{width:520px;height:auto;display:block;filter:drop-shadow(0 8px 18px #000)}
"""


async def layers(sp, tmp):
    from playwright.async_api import async_playwright
    font = "@font-face{font-family:Outfit;font-weight:700;src:url(data:font/woff2;base64,%s)}" % base64.b64encode((D / 'outfit-latin-700-normal.woff2').read_bytes()).decode()
    sam = (R / 'chars/sam.svg').read_text()
    hatcss = '.shat{display:none}' + ('' if sp['xhat'] else '.xhat{display:none}')
    credit = f'<div class="credit">📷 {html.escape(sp["credit"])}</div>' if sp['credit'] else ''
    pages = []
    # one overlay per caption state: hook first, then each line
    states = [('t', sp['hook'])] + [(c[0], c[1]) for c in sp['lines']]
    top = sp['hook']
    for who, text in states:
        if who == 't' and text != sp['hook']:
            top = text
        if text == sp['hook'] and who == 't' and not pages:
            head = f'<div class="hook">{html.escape(sp["hook"])}</div>'
        else:
            head = f'<div class="fact">{html.escape(top)}</div>'
        bub = f'<div id="b">{html.escape(text)}</div>' if who == 's' else ''
        pages.append(f'<div class="top"></div><div class="bot"></div><div class="pill">GREG\'S PHOTO 📸</div>{head}<div id="sam">{sam}</div>{bub}{credit}')
    pages.append(f'<div class="end"></div><div class="live"><i></i>LIVE 24/7</div><div class="et">See the real sky<br>with Greg &amp; Sam!</div>'
                 f'<div class="es">{html.escape(sp["end_sub"])}</div><div class="url">youtube.com/@ournightskyus/live</div><div class="esam">{sam}</div>')
    async with async_playwright() as p:
        chrome = os.environ.get('CHROME_PATH') or ('/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
        b = await p.chromium.launch(**({'executable_path': chrome} if chrome else {}), args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': W, 'height': H})
        for i, body in enumerate(pages):
            await pg.set_content(f'<style>{font}{hatcss}{CSS}</style>{body}')
            await pg.evaluate('document.fonts.load("700 60px Outfit").then(()=>document.fonts.ready)')
            await pg.screenshot(path=str(tmp / f'c{i}.png'), omit_background=True)
        await b.close()
    return len(pages)


def background(sp, T):
    """Ken Burns with scale + crop. The photo input is a looped still at 30 fps, so t runs from 0 to T."""
    fx, fy = sp['focus']
    pan = sp['pan']
    prog = f'min(t/{T:.3f},1)'
    # scale the photo so it covers the frame with 12% extra room to move
    k = max(W / sp['pw'], H / sp['ph']) * 1.12
    cw, ch = max(W, int(sp['pw'] * k) // 2 * 2), max(H, int(sp['ph'] * k) // 2 * 2)
    x = {'left': f'(iw-ow)*(1-{prog})', 'right': f'(iw-ow)*{prog}'}.get(pan, f'(iw-ow)*{fx}')
    y = {'up': f'(ih-oh)*(1-{prog})', 'down': f'(ih-oh)*{prog}'}.get(pan, f'(ih-oh)*{fy}')
    return f"[0:v]scale={cw}:{ch}:flags=bicubic,crop={W}:{H}:x='{x}':y='{y}',setsar=1,fps={FPS}[bg]"


def prepare(sp, tmp):
    """Normalize orientation. Square and landscape photos go onto a tall canvas over a blurred copy of themselves,
    so every photo uses the same single-pass pan."""
    try:
        from PIL import Image, ImageEnhance, ImageFilter, ImageOps
    except ImportError:
        if not sp['portrait']:
            raise SystemExit('square and landscape photos need Pillow (pip install pillow)')
        return
    im = ImageOps.exif_transpose(Image.open(sp['src'])).convert('RGB')
    sp['portrait'] = im.height >= im.width * 1.45
    if not sp['portrait']:
        cw, ch = 1208, 2150
        canvas = ImageOps.fit(im, (cw, ch), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(35))
        canvas = ImageEnhance.Brightness(canvas).enhance(0.55)
        if sp['pan'] in ('left', 'right'):
            sp['pan'] = 'up'   # keep the whole square or landscape photo in view
        sp['focus'] = [0.5, 0.5]
        # show the whole photo inside the visible width
        fw = W
        fg = im.resize((fw, max(2, round(im.height * fw / im.width))), Image.Resampling.LANCZOS)
        if fg.height > ch * 0.62:
            k = (ch * 0.62) / fg.height
            fg = fg.resize((max(2, round(fg.width * k)), round(ch * 0.62)), Image.Resampling.LANCZOS)
        canvas.paste(fg, ((cw - fg.width) // 2, (ch - fg.height) // 2 + 20))
        im = canvas
    out = tmp / 'photo.png'
    im.save(out)
    sp['src'] = out
    sp['pw'], sp['ph'] = im.size


def video(sp, tmp, out, n_over, crf=None, av1=False):
    T = sp['total']
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', str(FPS), '-t', f'{T:.3f}', '-i', str(sp['src']), '-stream_loop', '-1', '-ss', '30', '-i', str(R / 'lofi-day.mp3')]
    for i in range(n_over):
        cmd += ['-loop', '1', '-framerate', str(FPS), '-t', f'{T:.3f}', '-i', str(tmp / f'c{i}.png')]
    f = [background(sp, T)]
    # caption states
    starts = [0.0]
    t = sp['hs']
    for c in sp['lines']:
        starts.append(t)
        t += c[2]
    body_end = t
    last = '[bg]'
    for i in range(len(starts)):
        a = starts[i]
        b = starts[i + 1] if i + 1 < len(starts) else body_end
        f.append(f"{last}[{i + 2}:v]overlay=0:0:enable='gte(t,{a:.3f})*lt(t,{b:.3f})'[v{i}]")
        last = f'[v{i}]'
    f.append(f"{last}[{n_over + 1}:v]overlay=0:0:enable='gte(t,{body_end:.3f})'[vend]")
    f.append(f"[vend]fade=t=out:st={T - 0.4:.3f}:d=0.4,format=yuv420p[vo]")
    f.append(f'[1:a]loudnorm=I=-18,afade=t=in:d=0.3,afade=t=out:st={T - 0.8:.3f}:d=0.8[a]')
    if av1:
        kb = int(3_450_000 * 8 / T / 1000) - 100
        codec = ['-c:v', 'libsvtav1', '-preset', '7', '-b:v', f'{kb}k', '-g', '150', '-pix_fmt', 'yuv420p']
    else:
        codec = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf or 23), '-maxrate', '1050k', '-bufsize', '2100k', '-pix_fmt', 'yuv420p']
    cmd += ['-filter_complex', ';'.join(f), '-map', '[vo]', '-map', '[a]', '-t', f'{T:.3f}', *codec,
            '-c:a', 'aac', '-b:a', '96k', '-ar', '44100', '-movflags', '+faststart', str(out)]
    subprocess.run(cmd, check=True)


def main():
    sp = plan(json.loads(pathlib.Path(sys.argv[1]).read_text()))
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        n = asyncio.run(layers(sp, tmp))
        prepare(sp, tmp)
        if '--still' in sys.argv:
            k = sys.argv.index('--still')
            video(sp, tmp, tmp / 'x.mp4', n, crf=24)
            for i, t in enumerate(sys.argv[k + 1].split(',')):
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', t, '-i', str(tmp / 'x.mp4'), '-frames:v', '1', sys.argv[k + 2].replace('.jpg', f'-{i}.jpg')], check=True)
            return
        out = pathlib.Path(sys.argv[2])
        av1 = '--av1' in sys.argv
        video(sp, tmp, out, n, crf=23, av1=av1)
        if out.stat().st_size >= 3_700_000:
            video(sp, tmp, out, n, crf=28)
    print(out, f"{sp['total']:.1f} s, {'AV1' if av1 else 'H.264'}, {out.stat().st_size / 1e6:.2f} MB")


if __name__ == '__main__':
    main()
