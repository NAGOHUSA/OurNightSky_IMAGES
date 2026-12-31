#!/usr/bin/env python3
"""A pool of original upbeat music for Our Night Sky Shorts, generated from scratch (nothing to license).
Greg, 2026-12-30: "Let's mix up the music each time".

Fourteen styles: brightpop, chiptune, funk, surf, pizzicato, synthwave, ukulele, ska, disco, march, bossa,
ragtime, calypso, electro. Fourteen lets two Shorts a day go a whole week with no repeated style.
pick(date, name, key, log=True) returns a style name:
 - "name" (from the Short's JSON, "music") wins if given;
 - otherwise it rotates through the pool by date and key, skipping any style used within 6 days of "date", before or after
   (so Shorts rendered out of calendar order still differ), as logged in shorts/music_log.tsv.
log_use(date, style, key, out) appends a row to shorts/music_log.tsv (renderers call it unless --nolog).
render(style, seconds) returns a mono float array at 44100 Hz, peak about 0.9."""
import datetime
import math
import pathlib

import numpy as np

SR = 44100
D = pathlib.Path(__file__).resolve().parent
LOG = D / 'music_log.tsv'
STYLES = ['brightpop', 'chiptune', 'funk', 'surf', 'pizzicato', 'synthwave', 'ukulele', 'ska',
          'disco', 'march', 'bossa', 'ragtime', 'calypso', 'electro']


def _log_rows():
    if not LOG.exists():
        return []
    rows = []
    for line in LOG.read_text().splitlines()[1:]:
        p = line.split('\t')
        if len(p) >= 3:
            rows.append(p)
    return rows


def pick(date, name=None, key='', log=True):
    if name:
        assert name in STYLES, f'music: one of {", ".join(STYLES)}'
        return name
    d = datetime.date.fromisoformat(date) if date else datetime.date.today()
    rows = _log_rows()
    for p in rows:                      # same Short rendered again: keep its music
        if key and p[2] == key:
            return p[1]
    recent = set()
    for p in rows:
        try:
            dd = datetime.date.fromisoformat(p[0])
        except ValueError:
            continue
        if abs((d - dd).days) <= 6:
            recent.add(p[1])
    start = (d.toordinal() * 3 + sum(map(ord, key))) % len(STYLES)
    for k in range(len(STYLES)):
        s = STYLES[(start + k) % len(STYLES)]
        if s not in recent:
            return s
    # everything was used this week: take the one used longest ago
    last = {}
    for p in rows:
        last[p[1]] = p[0]
    return min(STYLES, key=lambda s: last.get(s, ''))


def log_use(date, style, key, out):
    new = not LOG.exists()
    with LOG.open('a') as f:
        if new:
            f.write('date\tmusic\tkey\tfile\trendered\n')
        f.write(f"{date or datetime.date.today().isoformat()}\t{style}\t{key}\t{pathlib.Path(out).name}\t{datetime.datetime.now():%Y-%m-%d %H:%M}\n")


def render(style, T, seed=7):
    n = int(T * SR) + SR
    y = np.zeros(n)
    rng = np.random.default_rng(seed)

    def put(t, x, g=1.0):
        i = int(t * SR)
        if i < 0 or i >= n:
            return
        x = x[:n - i]
        y[i:i + len(x)] += x * g

    def ts(d):
        return np.arange(int(d * SR)) / SR

    def hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def env(m, a=.004, r=.03):
        e = np.ones(m)
        k, q = max(1, int(a * SR)), max(1, int(r * SR))
        e[:k] = np.linspace(0, 1, k)
        e[-q:] *= np.linspace(1, 0, q)
        return e

    def osc(kind, f, d, sweep=None):
        x = ts(d)
        fr = np.full(len(x), f) if sweep is None else sweep(x)
        ph = 2 * np.pi * np.cumsum(fr) / SR
        if kind == 'sin':
            return np.sin(ph)
        if kind == 'square':
            return np.sign(np.sin(ph)) * .7
        if kind == 'pulse':
            return np.where((ph / (2 * np.pi)) % 1 < .25, .7, -.7)
        if kind == 'saw':
            return 2 * ((ph / (2 * np.pi)) % 1) - 1
        if kind == 'tri':
            return 2 * np.abs(2 * ((ph / (2 * np.pi)) % 1) - 1) - 1
        raise ValueError(kind)

    def ks(f, d, bright=.5, decay=.996):
        p = max(2, int(SR / f))
        b = rng.uniform(-1, 1, p)
        b = bright * b + (1 - bright) * np.convolve(b, np.ones(4) / 4, 'same')
        m = int(d * SR)
        out = np.empty(m)
        for i in range(0, m, p):
            k = min(p, m - i)
            out[i:i + k] = b[:k]
            b = .5 * (b + np.roll(b, 1)) * decay
        return out * env(m, .002, .05)

    def kick(t, g=.5):
        x = ts(.22)
        put(t, np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-x * 35)) / SR) * np.exp(-x * 15), g)

    def snare(t, g=.25):
        m = int(.14 * SR)
        x = np.arange(m) / SR
        put(t, rng.uniform(-1, 1, m) * np.exp(-x * 26) + .5 * np.sin(2 * np.pi * 190 * x) * np.exp(-x * 30), g)

    def hat(t, g=.08, d=.05):
        x = ts(d)
        put(t, np.diff(rng.uniform(-1, 1, len(x) + 1)) * np.exp(-x * 60), g)

    def tone(kind, m, d, decay=6, a=.004):
        x = ts(d)
        return osc(kind, hz(m), d) * np.exp(-x * decay) * env(len(x), a, .03)

    # progressions as MIDI roots with chord tones
    if style == 'brightpop':
        beat = 60 / 132
        prog = [(60, 64, 67), (67, 71, 74), (57, 60, 64), (65, 69, 72)]
        mel = [72, 76, 79, 76, 74, 79, 83, 79, 72, 76, 81, 76, 72, 77, 81, 84]
        for k in range(int(T / (beat / 2)) + 1):
            t = k * beat / 2
            ch = prog[(k // 8) % 4]
            if k % 2 == 0:
                kick(t)
                put(t, tone('sin', ch[0] - 24, beat * .8, 5), .25)
                if (k // 2) % 2 == 1:
                    snare(t, .2)
            else:
                hat(t)
                for c in ch:
                    put(t, tone('tri', c, .25, 9), .07)
            if k % 8 != 7:
                f = hz(mel[k % 16])
                x = ts(.3)
                v = (np.sin(2 * np.pi * f * x) + .45 * np.sin(4 * np.pi * f * x) + .22 * np.sin(6 * np.pi * f * x)) * np.exp(-x * 9)
                put(t, v * env(len(x)), .105)
    elif style == 'chiptune':
        beat = 60 / 150
        prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]   # A minor
        mel = [76, 72, 69, 72, 77, 72, 69, 77, 79, 76, 72, 76, 74, 71, 67, 71]
        for k in range(int(T / (beat / 2)) + 1):
            t = k * beat / 2
            ch = prog[(k // 8) % 4]
            put(t, tone('pulse', ch[(k * 2) % 3] + 12, beat * .45, 7), .07)      # fast arpeggio
            if k % 2 == 0:
                put(t, tone('tri', ch[0] - 12, beat * .9, 3), .22)
                if (k // 2) % 2 == 0:
                    kick(t, .45)
                else:
                    m = int(.1 * SR)
                    put(t, rng.uniform(-1, 1, m) * np.exp(-np.arange(m) / SR * 30), .22)
            else:
                hat(t, .05, .03)
            if k % 4 != 3:
                put(t, tone('square', mel[k % 16], beat * .9, 3), .075)
    elif style == 'funk':
        beat = 60 / 108
        prog = [(64, 67, 71, 74), (62, 66, 69, 72), (64, 67, 71, 74), (57, 61, 64, 67)]   # E7, D7, E7, A7
        bass = [0, 12, 0, 7, 0, 10, 12, 7]
        steps = int(T / (beat / 4)) + 1
        for k in range(steps):
            t = k * beat / 4
            ch = prog[(k // 16) % 4]
            s = k % 16
            if s in (0, 3, 6, 8, 11, 14):
                kick(t, .45)
            if s in (4, 12):
                snare(t, .28)
            if s in (7, 15):
                snare(t, .1)
            hat(t, .05 if s % 2 else .08, .035)
            if s in (0, 2, 3, 6, 8, 10, 11, 14):
                put(t, tone('saw', ch[0] - 24 + bass[s % 8] % 12, beat * .45, 9), .20)
            if s in (2, 5, 8, 11, 13):
                for c in ch[1:]:
                    put(t, ks(hz(c + 12), .18, .9, .985), .07)
    elif style == 'surf':
        beat = 60 / 160
        prog = [(52, 55, 59), (48, 52, 55), (57, 60, 64), (59, 63, 66)]   # E, C, A, B
        mel = [76, 75, 76, 79, 76, 75, 76, 71, 72, 71, 72, 76, 75, 74, 75, 71]
        for k in range(int(T / (beat / 2)) + 1):
            t = k * beat / 2
            ch = prog[(k // 8) % 4]
            if k % 2 == 0:
                put(t, tone('sin', ch[0] - 12 + (0 if (k // 2) % 2 == 0 else 7), beat * .9, 4), .22)
                if (k // 2) % 2 == 0:
                    kick(t, .35)
                else:
                    snare(t, .2)
            # tremolo picking
            f = hz(mel[k % 16] + 12)
            d = beat * .48
            x = ts(d)
            trem = .55 + .45 * np.sign(np.sin(2 * np.pi * 14 * x))
            v = ks(f, d, .95, .997) * (.6 + .4 * trem)
            put(t, v, .11)
            if k % 2 == 1:
                for c in ch:
                    put(t, ks(hz(c), beat * .4, .8, .99), .05)
            hat(t, .04, .03)
    elif style == 'pizzicato':
        beat = 60 / 120
        prog = [(60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)]
        mel = [72, 74, 76, 79, 77, 76, 74, 72, 71, 74, 77, 79, 76, 74, 72, 67]
        for k in range(int(T / (beat / 2)) + 1):
            t = k * beat / 2
            ch = prog[(k // 8) % 4]
            if k % 2 == 0:
                put(t, ks(hz(ch[0] - 24), beat * .8, .3, .99), .28)
            else:
                for c in ch:
                    put(t + .0, ks(hz(c), .22, .55, .985), .09)
            if k % 8 in (0, 4):
                kick(t, .25)
            put(t, ks(hz(mel[k % 16]), .35, .6, .992), .16)
            if k % 4 == 2:
                x = ts(.3)
                put(t, np.sin(2 * np.pi * hz(ch[2] + 24) * x) * np.exp(-x * 10), .05)
    elif style == 'synthwave':
        beat = 60 / 112
        prog = [(62, 65, 69), (58, 62, 65), (53, 57, 60), (60, 64, 67)]   # D minor
        mel = [74, 77, 81, 77, 74, 70, 74, 77, 69, 72, 77, 72, 72, 76, 79, 76]
        for k in range(int(T / (beat / 2)) + 1):
            t = k * beat / 2
            ch = prog[(k // 8) % 4]
            if k % 8 == 0:
                for c in ch:
                    d = beat * 4
                    x = ts(d)
                    v = (osc('saw', hz(c), d) + osc('saw', hz(c) * 1.006, d)) * .5
                    v = np.convolve(v, np.ones(6) / 6, 'same')
                    put(t, v * env(len(x), .08, .2), .06)
            put(t, tone('saw', ch[0] - 24, beat * .42, 4), .20)       # driving eighth bass
            if k % 2 == 0:
                if (k // 2) % 2 == 0:
                    kick(t, .5)
                else:
                    snare(t, .26)
            else:
                hat(t, .06)
            if k % 2 == 0 or k % 4 == 3:
                d = beat * .9
                x = ts(d)
                f = hz(mel[k % 16])
                v = osc('saw', f, d) * (.7 + .3 * np.sin(2 * np.pi * 5.5 * x))
                put(t, np.convolve(v, np.ones(3) / 3, 'same') * env(len(x), .01, .08), .07)
    elif style == 'ukulele':
        beat = 60 / 104
        prog = [(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)]
        for k in range(int(T / (beat / 2)) + 1):
            t = k * beat / 2
            ch = prog[(k // 8) % 4]
            s = k % 8
            if s in (0, 4):
                put(t, ks(hz(ch[0] - 12), beat, .35, .994), .2)
            if s in (1, 3, 5, 6):
                for i, c in enumerate(ch):
                    put(t + i * .012, ks(hz(c + 12), .45, .7, .993), .085)
            if s == 0:
                kick(t, .3)
            if s == 4:
                snare(t, .16)
            if s in (2, 7):
                x = ts(.25)
                put(t, np.sin(2 * np.pi * hz(ch[2] + 24) * x) * np.exp(-x * 12), .05)
            hat(t, .035, .03)
    elif style == 'ska':
        beat = 60 / 140
        prog = [(60, 64, 67), (57, 60, 64), (62, 65, 69), (55, 59, 62)]
        horn = [72, 76, 79, 76, 72, 69, 72, 76, 74, 77, 81, 77, 71, 74, 79, 74]
        for k in range(int(T / (beat / 2)) + 1):
            t = k * beat / 2
            ch = prog[(k // 8) % 4]
            if k % 2 == 1:                                   # offbeat skank
                for c in ch:
                    put(t, ks(hz(c + 12), .16, .8, .98), .08)
            else:
                put(t, tone('sin', ch[0] - 24 + (7 if (k // 2) % 2 else 0), beat * .8, 4), .24)
                if (k // 2) % 2 == 0:
                    kick(t, .42)
                else:
                    snare(t, .22)
            hat(t, .05, .03)
            if k % 2 == 0 and k % 8 != 6:
                d = beat * .7
                x = ts(d)
                f = hz(horn[k % 16])
                v = osc('saw', f, d) * (.8 + .2 * np.sin(2 * np.pi * 6 * x))
                put(t, np.convolve(v, np.ones(4) / 4, 'same') * env(len(x), .02, .05), .075)

    elif style == 'disco':
        beat = 60 / 124
        prog = [(57, 60, 64), (62, 65, 69), (55, 59, 62), (60, 64, 67)]   # A minor, D minor, G, C
        mel = [81, 79, 76, 79, 77, 76, 74, 72, 76, 74, 71, 74, 79, 76, 72, 76]
        steps = int(T / (beat / 4)) + 1
        for k in range(steps):
            t = k * beat / 4
            ch = prog[(k // 16) % 4]
            q = k % 4
            if q == 0:
                kick(t, .5)
            if q == 2:
                snare(t, .22)
            if q == 2:
                hat(t, .09, .09)                       # open hat on the offbeat
            else:
                hat(t, .04, .025)
            if q in (1, 3):
                put(t, tone('saw', ch[0] - 12, beat * .4, 8), .18)   # octave-jump bass
            elif q == 0:
                put(t, tone('saw', ch[0] - 24, beat * .4, 8), .18)
            if q == 2:
                for c in ch:
                    put(t, tone('square', c + 12, .12, 12), .035)
            if k % 2 == 0 and k % 8 != 6:
                put(t, tone('tri', mel[(k // 2) % 16] , beat * .8, 5), .09)
    elif style == 'march':
        beat = 60 / 116
        prog = [(58, 62, 65), (63, 67, 70), (58, 62, 65), (53, 58, 62)]   # Bb
        mel = [70, 74, 77, 74, 70, 65, 70, 74, 75, 74, 72, 70, 69, 70, 72, 65]
        for k in range(int(T / (beat / 2)) + 1):
            t = k * beat / 2
            ch = prog[(k // 8) % 4]
            if k % 2 == 0:
                put(t, tone('sin', ch[0] - 24 + (7 if (k // 4) % 2 else 0), beat * .7, 5), .26)
                kick(t, .4)
            else:
                for c in ch:
                    put(t, tone('tri', c, .18, 12), .06)
                snare(t, .18)
                snare(t + beat * .25, .08)
            if k % 8 != 7:
                d = beat * .85
                x = ts(d)
                f = hz(mel[k % 16])
                v = osc('saw', f, d) * .6 + osc('square', f, d) * .3
                put(t, np.convolve(v, np.ones(5) / 5, 'same') * env(len(x), .015, .06), .07)
    elif style == 'bossa':
        beat = 60 / 128
        prog = [(60, 64, 67, 71), (57, 60, 64, 67), (62, 65, 69, 72), (55, 59, 62, 65)]   # Cmaj7 Am7 Dm7 G7
        mel = [76, 74, 72, 71, 72, 76, 79, 76, 74, 72, 69, 72, 71, 67, 71, 74]
        steps = int(T / (beat / 4)) + 1
        for k in range(steps):
            t = k * beat / 4
            ch = prog[(k // 16) % 4]
            s16 = k % 16
            if s16 in (0, 6, 8, 14):
                put(t, tone('sin', ch[0] - 24, beat * .8, 4), .24)
            if s16 in (4, 12):
                put(t, tone('sin', ch[0] - 17, beat * .6, 5), .16)
            if s16 in (0, 3, 6, 10, 12):
                for i, c in enumerate(ch[1:]):
                    put(t + i * .008, ks(hz(c), .5, .6, .994), .06)
            hat(t, .03 if s16 % 2 else .05, .025)
            if s16 in (2, 7, 11):
                snare(t, .06)
            if k % 2 == 0 and s16 not in (6, 14):
                put(t, ks(hz(mel[(k // 2) % 16]), .4, .5, .993), .10)
    elif style == 'ragtime':
        beat = 60 / 144
        prog = [(60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)]
        mel = [72, 76, 79, 81, 79, 76, 74, 77, 76, 74, 71, 74, 72, 67, 71, 72]
        for k in range(int(T / (beat / 2)) + 1):
            t = k * beat / 2
            ch = prog[(k // 8) % 4]
            if k % 2 == 0:
                put(t, tone('tri', ch[0] - 24, beat * .6, 6), .24)          # oom
            else:
                for c in ch:
                    put(t, tone('tri', c, .22, 10), .06)                    # pah
            if k % 4 == 1:
                put(t + beat * .25, tone('tri', mel[(k + 3) % 16] + 12, .15, 12), .04)
            d = beat * (.45 if k % 2 else .9)
            x = ts(d)
            f = hz(mel[k % 16])
            v = (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 7)
            put(t, v * env(len(x)), .12)
    elif style == 'calypso':
        beat = 60 / 120
        prog = [(62, 66, 69), (55, 59, 62), (57, 61, 64), (62, 66, 69)]   # D, G, A
        mel = [78, 76, 74, 73, 74, 76, 78, 81, 79, 78, 76, 74, 73, 69, 73, 74]
        steps = int(T / (beat / 4)) + 1
        for k in range(steps):
            t = k * beat / 4
            ch = prog[(k // 16) % 4]
            s16 = k % 16
            if s16 in (0, 3, 6, 8, 11, 14):
                put(t, tone('sin', ch[0] - 24 + (0 if s16 % 8 < 4 else 7), beat * .5, 5), .22)
            if s16 in (3, 6, 11, 14):
                for c in ch:
                    put(t, ks(hz(c + 12), .2, .85, .986), .06)
            if s16 in (0, 8):
                kick(t, .35)
            if s16 in (4, 12):
                snare(t, .14)
            if s16 % 2 == 1:
                x = ts(.12)
                put(t, np.sin(2 * np.pi * 1800 * x) * np.exp(-x * 40), .05)   # steel-pan ping
            if s16 % 2 == 0 and s16 not in (6, 14):
                d = beat * .45
                x = ts(d)
                f = hz(mel[(k // 2) % 16])
                v = (np.sin(2 * np.pi * f * x) + .5 * np.sin(6 * np.pi * f * x)) * np.exp(-x * 8)
                put(t, v * env(len(x)), .09)
    elif style == 'electro':
        beat = 60 / 128
        prog = [(53, 56, 60), (49, 53, 56), (56, 60, 63), (51, 55, 58)]   # F minor
        mel = [77, 80, 84, 80, 77, 75, 77, 72, 73, 77, 80, 77, 75, 72, 75, 77]
        steps = int(T / (beat / 4)) + 1
        for k in range(steps):
            t = k * beat / 4
            ch = prog[(k // 16) % 4]
            s16 = k % 16
            if s16 % 4 == 0:
                kick(t, .55)
            if s16 in (4, 12):
                snare(t, .3)
            hat(t, .07 if s16 % 2 else .03, .02)
            if s16 % 2 == 1:
                put(t, tone('square', ch[0] - 24 + (12 if s16 % 4 == 3 else 0), beat * .35, 6), .16)
            if s16 in (2, 6, 10, 14) or s16 == 7:
                d = beat * .4
                x = ts(d)
                f = hz(mel[(k // 2) % 16])
                v = osc('saw', f, d) + .5 * osc('saw', f * 1.01, d)
                put(t, np.convolve(v, np.ones(2) / 2, 'same') * np.exp(-x * 9) * env(len(x)), .06)
    else:
        raise ValueError(f'unknown music style: {style}')
    y = y[:int(T * SR)]
    y = np.tanh(y * 1.2)
    y *= .9 / max(1e-9, np.abs(y).max())
    return y


if __name__ == '__main__':
    import sys
    import wave
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    out.mkdir(parents=True, exist_ok=True)
    for s in STYLES:
        a = render(s, 12)
        with wave.open(str(out / f'{s}.wav'), 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((a * 32767).astype('<i2').tobytes())
        print(s, 'ok')
