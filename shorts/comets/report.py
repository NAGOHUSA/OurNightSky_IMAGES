#!/usr/bin/env python3
"""COMET REPORT Shorts (2026-12-28): cartoon.py plus one card per comet report: the real SOHO picture, a ring moving along the reported path, and the close-up.
usage: python3 shorts/comets/report.py shorts/comets/2026-12-29-four-comets.json out.mp4 [--still 3.0 still.jpg]
Pictures: shorts/comets/<id>-track.webp and -stack.webp (from ONS_SOHOHUNTER web/submitted). "path" = points in the 1024 px track picture.
Wording: always "possible comet" until the Sungrazer Project confirms. "lines" and "fact" are replaced by "intro", "cases" and "outro".

Greg & Sam cartoon Shorts: a space joke, a true fact, then a plug for the live stream. 1080x1920, about 20 s, under 3.7 MB.
usage: python3 shorts/cartoon.py joke.json out.mp4 [--still 3.0 still.jpg]      (needs playwright + chromium, numpy, ffmpeg)
joke.json: {"pill": "SPACE JOKE TIME 🚀", "scene": "moon" | "haircut" | "party" | "roman" | "hidden" | "rock" | "voyager" | "clipper" | "quasi" | "supermoon", "lines": [["g","..."],["s","..."]], "fact": "..."}
 - lines: "g" = Greg, "s" = Sam, 2 to 4 lines, at most 75 characters each. The LAST line is the punchline. fact: at most 120 characters.
 - the first line fills the first frame, which is also the Short's cover: make it the hook.
 - optional "endTitle" and "endText" (use \n for a line break) replace the words on the closing card, for an announcement Short.
 - optional "date": "YYYY-MM-DD" = the day the Short goes public (default today). It picks Greg's outfit and the holiday hats.
 - optional "outfit": planets, merch, flannel, space, hoodie, cowboy, scientist, hawaiian, baseball, winter, sweater, elf, sleigh, pjs, tux.
   Leave it out and Greg wears a different one each day (outfit_for below; drawn in cartoon.html, OUT).
 - optional "set" = the PLACE (Greg, 2026-12-20: every Short in a different setting): hills, beach, mars, marssnow, lunar, cabin, desert, station,
   camp, dome, living, bedroom, city, saturn, mercury, belt, blackhole, northpole, yard. Pick one that fits the joke. Leave it out and the
   date picks one (set_for below), never the same two days running. Drawn in settings.js; add new ones there and to SETS.
 - optional "flip": true or false = Greg on the right, Sam on the left. Left out, it changes from day to day.
 - optional "photo" (a NASA picture in this repo, e.g. "roman/carina.jpg") with "credit": shown on the fact card.
 - guest characters in the Moon's place: scene "roman" (telescope, camera flash), "hidden" (mystery planet, turns into a tennis ball
   at the punchline), "rock" (asteroid), "quasi" (little asteroid that grows cat ears at the punchline), "voyager" and "clipper" (spacecraft).
 - optional "factTitle" (at most 22 characters) replaces "TRUE SPACE FACT" on the card: "HERE'S WHY ⭐" for a sky question, "SCRIPTURE" for a verse.
 - scene "supermoon": the normal Moon swells a little as the first line plays.
 - scenes: "haircut" eclipses the Moon at the punchline and "party" brings party planets; use "moon" for every other joke.
Voices, music and sound effects are made here from scratch, so there is nothing to license. Log each joke in shorts/jokes.tsv."""
import asyncio
import base64
import datetime
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import wave

import numpy as np

D = pathlib.Path(__file__).resolve().parents[1]
SR, FPS = 44100, 30


ROT = ['merch', 'space', 'planets', 'hoodie', 'cowboy', 'merch', 'scientist', 'hawaiian', 'planets', 'baseball', 'flannel', 'winter']   # no striped shirt (Greg, 2026-12-16)
SPECIAL = {(12, 19): 'sweater', (12, 20): 'elf', (12, 21): 'winter', (12, 22): 'sweater', (12, 23): 'elf', (12, 24): 'sleigh', (12, 25): 'pjs', (12, 31): 'tux', (1, 1): 'tux'}


def outfit_for(d):               # Greg wears something different every day (Greg, 2026-12-16)
    return SPECIAL.get((d.month, d.day)) or ROT[d.toordinal() % len(ROT)]


SETS = ['beach', 'station', 'camp', 'mars', 'city', 'lunar', 'yard', 'saturn', 'desert', 'dome', 'belt', 'bedroom', 'mercury', 'blackhole']
ALLSETS = SETS + ['hills', 'marssnow', 'cabin', 'living', 'northpole']      # the old green hill, snow and Christmas places: only when named in "set"


def set_for(d, j):               # a different place every day; other Shorts on the same day land far apart in the list
    k = 0 if 'JOKE OF THE DAY' in j.get('pill', '') else 7 if j.get('factTitle') else 4
    return SETS[(d.toordinal() + k) % len(SETS)]


def plan(j):
    assert 2 <= len(j['lines']) <= 4 and len(j['fact']) <= 120, 'need 2-4 lines and a fact of at most 120 characters'
    t, L = 0.0, []
    for i, (who, text) in enumerate(j['lines']):
        assert who in 'gs' and len(text) <= 75 and not re.search('[–—]', text), f'line too long or has a long dash: {text}'
        talk = .35 + len(text) * .043
        hold = .9 if i + 1 < len(j['lines']) else 2.0
        L.append({'who': who, 'text': text, 't0': t, 'talk': t + talk, 't1': t + talk + hold})
        t += talk + hold
    punch = L[-1]['talk']
    tf = t
    te = tf + 2.2 + len(j['fact']) * .05
    d = datetime.date.fromisoformat(j['date']) if j.get('date') else datetime.date.today()
    md = (d.month, d.day)
    fit = j.get('outfit') or outfit_for(d)
    fit = 'planets' if fit == 'classic' else fit      # the old striped shirt is retired
    ph = ''
    if j.get('photo'):           # a NASA picture from this repo, shown with its credit on the fact card
        assert j.get('credit'), 'a photo needs its credit line'
        ph = 'data:image/jpeg;base64,' + base64.b64encode((D.parent / j['photo']).read_bytes()).decode()
    place = j.get('set') or set_for(d, j)
    assert place in ALLSETS, f'unknown set: {place}'
    flip = bool(j.get('flip', d.toordinal() % 2)) and j.get('scene') != 'party' and place != 'northpole'      # the sign must stay readable
    assert fit in ROT + list(SPECIAL.values()), f'unknown outfit: {fit}'
    return {'set': place, 'flip': flip, 'pill': j.get('pill', 'SPACE JOKE TIME 🚀'), 'scene': j.get('scene', 'moon'), 'lines': L, 'fact': j['fact'], 'punch': punch, 'tf': tf, 'te': te,
            'end': te + 3.6, 'endTitle': j.get('endTitle', ''), 'endText': j.get('endText', ''), 'factTitle': j.get('factTitle', ''), 'photo': ph, 'credit': j.get('credit', ''), 'hats': (11, 28) <= md <= (12, 25), 'ny': md >= (12, 26) or md == (1, 1), 'outfit': fit}


def plan_cases(j):
    t, L, K, A = 0.0, [], [], {}
    def say(who, text, hold, card=None):
        nonlocal t
        assert len(text) <= 62 and not re.search('[–—]', text), text
        talk = .3 + len(text) * .04
        L.append({'who': who, 'text': text, 't0': t, 'talk': t + talk, 't1': t + talk + hold, 'card': card}); t += talk + hold
    for w, x in j['intro']: say(w, x, .6)
    for i, c in enumerate(j['cases']):
        a = t; say('g', c['g'], .5, i); b = t; say('s', c['s'], c.get('hold', .55), i); K.append({**c, 't0': a, 'ts': b, 't1': t})
    punch = L[-1]['talk'] - .2
    for w, x in j['outro']: say(w, x, .8)
    A = plan({**j, 'lines': [['g', 'a'], ['s', 'b']], 'fact': 'x'})
    return {**A, 'lines': L, 'cases': K, 'data': {c['id']: {k: 'data:image/webp;base64,' + base64.b64encode((D / f"comets/{c['id']}-{k}.webp").read_bytes()).decode() for k in ('track', 'stack')} for c in j['cases']}, 'punch': punch, 'tf': t, 'te': t, 'end': t + 4.0}


def sound(sp, out):
    n = int(sp['end'] * SR)
    mix, rng = np.zeros(n + SR), np.random.default_rng(4)

    def put(t, x, g=1.0):
        i = int(t * SR)
        x = x[:len(mix) - i]
        mix[i:i + len(x)] += x * g

    def env(m, a=.004, r=.03):
        e = np.ones(m); k, q = int(a * SR), int(r * SR)
        e[:k] = np.linspace(0, 1, k); e[-q:] *= np.linspace(1, 0, q)
        return e

    def pluck(f, d=.9):          # soft ukulele-like string
        p = int(SR / f); b = np.convolve(rng.uniform(-1, 1, p), np.ones(4) / 4, 'same'); m = int(d * SR); y = np.empty(m)
        for i in range(0, m, p):
            k = min(p, m - i); y[i:i + k] = b[:k]; b = .5 * (b + np.roll(b, 1)) * .992
        return y * env(m, .002, .08)

    def voice(f, d, v):          # one cartoon syllable: a buzzy tone through two moving vowel peaks
        m = int(d * SR); t = np.arange(m) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + .06 * np.sin(np.pi * t / d))) / SR
        y = np.zeros(m)
        for h in range(1, 16):
            fh = f * h; y += np.sin(ph * h) * (np.exp(-((fh - v[0]) / 220) ** 2) + .55 * np.exp(-((fh - v[1]) / 330) ** 2) + .06 / h)
        return y * env(m, .008, .025)
    vow = [(730, 1250), (520, 1850), (320, 2250), (480, 950), (350, 800)]
    chords = [[262, 330, 392], [196, 247, 392], [220, 262, 330], [175, 262, 349]]
    beat = 60 / 116
    for b in range(int(sp['end'] / beat)):
        c = chords[(b // 4) % 4]
        put(b * beat, pluck(c[0] / 2, .7), .10)
        for k, f in enumerate(c):
            put((b + .5) * beat + k * .012, pluck(f * 2 if k == 0 else f, .5), .055)
    for l in sp['lines']:
        if l['t0'] > 0:
            m = int(.09 * SR); put(l['t0'], np.sin(2 * np.pi * np.cumsum(np.linspace(380, 900, m)) / SR) * env(m), .22)
        t, i = l['t0'] + .12, 0
        while t < l['talk'] - .05:
            up = 1 + .25 * max(0, 1 - (l['talk'] - t) / .4) if l['text'].endswith('?') else 1
            f = (rng.uniform(118, 165) if l['who'] == 'g' else rng.uniform(370, 520)) * up
            d = rng.uniform(.075, .12)
            if rng.random() > .13:
                put(t, voice(f, d, np.array(rng.choice(vow)) * (1 if l['who'] == 'g' else 1.35)), .16 if l['who'] == 'g' else .13)
            t += d + .02

    def drum(f, d, g, t, noise=.3):
        m = int(d * SR); x = np.arange(m) / SR
        put(t, (np.sin(2 * np.pi * f * x * (1 + .4 * np.exp(-x * 30))) + noise * rng.uniform(-1, 1, m)) * np.exp(-x * 16), g)
    P = sp['punch'] + .05        # ba-dum tss, then two happy yips
    drum(190, .25, .4, P); drum(130, .3, .45, P + .17)
    m = int(.9 * SR); put(P + .38, np.diff(rng.uniform(-1, 1, m + 1)) * np.exp(-np.arange(m) / SR * 5), .16)
    for k in (.75, 1.0):
        m = int(.13 * SR); f = np.concatenate([np.linspace(520, 980, m // 3), np.linspace(980, 430, m - m // 3)]); ph = 2 * np.pi * np.cumsum(f) / SR
        put(P + k, (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph) + .15 * rng.uniform(-1, 1, m)) * env(m, .01, .05), .17)
    for c in sp['cases']:           # a thump as each verdict stamp lands
        drum(150, .28, .42, c['ts'] + .12, .5)
    for base in (sp['te'],):
        for k, f in enumerate((784, 988, 1175, 1568)):
            m = int(.5 * SR); x = np.arange(m) / SR; put(base + k * .07, np.sin(2 * np.pi * f * x) * np.exp(-x * 7), .11)
    y = np.tanh(mix[:n] * 1.5); y *= .8 / np.abs(y).max(); y[-SR // 3:] *= np.linspace(1, 0, SR // 3)
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype('<i2').tobytes())


def page(sp):
    field = (D.parent / 'chars/field.svg').read_text()
    g = re.search(r'<svg viewBox="0 -40 440 860".*?</svg>', field, re.S).group(0)
    g = re.sub(r'<svg [^>]*>', '<svg viewBox="0 -40 440 860" y="-40" width="440" height="860">', g, count=1)
    s = re.sub(r'(id="|url\(#|href="#)', r'\1sm_', (D.parent / 'chars/sam.svg').read_text())
    font = '\n'.join(re.findall(r'<link[^>]+fonts[^>]+>', (D.parent / 'index.src.html').read_text())) + '<style>' + '\n'.join(re.findall(r'@font-face\{.*?\}', (D.parent / 'index.html').read_text(), re.S)) + '</style>'
    h = (D / 'comets/report.html').read_text()
    for k, v in (('__PLACES__', (D / 'settings.js').read_text()), ('__FONT__', font), ('__GREG__', json.dumps(g)), ('__SAM__', json.dumps(s)), ('__SPEC__', json.dumps(sp))):
        h = h.replace(k, v.replace('</', '<\\/') if k not in ('__FONT__', '__PLACES__') else v, 1)
    return h


async def shots(sp, times, name):
    from playwright.async_api import async_playwright
    f = pathlib.Path(tempfile.mkdtemp()) / 'p.html'; f.write_text(page(sp))
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1080, 'height': 1920}); bad = []
        pg.on('pageerror', lambda e: bad.append(str(e)))
        await pg.goto(f.as_uri()); await pg.evaluate('IMGS');await pg.evaluate('document.fonts.load("700 60px Outfit").then(()=>document.fonts.ready)')
        for i, t in enumerate(times):
            await pg.evaluate(f'draw({t:.4f})'); await pg.screenshot(path=name(i), type='jpeg', quality=93)
        await b.close()
        assert not bad, bad


def main():
    j = json.loads(pathlib.Path(sys.argv[1]).read_text()); sp = plan_cases(j)
    if '--still' in sys.argv:
        k = sys.argv.index('--still'); ts = [float(x) for x in sys.argv[k + 1].split(',')]
        asyncio.run(shots(sp, ts, lambda i: sys.argv[k + 2].replace('.jpg', f'-{i}.jpg')))
        print({k: v for k, v in sp.items() if isinstance(v, float)}); return
    tmp = pathlib.Path(tempfile.mkdtemp()); sound(sp, tmp / 'a.wav')
    n = int(sp['end'] * FPS)
    asyncio.run(shots(sp, [i / FPS for i in range(n)], lambda i: str(tmp / f'{i:05d}.jpg')))
    for crf in (19, 21, 23, 25, 27, 29):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(tmp / '%05d.jpg'), '-i', str(tmp / 'a.wav'), '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf),
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-shortest', '-movflags', '+faststart', sys.argv[2]], check=True)
        if pathlib.Path(sys.argv[2]).stat().st_size < 3_700_000:
            break
    print(sys.argv[2], f"{sp['end']:.1f} s, crf {crf}, {pathlib.Path(sys.argv[2]).stat().st_size / 1e6:.2f} MB")


main()
