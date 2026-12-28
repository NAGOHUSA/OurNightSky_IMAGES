#!/usr/bin/env python3
"""Podcast episode picture for Substack (Greg, 2026-12-28: an episode must never have the same picture as the article or video beside it).
usage: python3 thumbs/make_podcast.py --t1 "PLANET" --t2 "SOUNDS" --photo 37 --color "#7dff6b" --out cover.jpg
--photo: number of one of Greg's photos (main branch, images/night-sky- (N).jpg) or a file. Pick a photo and words the article does not use.
Substack's cards cut a 1280x720 picture to 3:2, so everything that matters stays between x 110 and 1170; link previews also trim about 45 px off the top and bottom."""
import argparse, asyncio, base64, html, math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import make_bold as M
from playwright.async_api import async_playwright
# the same teal headphones and mic Greg wears in the voiced videos (claude/talking-greg-avatar.md)
HEAD = '''<g stroke-linecap="round" stroke-linejoin="round"><path d="M126 176 C112 14 328 14 314 176" fill="none" stroke="#0b1230" stroke-width="23"/><path d="M126 176 C112 14 328 14 314 176" fill="none" stroke="#7fe3d0" stroke-width="14"/>
<rect x="104" y="156" width="40" height="78" rx="18" fill="#7fe3d0" stroke="#0b1230" stroke-width="5"/><rect x="296" y="156" width="40" height="78" rx="18" fill="#7fe3d0" stroke="#0b1230" stroke-width="5"/>
<path d="M318 228 C318 268 302 282 276 279" fill="none" stroke="#0b1230" stroke-width="12"/><path d="M318 228 C318 268 302 282 276 279" fill="none" stroke="#7fe3d0" stroke-width="6"/><rect x="252" y="268" width="32" height="20" rx="10" transform="rotate(8 268 278)" fill="#20242e" stroke="#c9f7ee" stroke-width="3"/></g>'''
SAMH = '''<g stroke-linecap="round"><path d="M92 176 C70 10 330 10 308 176" fill="none" stroke="#0b1230" stroke-width="25"/><path d="M92 176 C70 10 330 10 308 176" fill="none" stroke="#7fe3d0" stroke-width="15"/>
<rect x="68" y="150" width="46" height="88" rx="21" fill="#7fe3d0" stroke="#0b1230" stroke-width="6"/><rect x="286" y="150" width="46" height="88" rx="21" fill="#7fe3d0" stroke="#0b1230" stroke-width="6"/></g>'''


def who(name, css, extra):
    t = M.art(name, css, 0, ''); i = t.rindex('</svg>')
    t = t[:i] + extra + t[i:]
    if name == 'greg':   # his hand stays down (Greg, 2026-12-21): leave out the raised arm
        a, b = t.find('<!-- raised arm'), t.find('<!-- collar -->')
        if 0 < a < b: t = t[:a] + t[b:]
    return t


def page(a):
    bg = M.n(int(a.photo)) if a.photo.isdigit() else 'data:image/jpeg;base64,' + base64.b64encode(pathlib.Path(a.photo).read_bytes()).decode()
    r = random.Random(a.t1); bars = ''.join(f'<rect x="{x}" y="{360-h}" width="14" height="{2*h}" rx="7"/>' for x in range(8, 1280, 26) for h in [24 + 210 * abs(math.sin(x * .0061 + 1) * math.sin(x * .031)) * r.uniform(.45, 1)])
    return (M.img(bg, a.css) + '<div style="position:absolute;inset:0;background:linear-gradient(90deg,#050814b0,#05081433 60%,transparent)"></div>'
            + f'<svg style="position:absolute;inset:0" width="1280" height="720" fill="{a.color}" opacity=".3">{bars}</svg>'
            + who('greg', 'left:690px;bottom:-70px;width:400px', HEAD) + who('sam', 'left:985px;bottom:-40px;width:215px', SAMH)
            + '<div class="pill" style="left:118px;top:70px;background:#7fe3d0;color:#06231d">PODCAST</div>' + M.NAME('left:118px;bottom:62px;width:310px')
            + M.T(html.escape(a.t1), html.escape(a.t2), 'left:114px;top:166px', a.color, (205, 205)))


async def main(a):
    async with async_playwright() as p:
        b = await p.chromium.launch(); g = await b.new_page(viewport={'width': 1280, 'height': 720})
        await g.set_content(f'<meta charset=utf-8><style>{M.CSS}</style>{page(a)}', wait_until='networkidle'); await g.evaluate('document.fonts.ready')
        await g.evaluate("()=>{for(const e of document.querySelectorAll('#t b')){e.style.width='max-content';let s=parseFloat(e.style.fontSize);while(e.offsetWidth>560&&s>70){s-=3;e.style.fontSize=s+'px'}}}")
        await g.wait_for_timeout(300); await g.screenshot(path=a.out, type='jpeg', quality=90); await b.close()
    print('ok podcast', a.out)

if __name__ == '__main__':
    q = argparse.ArgumentParser()
    q.add_argument('--t1', required=True); q.add_argument('--t2', required=True); q.add_argument('--photo', required=True); q.add_argument('--color', default='#ffd400')
    q.add_argument('--css', default='filter:brightness(1.3) contrast(1.1) saturate(1.4)'); q.add_argument('--out', default='podcast.jpg')
    asyncio.run(main(q.parse_args()))
