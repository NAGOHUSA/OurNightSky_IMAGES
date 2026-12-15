#!/usr/bin/env python3
"""Space News with Greg & Sam: checks today's stories, prepares the pictures and writes news/news.js.
usage: python3 news/make_news.py news/today.json     (needs: pip install pillow)
The stream reloads news.js by itself every 5 minutes, so no page build or version bump is needed. Just commit and push news/.
If a check fails nothing is changed, and the segment hides itself once news.js is more than 48 hours old."""
import datetime as dt
import io
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request
import zoneinfo

from PIL import Image, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
W, H = 1056, 594
SOURCES = {'nasa.gov': 'NASA', 'esa.int': 'ESA', 'esahubble.org': 'ESA/Hubble', 'esawebb.org': 'ESA/Webb', 'noaa.gov': 'NOAA', 'usgs.gov': 'USGS',
           'noirlab.edu': 'NOIRLab', 'eso.org': 'ESO', 'nsf.gov': 'NSF', 'stsci.edu': 'STScI', 'jhuapl.edu': 'Johns Hopkins APL', 'si.edu': 'Smithsonian'}
LIMITS = {'headline': 58, 'text': 165, 'sam': 90, 'credit': 70}
MAX_AGE, MAX_RUNS = 14, 3       # story no older than 14 days; on air for at most 3 days


def host(u, names):
    h = urllib.parse.urlparse(u).hostname or ''
    return next((n for n in names if h == n or h.endswith('.' + n)), None) if u.startswith('https://') else None


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40).read(40_000_000)


def picture(raw):
    """Fit to the frame without ever stretching: crop a little if it is nearly the right shape, else show it whole on a blurred copy."""
    im = Image.open(io.BytesIO(raw)).convert('RGB')
    if min(im.size) < 450:
        raise ValueError(f'picture is too small {im.size}')
    k = max(W / im.width, H / im.height)
    big = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (big.width - W) // 2, (big.height - H) // 2
    cover = big.crop((x, y, x + W, y + H))
    if 1.4 <= im.width / im.height <= 2.2:
        return cover
    bg = cover.filter(ImageFilter.GaussianBlur(34)).point(lambda v: int(v * .5))
    im.thumbnail((W, H), Image.LANCZOS)
    bg.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    return bg


def main():
    d = json.loads(pathlib.Path(sys.argv[1]).read_text())
    now = dt.datetime.now(zoneinfo.ZoneInfo('America/New_York'))
    today = now.date()
    hist = HERE / 'history.tsv'
    runs = {}
    for line in hist.read_text().splitlines() if hist.exists() else []:
        day, url = line.split('\t')[:2]
        if day != str(today):
            runs.setdefault(url, set()).add(day)
    cf = json.loads((HERE.parent / 'chatfilter.json').read_text())
    bad = re.compile(r'\b(' + '|'.join(map(re.escape, cf['exact'])) + r')\b', re.I)
    err, out, pics = [], [], []
    if len(d['stories']) != 3:
        err.append('need exactly 3 stories')
    for n, s in enumerate(d['stories'], 1):
        def no(m): err.append(f'story {n}: {m}')
        for k, m in LIMITS.items():
            t = s.get(k, '').strip()
            if not t or len(t) > m:
                no(f'{k} must be 1 to {m} characters (now {len(t)})')
            if re.search('[–—<>]', t):
                no(f'{k}: no dashes of the long kind and no < or >')
            if bad.search(t):
                no(f'{k}: blocked word')
        src = host(s.get('url', ''), SOURCES)
        if not src:
            no('url must be an https page on ' + ', '.join(SOURCES))
        elif len(runs.get(s['url'], ())) >= MAX_RUNS:
            no(f'already on air for {MAX_RUNS} days; pick another')
        age = (today - dt.date.fromisoformat(s['released'])).days
        if not 0 <= age <= MAX_AGE:
            no(f'released {age} days ago; must be 0 to {MAX_AGE}')
        # Pictures: NASA only (not copyrighted in the US), and the credit line must say so
        if not host(s.get('image', ''), ['nasa.gov']):
            no('image must come from an https nasa.gov address')
        if 'NASA' not in s.get('credit', '') or re.search('©|copyright', s.get('credit', ''), re.I):
            no('credit must name NASA and not be a private copyright')
        if err:
            continue
        try:
            get(s['url'])
            pics.append((f'{today}-{n}.jpg', picture(get(s['image']))))
        except Exception as e:
            no(f'could not load: {e}')
            continue
        r = dt.date.fromisoformat(s['released'])
        out.append({k: s[k].strip() for k in ('headline', 'text', 'sam', 'credit', 'url')} |
                   {'src': SOURCES[src], 'released': f'{r:%b} {r.day}', 'img': f'news/{pics[-1][0]}'})
    if err:
        sys.exit('NOT published, nothing changed:\n- ' + '\n- '.join(err))
    for f, im in pics:
        q = 84
        while True:
            b = io.BytesIO()
            im.save(b, 'JPEG', quality=q, progressive=True)
            if b.tell() < 130_000 or q < 50:
                break
            q -= 6
        (HERE / f).write_bytes(b.getvalue())
    js = {'updated': int(now.timestamp() * 1000), 'day': f'{now:%A}, {now:%B} {now.day}', 'stories': out}
    (HERE / 'news.js').write_text('window.ONS_NEWS=' + json.dumps(js, ensure_ascii=False) + ';\n')
    keep = {f for f, _ in pics}
    for f in HERE.glob('20*.jpg'):
        # yesterday's pictures stay one more day: the stream may still be showing them
        if f.name not in keep and f.name[:10] < str(today - dt.timedelta(days=1)):
            f.unlink()
    old = [x for x in (hist.read_text().splitlines() if hist.exists() else []) if not x.startswith(str(today))]
    hist.write_text('\n'.join((old + [f"{today}\t{s['url']}\t{s['headline']}" for s in out])[-180:]) + '\n')
    print('published', js['day'], *(f"- {s['headline']} ({s['src']}, {s['released']})" for s in out), sep='\n')


main()
