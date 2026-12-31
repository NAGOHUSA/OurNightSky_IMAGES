#!/usr/bin/env python3
"""Greg & Sam cartoon Shorts: a space joke, a true fact, then a plug for the live stream. 1080x1920, about 20 s, under 3.7 MB.
usage: python3 shorts/cartoon.py joke.json out.mp4 [--still 3.0 still.jpg]      (needs playwright + chromium, numpy, ffmpeg)
joke.json: {"pill": "SPACE JOKE TIME 🚀", "scene": "moon" | "haircut" | "party" | "roman" | "hidden" | "rock" | "voyager" | "clipper" | "quasi" | "supermoon", "lines": [["g","..."],["s","..."]], "fact": "..."}
 - lines: "g" = Greg, "s" = Sam, 2 to 4 lines, at most 75 characters each. The LAST line is the punchline. fact: at most 120 characters.
 - the first line fills the first frame, which is also the Short's cover: make it the hook.
 - music variety (Greg, 2026-12-30): fast cartoons and any cartoon with "music" use shorts/music_pool.py (8 original styles), never the same
   style twice within a week (shorts/music_log.tsv). Other cartoons keep the original ukulele. "cta" sets the end card's like and subscribe line.
 - fast pacing (Greg, 2026-12-30): automatic for "JOKE OF THE DAY" dated Jan 5, 2027 or later; "fast": true or false overrides it.
   12 to 15 s, 3 or 4 lines of at most 50 characters, a fact of at most 70 characters shown in the middle (before the punchline),
   each beat at most 2.5 s, rimshot as the punchline appears, and a 2 s end card.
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

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import music_pool

D = pathlib.Path(__file__).resolve().parent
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
    day = datetime.date.fromisoformat(j['date']) if j.get('date') else datetime.date.today()
    fast = j.get('fast', 'JOKE OF THE DAY' in j.get('pill', '') and day >= datetime.date(2027, 1, 5))
    if fast:
        assert 3 <= len(j['lines']) <= 4, 'fast cartoon: use 3 or 4 short lines'
        assert len(j['fact']) <= 70, 'fast cartoon: fact of at most 70 characters'
    t, L = 0.0, []
    durations = []
    if fast:
        durations = [min(2.5, max(1.6, .65 + len(text) * .037)) for _, text in j['lines']]
        fact_d = min(2.5, max(2.0, .8 + len(j['fact']) * .024))
        missing = 12.001 - (sum(durations) + fact_d + 2.0)
        if missing > 0:
            all_d = durations + [fact_d]
            for _ in range(10):
                spare = [max(0.0, 2.5 - x) for x in all_d]
                if sum(spare) < 1e-9 or missing < 1e-9:
                    break
                amount = min(missing, sum(spare))
                all_d = [x + amount * y / sum(spare) for x, y in zip(all_d, spare)]
                missing -= amount
            durations, fact_d = all_d[:-1], all_d[-1]
        durations = [min(2.5, x) for x in durations]
    middle = (len(j['lines']) - 1) // 2 + 1      # fact goes after one or two setup lines
    for i, (who, text) in enumerate(j['lines']):
        assert who in 'gs' and len(text) <= 75 and not re.search('[–—]', text), f'line too long or has a long dash: {text}'
        if fast:
            assert len(text) <= 50, f'fast cartoon: at most 50 characters per line: {text}'
            if i == middle:
                tf = t
                t += fact_d
                fe = t
            dur = durations[i]
            L.append({'who': who, 'text': text, 't0': t, 'talk': t + dur - .25, 't1': t + dur})
            t += dur
        else:
            talk = .35 + len(text) * .043
            hold = .9 if i + 1 < len(j['lines']) else 2.0
            L.append({'who': who, 'text': text, 't0': t, 'talk': t + talk, 't1': t + talk + hold})
            t += talk + hold
    if fast:
        punch = L[-1]['t0']          # rimshot as soon as the punchline appears
        te = t
    else:
        punch = L[-1]['talk']
        tf = t
        te = tf + 2.2 + len(j['fact']) * .05
        fe = te
    d = datetime.date.fromisoformat(j['date']) if j.get('date') else datetime.date.today()
    mkey = f"cartoon|{j.get('date', '')}|{j['lines'][0][1]}"
    music = music_pool.pick(j.get('date'), j.get('music'), mkey) if (fast or j.get('music')) else 'classic'
    cta = j.get('cta', "Like and subscribe! It's like petting Sam!")
    assert len(cta) <= 60 and not re.search('[\u2013\u2014]', cta), 'cta: at most 60 characters, no long dashes'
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
            'end': te + (2.0 if fast else 3.6), 'fast': bool(fast), 'music': music, 'cta': cta, 'mkey': mkey, 'fe': fe, 'endTitle': j.get('endTitle', ''), 'endText': j.get('endText', ''), 'factTitle': j.get('factTitle', ''), 'photo': ph, 'credit': j.get('credit', ''), 'hats': (11, 28) <= md <= (12, 25), 'ny': md >= (12, 26) or md == (1, 1), 'outfit': fit}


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
    if sp.get('music') and sp['music'] != 'classic':
        track = music_pool.render(sp['music'], sp['end'])
        mix[:len(track)] += track[:len(mix)] * .42
    else:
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
    for base in (sp['tf'], sp['te']):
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
    h = (D / 'cartoon.html').read_text()
    for k, v in (('__PLACES__', (D / 'settings.js').read_text()), ('__FONT__', font), ('__GREG__', json.dumps(g)), ('__SAM__', json.dumps(s)), ('__SPEC__', json.dumps(sp))):
        h = h.replace(k, v.replace('</', '<\\/') if k not in ('__FONT__', '__PLACES__') else v, 1)
    return h


async def shots(sp, times, name):
    from playwright.async_api import async_playwright
    f = pathlib.Path(tempfile.mkdtemp()) / 'p.html'; f.write_text(page(sp))
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1080, 'height': 1920}); bad = []
        pg.on('pageerror', lambda e: bad.append(str(e)))
        await pg.goto(f.as_uri()); await pg.evaluate('document.fonts.load("700 60px Outfit").then(()=>document.fonts.ready)')
        for i, t in enumerate(times):
            await pg.evaluate(f'draw({t:.4f})'); await pg.screenshot(path=name(i), type='jpeg', quality=93)
        await b.close()
        assert not bad, bad


def main():
    j = json.loads(pathlib.Path(sys.argv[1]).read_text()); sp = plan(j)
    if '--still' in sys.argv:
        k = sys.argv.index('--still'); ts = [float(x) for x in sys.argv[k + 1].split(',')]
        asyncio.run(shots(sp, ts, lambda i: sys.argv[k + 2].replace('.jpg', f'-{i}.jpg')))
        print({k: v for k, v in sp.items() if isinstance(v, float)}); return
    tmp = pathlib.Path(tempfile.mkdtemp()); sound(sp, tmp / 'a.wav')
    if '--nolog' not in sys.argv and sp.get('music') != 'classic':
        music_pool.log_use(pathlib.Path(sys.argv[1]).stem and json.loads(pathlib.Path(sys.argv[1]).read_text()).get('date'), sp['music'], sp['mkey'], sys.argv[2])
    n = int(sp['end'] * FPS)
    asyncio.run(shots(sp, [i / FPS for i in range(n)], lambda i: str(tmp / f'{i:05d}.jpg')))
    for crf in (21, 24, 27, 30, 33):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(tmp / '%05d.jpg'), '-i', str(tmp / 'a.wav'), '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf),
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-shortest', '-movflags', '+faststart', sys.argv[2]], check=True)
        if pathlib.Path(sys.argv[2]).stat().st_size < 3_700_000:
            break
    print(sys.argv[2], f"{sp['end']:.1f} s, crf {crf}, {pathlib.Path(sys.argv[2]).stat().st_size / 1e6:.2f} MB")


main()
