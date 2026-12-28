#!/usr/bin/env python3
"""Pictures for finished broadcasts (Greg, 2026-12-28: every replay said LIVE NOW and looked the same).
Writes thumbs/replay/<part>-<n>.jpg, eight each for evening, overnight and daytime, each with a different photo of Greg's own.
server/ons-live.py picks one per replay, writes the date beside the REPLAY badge (from x 330, y 30 to 108) and uploads it.
usage: python3 thumbs/make_replay.py [evening-0 ...]     Bottom right stays empty for YouTube's time stamp. Never the word LIVE."""
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import make_bold as M
OUT = M.R / 'thumbs' / 'replay'
WORDS = {'evening': ('EVENING', 'SKY WATCH', '#ffd400'), 'overnight': ('OVERNIGHT', 'METEOR CAM', '#5ff5ff'), 'daytime': ('DAYTIME', 'SKY + EARTH', '#7dff6b')}
# photo in gallery/seestar, how far down its subject is (%), width in px, left edge in px
P = {'evening': [('img-2040', 44, 1000, 330), ('moon-2025-11-04', 50, 860, 480), ('m45-tuned', 32, 1000, 330), ('img-2039', 42, 1000, 330), ('m42-stack', 48, 1000, 300), ('img-5093', 62, 900, 420), ('m33', 45, 1000, 330), ('ic5070', 40, 1000, 330)],
     'overnight': [('img-2278', 62, 900, 420), ('ngc7380', 45, 1000, 330), ('moon-2026-02-27', 50, 1150, 330), ('img-1692', 48, 900, 400), ('a33c66e3', 48, 900, 330), ('ngc1499', 42, 1000, 330), ('c31', 45, 1000, 330), ('img-3676', 45, 900, 390)],
     'daytime': [('img-4042', 55, 1100, 280), ('sun-2026-02-06', 52, 1100, 330), ('3i-atlas', 55, 900, 420), ('ngc7000', 40, 1000, 330), ('img-5071', 45, 1150, 230), ('moon-2025-12-27', 50, 1250, 270), ('mosaic-unknown', 45, 1000, 330), ('ic5146', 34, 900, 400)]}


def page(part, n):
    f, y, w, left = P[part][n]
    a, b, c = WORDS[part]
    mask = 'linear-gradient(90deg,transparent,#000 30%)'
    return (f'<div style="position:absolute;left:{left}px;top:0;width:{w}px;height:720px;background:url(\'{M.f("gallery/seestar/" + f + ".jpg")}\') center {y}%/{w}px auto no-repeat;'
            f'-webkit-mask-image:{mask};mask-image:{mask};filter:brightness(1.25) contrast(1.1) saturate(1.35)"></div>'
            '<div style="position:absolute;inset:0;background:linear-gradient(90deg,#050814f2 18%,#05081466 52%,transparent 72%)"></div>'
            + M.art('greg', 'left:690px;bottom:-60px;width:225px', 0, '') + M.art('sam', 'left:900px;bottom:-14px;width:150px', 0, '')
            + '<div class="pill" style="background:#fff;color:#0b1230">REPLAY</div>' + M.NAME('left:48px;bottom:32px;width:300px')
            + M.T(a, b, 'left:44px;top:200px', c, (230, 230)))


async def main():
    want = sys.argv[1:] or [f'{p}-{n}' for p in P for n in range(len(P[p]))]
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); g = await b.new_page(viewport={'width': 1280, 'height': 720})
        for name in want:
            part, n = name.rsplit('-', 1)
            await g.set_content(f'<meta charset=utf-8><style>{M.CSS}</style>{page(part, int(n))}', wait_until='networkidle'); await g.evaluate('document.fonts.ready')
            await g.evaluate("()=>{for(const e of document.querySelectorAll('#t b')){e.style.width='max-content';let s=parseFloat(e.style.fontSize);while(e.offsetWidth>620&&s>70){s-=3;e.style.fontSize=s+'px'}}}")
            await g.wait_for_timeout(200); await g.screenshot(path=str(OUT / f'{name}.jpg'), type='jpeg', quality=84)
        await b.close()
    print(len(want), 'pictures')


if __name__ == '__main__':
    asyncio.run(main())
