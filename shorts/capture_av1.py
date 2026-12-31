#!/usr/bin/env python3
"""Real-capture Shorts: Greg's own sky photo or sky-camera clip, big captions, Sam in the corner. 1080x1920, under 3.7 MB.
usage: python3 shorts/capture.py capture.json out.mp4 [--still 0.2,5,12 still.jpg]      (needs playwright + chromium, ffmpeg)
capture.json:
 {"date": "2026-12-31", "title": "...",     the day it goes public (Christmas hat through Dec 25) and its YouTube title
  "src": "gallery/seestar/m45.jpg",          photo or clip in this repo (or a full path to Greg's original). NEVER anyone else's.
  "start": 0,                                 clips only: second to begin at. Put the meteor or flash in the first half second.
  "crop_x": 400,                              clips only, optional: cut a 1080x1080 window out of a 1920x1080 clip, this far from its left edge
  "pic_y": 130,                               optional: top of the picture. Use 130 when the meteor is LOW in the picture, so YouTube's buttons do not hide it
  "pic_scale": 0.92,                          optional: a little smaller, when the meteor is right at the left or right edge
  "note": "1,105 ten-second photos",         small line under the picture: real capture facts from seestar.json or meteors.js only
  "captions": [["t","HOW MANY SISTERS?",3], ["t","...",4], ["s","...",4]]}
 - "t" = big text above the picture (first one is the hook, at most 28 characters; the rest at most 70).
 - "s" = Sam says it, in a bubble beside him, at most 70 characters. Sam is on screen the whole time.
 - the third value is how many seconds it stays. 15 to 25 seconds in all. The hook comes back for the last second, so the Short loops.
The picture is shown at its own size or smaller, never enlarged, stretched, recolored or added to. Music: lofi-day.mp3 (made here)."""
import asyncio
import base64
import datetime
import html
import json
import pathlib
import re
import subprocess
import sys
import tempfile

D = pathlib.Path(__file__).resolve().parent
R = D.parent
W, H, FPS = 1080, 1920, 30
# YouTube covers the top 240 px and everything below about 1320, its buttons sit right of x=900 from y=1030 down,
# and tall phones trim about 50 px off each side (measured on Greg's iPhone, 2026-12-31). All words and Sam stay inside this box.
TOP, BOTTOM, SIDE, RIGHT = 250, 1310, 80, 890


def size(p):
    o = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(p)], text=True)
    return [int(x) for x in o.strip().split(',')[:2]]


def plan(j):
    src = pathlib.Path(j['src'])
    src = src if src.is_absolute() else R / src
    cap = j['captions']
    assert cap[0][0] == 't' and len(cap[0][1]) <= 28, 'the first caption is the hook: "t", at most 28 characters'
    assert any(c[0] == 's' for c in cap), 'Sam needs at least one line'
    for who, text, sec in cap:
        assert who in 'ts' and len(text) <= 70 and not re.search('[–—]', text), f'too long or has a long dash: {text}'
    cap = [list(c) for c in cap] + [['t', cap[0][1], 1.0]]
    total = sum(c[2] for c in cap)
    assert 12 <= total <= 27, f'{total} seconds: keep it between 12 and 27'
    w, h = size(src)
    photo = src.suffix.lower() in ('.jpg', '.jpeg', '.png')
    crop = j.get('crop_x')
    if crop is not None:
        assert h >= 1080 and 0 <= crop <= w - 1080, 'crop_x needs a clip at least 1080 high'
        w, h = 1080, 1080
    k = min(1, W / w, 1250 / h) * j.get('pic_scale', 1)
    w, h = int(w * k) // 2 * 2, int(h * k) // 2 * 2
    y = j.get('pic_y', 480 if h > 700 else 520)
    head = 480 if h > 700 else 520
    d = datetime.date.fromisoformat(j['date']) if j.get('date') else datetime.date.today()
    return {'hats': (11, 28) <= (d.month, d.day) <= (12, 25), 'src': src, 'photo': photo, 'start': j.get('start', 0), 'crop': crop, 'note': j.get('note', ''), 'cap': cap, 'total': total, 'w': w, 'h': h, 'x': (W - w) // 2, 'y': y, 'head': head}


async def layers(sp, tmp):
    from playwright.async_api import async_playwright
    font = "@font-face{font-family:Outfit;font-weight:700;src:url(data:font/woff2;base64,%s)}" % base64.b64encode((D / 'outfit-latin-700-normal.woff2').read_bytes()).decode()
    sam = (R / 'chars/sam.svg').read_text()
    hats = '' if sp['hats'] else '.xhat{display:none}'
    css = f"""{font}.shat{{display:none}}{hats}*{{box-sizing:border-box;margin:0}}body{{width:{W}px;height:{H}px;font-family:Outfit,sans-serif;color:#fff;overflow:hidden}}
    #t{{position:absolute;left:{SIDE}px;right:{SIDE}px;top:{TOP}px;height:{sp['head'] - TOP - 15}px;display:flex;align-items:center;justify-content:center;text-align:center;font-weight:700;line-height:1.08;text-shadow:0 4px 18px #000,0 0 4px #000}}
    #band{{position:absolute;left:0;top:0;width:{W}px;height:{sp['head'] if sp['y'] < sp['head'] else 0}px;background:#050a1f}}
    #sam{{position:absolute;left:{SIDE - 10}px;bottom:{H - BOTTOM}px;width:210px}}#sam svg{{width:210px;height:auto;display:block;filter:drop-shadow(0 6px 14px #000)}}
    #b{{position:absolute;left:300px;bottom:{H - BOTTOM + 30}px;max-width:{RIGHT - 300}px;background:#fff;color:#0a1030;border-radius:34px;padding:22px 32px;font-size:46px;line-height:1.15;font-weight:700;box-shadow:0 8px 26px #000a}}
    #n{{font-weight:700;position:absolute;right:{W - RIGHT}px;max-width:580px;text-align:right;bottom:{H - BOTTOM + 10}px;font-size:32px;color:#bfe9e2;background:#050a1fcc;border-radius:18px;padding:8px 18px;text-wrap:balance}}"""
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': W, 'height': H})
        top = sp['cap'][0][1]
        for i, (who, text, _) in enumerate(sp['cap']):
            if who == 't':
                top = text
            fs = 104 if len(top) <= 28 else 66
            bub = f'<div id="b">{html.escape(text)}</div>' if who == 's' else ''
            note = '' if who == 's' else f'<div id="n">{html.escape(sp["note"])}</div>'
            await pg.set_content(f'<style>{css}</style><div id="band"></div><div id="t" style="font-size:{fs}px"><span>{html.escape(top)}</span></div><div id="sam">{sam}</div>{bub}{note}')
            await pg.evaluate('document.fonts.load("700 60px Outfit").then(()=>document.fonts.ready)')
            await pg.evaluate('''() => {const t = document.getElementById('t'), s = t.firstElementChild; let f = parseFloat(t.style.fontSize);
                while (f > 40 && (s.offsetHeight > t.clientHeight || s.scrollWidth > t.clientWidth || s.getBoundingClientRect().width > t.clientWidth)) t.style.fontSize = (f -= 2) + 'px'}''')
            await pg.screenshot(path=str(tmp / f'c{i}.png'), omit_background=True)
        await b.close()


def video(sp, tmp, out, crf, av1=False):
    T = sp['total']
    src = ['-loop', '1', '-framerate', str(FPS), '-i', str(sp['src'])] if sp['photo'] else ['-stream_loop', '-1', '-ss', str(sp['start']), '-i', str(sp['src'])]
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', f'color=0x050a1f:s={W}x{H}:r={FPS}', *src, '-ss', '30', '-i', str(R / 'lofi-day.mp3')]
    for i in range(len(sp['cap'])):
        cmd += ['-i', str(tmp / f'c{i}.png')]
    f = [f"[1:v]fps={FPS},{'' if sp['crop'] is None else 'crop=1080:1080:%d:0,' % sp['crop']}scale={sp['w']}:{sp['h']},setsar=1[m]", f"[0:v][m]overlay={sp['x']}:{sp['y']}[v0]"]
    t = 0.0
    for i, c in enumerate(sp['cap']):
        f.append(f"[v{i}][{i + 3}:v]overlay=0:0:enable='gte(t,{t:.3f})*lt(t,{t + c[2]:.3f})'[v{i + 1}]")
        t += c[2]
    f.append(f'[2:a]loudnorm=I=-18,afade=t=in:d=0.2,afade=t=out:st={T - .4}:d=0.4[a]')
    cmd += ['-filter_complex', ';'.join(f), '-map', f"[v{len(sp['cap'])}]", '-map', '[a]', '-t', str(T), *(['-c:v', 'libsvtav1', '-preset', '7', '-b:v', f'{crf}k', '-g', '150', '-pix_fmt', 'yuv420p'] if av1 else ['-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-pix_fmt', 'yuv420p']),
            '-c:a', 'aac', '-b:a', '96k', '-ar', '44100', '-movflags', '+faststart', str(out)]
    subprocess.run(cmd, check=True)


def main():
    sp = plan(json.loads(pathlib.Path(sys.argv[1]).read_text()))
    tmp = pathlib.Path(tempfile.mkdtemp())
    asyncio.run(layers(sp, tmp))
    out = pathlib.Path(sys.argv[2])
    if '--still' in sys.argv:
        k = sys.argv.index('--still')
        video(sp, tmp, tmp / 'x.mp4', 26)
        for i, t in enumerate(sys.argv[k + 1].split(',')):
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', t, '-i', str(tmp / 'x.mp4'), '-frames:v', '1', sys.argv[k + 2].replace('.jpg', f'-{i}.jpg')], check=True)
        return
    kb = int(3_450_000 * 8 / sp['total'] / 1000) - 100      # AV1 keeps the sky grain far better than H.264 at this size
    for crf in (kb, int(kb * .85), int(kb * .7)):
        video(sp, tmp, out, crf, True)
        if out.stat().st_size < 3_700_000:
            break
    print(out, f"{sp['total']:.1f} s, {crf} kb/s AV1, {out.stat().st_size / 1e6:.2f} MB")


main()
