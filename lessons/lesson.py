#!/usr/bin/env python3
"""Greg & Sam Explain: one lesson as a 1920x1080 video, 60 to 95 s. Voices and music are made here, nothing to license.
usage: python3 lessons/lesson.py lessons/2026-12-30-two-stars.js out.mp4   |   ... --still 3,20,40 x.jpg   |   ... --plan   |   ... --thumb thumb.jpg
A lesson file sets LESSON = {title, kicker?, beats:[...], ask:{q, options, right}, scene(ctx), thumb:{t:second, words:['2 or 3','big words'], y?}, about, idea, tryit}. See the pilot lesson and lessons/README.md.
beats: {who:'g'|'s', text (at most 90 characters), at:'name of the stage'} or {ask:'q', sec:8} or {ask:'a', who, text}; happy:true = both bounce.
Needs playwright + chromium, numpy, ffmpeg. Files over 6.5 MB are squeezed, because the Drive connector stops at about 7 MB."""
import asyncio, base64, json, pathlib, re, subprocess, sys, tempfile, wave
import numpy as np
D = pathlib.Path(__file__).resolve().parent
R, SR, FPS = D.parent, 44100, 24


def load(p):
    js = pathlib.Path(p).read_text()
    out = subprocess.run(['node', '-e', js.replace('const LESSON', 'globalThis.LESSON', 1) + ';console.log(JSON.stringify(LESSON))'], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr[-600:]
    L, t, B = json.loads(out.stdout), 0.0, []
    for b in L['beats']:
        x = b.get('text', '')
        assert len(x) <= 90 and not re.search('[–—]', x), f'too long, or a long dash: {x}'
        words = len(x.split())
        d = b.get('sec') or max(2.6, words / 2.7 + 1.0)          # comfortable reading speed on a TV
        B.append({**b, 't0': t, 't1': t + d, 'talk': min(d - .5, .4 + words * .3)})
        t += d
    assert 45 <= t <= 100, f'{t:.0f} s: aim for 60 to 95'
    return js, {'beats': B, 'end': t, 'title': L['title']}


def sound(sp, out):
    n = int(sp['end'] * SR); mix = np.zeros(n + SR); rng = np.random.default_rng(5)

    def put(t, x, g):
        i = int(t * SR); x = x[:max(0, len(mix) - i)]; mix[i:i + len(x)] += x * g

    def env(m, a=.005, r=.03):
        e = np.ones(m); k, q = max(1, int(a * SR)), min(m, int(r * SR)); e[:k] = np.linspace(0, 1, k); e[-q:] *= np.linspace(1, 0, q); return e

    def pluck(f, d):
        p = int(SR / f); b = np.convolve(rng.uniform(-1, 1, p), np.ones(4) / 4, 'same'); m = int(d * SR); y = np.empty(m)
        for i in range(0, m, p):
            k = min(p, m - i); y[i:i + k] = b[:k]; b = .5 * (b + np.roll(b, 1)) * .994
        return y * env(m, .002, .1)

    def voice(f, d, v):
        m = int(d * SR); x = np.arange(m) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + .06 * np.sin(np.pi * x / d))) / SR; y = np.zeros(m)
        for h in range(1, 14):
            fh = f * h; y += np.sin(ph * h) * (np.exp(-((fh - v[0]) / 220) ** 2) + .55 * np.exp(-((fh - v[1]) / 330) ** 2) + .05 / h)
        return y * env(m, .008, .025)
    vow, ch, beat = [(730, 1250), (520, 1850), (320, 2250), (480, 950), (350, 800)], [[262, 330, 392], [220, 262, 330], [175, 262, 349], [196, 247, 392]], 60 / 92
    for b in range(int(sp['end'] / beat)):
        c = ch[(b // 4) % 4]; put(b * beat, pluck(c[0] / 2, 1.0), .08); put((b + .5) * beat, pluck(c[b % 3] * 2, .7), .045)
    for b in sp['beats']:
        if b.get('text') and b.get('who'):
            t = b['t0'] + .12
            while t < b['talk'] + b['t0'] - .05:
                g = b['who'] == 'g'; d = rng.uniform(.08, .13)
                if rng.random() > .14:
                    put(t, voice(rng.uniform(118, 160) if g else rng.uniform(370, 500), d, np.array(vow[rng.integers(5)]) * (1 if g else 1.35)), .12 if g else .10)
                t += d + .03
        if b.get('ask') == 'q':
            for k in range(int(b['t1'] - b['t0'])):
                m = int(.05 * SR); put(b['t0'] + k, np.sin(2 * np.pi * 900 * np.arange(m) / SR) * env(m, .002, .04), .06)
        if b.get('ask') == 'a' or b.get('at') == 'title':
            for k, f in enumerate((784, 988, 1175, 1568)):
                m = int(.5 * SR); x = np.arange(m) / SR; put(b['t0'] + k * .08, np.sin(2 * np.pi * f * x) * np.exp(-x * 7), .09)
    y = np.tanh(mix[:n] * 1.5); y *= .7 / np.abs(y).max(); y[-SR:] *= np.linspace(1, 0, SR)
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype('<i2').tobytes())


def page(js, sp):
    field = (R / 'chars/field.svg').read_text()
    g = re.sub(r'<svg [^>]*>', '<svg viewBox="0 -40 440 860" width="440" height="860">', re.search(r'<svg viewBox="0 -40 440 860".*?</svg>', field, re.S).group(0), count=1)
    s = re.sub(r'(id="|url\(#|href="#)', r'\1sm_', (R / 'chars/sam.svg').read_text())
    font = '<style>@font-face{font-family:Outfit;font-weight:400 900;src:url(data:font/woff2;base64,' + base64.b64encode((R / 'shorts/outfit-latin-700-normal.woff2').read_bytes()).decode() + ')}</style>'
    h = (D / 'lesson.html').read_text()
    for k, v in (('__FONT__', font), ('__NAME__', 'data:image/png;base64,' + base64.b64encode((R / 'brand/name.png').read_bytes()).decode()), ('__SPEC__', json.dumps(sp).replace('</', '<\\/')),
                 ('__GREG__', json.dumps(g).replace('</', '<\\/')), ('__SAM__', json.dumps(s).replace('</', '<\\/')), ('__LESSON__', js)):
        h = h.replace(k, v, 1)
    return h


async def shots(js, sp, times, name, workers=1, after='', before=''):
    from playwright.async_api import async_playwright
    f = pathlib.Path(tempfile.mkdtemp()) / 'p.html'; f.write_text(page(js, sp)); bad = []
    async with async_playwright() as p:
        b = await p.chromium.launch()

        async def run(part):
            pg = await b.new_page(viewport={'width': 1920, 'height': 1080}); pg.on('pageerror', lambda e: bad.append(str(e)))
            await pg.goto(f.as_uri()); await pg.evaluate('Promise.all(["700 60px Outfit","800 60px Outfit"].map(x=>document.fonts.load(x))).then(()=>document.fonts.ready)')
            for i, t in part:
                await pg.evaluate(f'{before}draw({t:.4f});{after}'); await pg.screenshot(path=name(i), type='jpeg', quality=92)
        L = list(enumerate(times)); await asyncio.gather(*(run(L[k::workers]) for k in range(workers))); await b.close()
    assert not bad, bad[:3]


def main():
    js, sp = load(sys.argv[1])
    if '--plan' in sys.argv:
        [print(f"{b['t0']:5.1f} {b['t1']:5.1f} {b.get('at', b.get('ask', ''))} {b.get('text', '')}") for b in sp['beats']]; return
    if '--thumb' in sys.argv:
        o = sys.argv[sys.argv.index('--thumb') + 1]; t = float(subprocess.run(['node', '-e', js.replace('const LESSON', 'globalThis.LESSON', 1) + ';console.log(LESSON.thumb.t)'], capture_output=True, text=True).stdout)
        asyncio.run(shots(js, sp, [t], lambda i: o, after='thumb()', before='window.TH=1;')); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', o, '-vf', 'scale=1280:720', '-q:v', '2', o + '.tmp.jpg'], check=True); pathlib.Path(o + '.tmp.jpg').replace(o); return
    if '--still' in sys.argv:
        k = sys.argv.index('--still'); asyncio.run(shots(js, sp, [float(x) for x in sys.argv[k + 1].split(',')], lambda i: sys.argv[k + 2].replace('.jpg', f'-{i:02d}.jpg'))); return
    tmp = pathlib.Path(tempfile.mkdtemp()); sound(sp, tmp / 'a.wav')
    asyncio.run(shots(js, sp, [i / FPS for i in range(int(sp['end'] * FPS))], lambda i: str(tmp / f'{i:05d}.jpg'), 4))
    for crf in (20, 23, 26, 29, 32):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(tmp / '%05d.jpg'), '-i', str(tmp / 'a.wav'), '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', str(crf),
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-shortest', '-movflags', '+faststart', sys.argv[2]], check=True)
        size = pathlib.Path(sys.argv[2]).stat().st_size
        if size < 6_500_000:
            break
    print(sys.argv[2], f"{sp['end']:.1f} s, crf {crf}, {size / 1e6:.2f} MB")


if __name__ == '__main__':
    main()
