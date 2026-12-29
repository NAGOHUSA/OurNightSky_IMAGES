#!/usr/bin/env python3
"""Bold live-stream thumbnails (Greg, 2026-12-22: the old ones looked stale). One big idea each: huge two-line text,
one of Greg's own photos filling the frame, big reacting Greg and/or Sam. usage: python3 thumbs/make_bold.py [name ...] --out DIR
Keep the bottom-right corner empty (YouTube's time stamp). Never put LIVE on a finished replay. Specs are in S below; every stream gets a different photo, color and pose."""
import asyncio, base64, datetime, pathlib, re, sys, urllib.parse
from playwright.async_api import async_playwright
R = pathlib.Path(__file__).resolve().parent.parent
GB = 'https://raw.githubusercontent.com/NAGOHUSA/OurNightSky_IMAGES/main/images/'
n = lambda i: GB + urllib.parse.quote(f'night-sky- ({i}).jpg')
f = lambda p: 'data:image/jpeg;base64,' + base64.b64encode((R/p).read_bytes()).decode()
img = lambda u, css: f'<div class="ph" style="background-image:url(\'{u}\');{css}"></div>'
_k = [0]
def art(name, css, shock=1, hat='', cls=''):
    _k[0] += 1; k = f'k{_k[0]}_'; t = (R/'chars'/f'{name}.svg').read_text()
    if shock and name == 'sam':
        t = t.replace('<g class="sam-eyes">', '<g class="sam-eyes" transform="translate(200 172) scale(1.2) translate(-200 -174)">')
        t = re.sub(r'<path class="sam-tongue"[^>]*/>', '<ellipse cx="200" cy="256" rx="17" ry="19" fill="#6b1c2f" stroke="#2a2d35" stroke-width="3"/><path d="M188 264 q12 -10 24 0 q-2 11 -12 11 t-12 -11Z" fill="#ff8fa3"/>', t)
        t = t.replace('M140 145 q14-10 30 -2', 'M134 130 q16-14 34 -5').replace('M230 143 q16-8 30 2', 'M232 125 q18-9 34 5')
    if shock and name == 'greg':
        t = t.replace('<g class="g-eyes">', '<ellipse cx="220" cy="262" rx="25" ry="24" fill="#5a1c24" stroke="#1c110b" stroke-width="4"/><path d="M203 274 q17 -12 34 0 q-6 11 -17 11 t-17 -11Z" fill="#e8798a"/><path d="M203 248 q17 -8 34 0 l-2 6 h-30Z" fill="#fff"/><g class="g-eyes" transform="translate(220 172) scale(1.22) translate(-220 -173)">')
    t = re.sub(r'id="([^"]+)"', lambda m: f'id="{k}{m[1]}"', t); t = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{k}{m[1]})', t)
    return f'<div class="ch {hat} {cls}" style="{css}">{t}</div>'
def sleigh(css):
    s = (R/'index.src.html').read_text(); i = s.index('<div id="stSleigh">'); j = s.index('</svg>', s.index('class="rf"', i)) if 'class="rf"' in s[i:i+20000] else s.index('</svg>', i)
    h = s[i:j+6] + '</div></div>'; h = re.sub(r'<div class="sm"[^>]*>.*?</div>', '', h, flags=re.S)
    return f'<div class="sl" style="{css}">{h}<div class="sm">{art("sam", "position:static;width:100%", 0, "xmas", "no")}</div></div>'
def tile(u, lab): return f'<div class="tl" style="background-image:url(\'{u}\')"><b>{lab}</b></div>'
def WATCH(): return '<div style="position:absolute;left:0;right:0;bottom:0;height:178px;background:linear-gradient(0deg,#050814 70%,#05081400)"></div><div class="row" style="left:30px;bottom:18px;gap:12px">' + ''.join(tile(f('thumbs/earth/'+u+'.jpg'), l).replace('class="tl" style="', 'class="tl" style="width:234px;height:156px;') for u, l in (('meteor', 'METEORS'), ('volcano', 'VOLCANOES'), ('storm', 'STORMS'), ('quake', 'QUAKES'), ('sun', 'THE SUN'))) + '</div>'
def tiles():
    import subprocess
    sys.argv = sys.argv[:1]; src = (R/'thumbs/make_thumb.py').read_text(); ns = {'__file__': str(R/'thumbs/make_thumb.py')}
    a = src.index('W = \'https'); b = src.index('WALLP ='); exec('import pathlib,base64\n' + src[a:b], ns); return [(l, d) for l, d, *_ in ns['wall']()]
NAME = lambda css: f'<img class="nm" src="data:image/png;base64,{base64.b64encode((R/"brand/name.png").read_bytes()).decode()}" style="position:absolute;filter:drop-shadow(0 0 5px #050814) drop-shadow(0 3px 4px #050814);{css}">'   # the channel's name in brush lettering (Greg, 2026-12-28)
T = lambda a, b, css='', c='#ffd400', s=(230, 230): f'<div id="t" style="{css}"><b style="font-size:{s[0]}px">{a}</b><b style="font-size:{s[1]}px;color:{c}">{b}</b></div>'
S = {
 'supermoon-live': lambda: img(n(28), 'filter:brightness(.4) saturate(1.3)') + '<div class="gl" style="left:520px;top:-150px;width:1000px;height:1000px;background:radial-gradient(circle,#ffdf9acc 48%,#ffb84055 58%,transparent 70%)"></div>' + f'<div class="moon" style="left:640px;top:-40px;width:760px;height:760px;background-image:url(\'{f("gallery/seestar/moon-2025-11-04.jpg")}\')"></div>' + art('sam', 'left:745px;bottom:-95px;width:390px', 1, 'xmas') + '<div class="pill">LIVE NOW</div>' + T('SUPER', 'MOON', 'left:44px;top:112px', s=(205, 235)) + '<div class="row">' + ''.join(tile(d, l) for l, d in [x for x in tiles() if x[0] in ('METEOR CAM', 'VOLCANO', 'HEAT CAM', 'THE SUN')][:3]) + '</div>',
 'did-you-see-it': lambda: img(n(20), 'left:-60px;top:-770px;width:1400px;height:1750px;transform:rotate(-64deg) scale(1.3);filter:brightness(1.6) contrast(1.4) saturate(1.5)') + '<div class="sh"></div>' + art('greg', 'right:215px;bottom:-60px;width:430px', 1, 'xmas') + art('sam', 'right:-15px;bottom:-20px;width:275px', 1, 'xmas') + T('DID YOU', 'SEE IT?', 'left:44px;bottom:36px', '#5ff5ff', (190, 215)),
 'wish-fast': lambda: img(n(20), 'left:0;top:-420px;width:1280px;height:1600px;filter:brightness(1.55) contrast(1.3) saturate(1.7) hue-rotate(-35deg)') + art('sam', 'right:60px;bottom:-190px;width:560px;transform:rotate(-7deg)', 1, 'xmas') + T('WISH', 'FAST!', 'left:44px;top:120px', '#ffd400', (270, 270)),
 'wheres-samta': lambda: img(n(18), 'filter:brightness(.5) saturate(1.5)') + '<div class="gl" style="left:560px;top:-190px;width:900px;height:900px;background:radial-gradient(circle,#fff6d8cc 45%,#ffd98066 57%,transparent 70%)"></div>' + f'<div class="moon" style="left:650px;top:-60px;width:660px;height:660px;background-image:url(\'{f("gallery/seestar/moon-2025-11-04.jpg")}\');filter:sepia(.45) brightness(1.35)"></div>' + sleigh('left:800px;top:175px;transform:rotate(6deg) scale(2.3)') + art('greg', 'left:500px;bottom:-170px;width:400px', 1, 'xmas') + T('WHERE’S', 'SAM-TA?', 'left:40px;top:60px', '#ff4b4b', (165, 178)),
 'silent-night': lambda: img(n(38), 'left:0;top:-122px;width:1280px;height:844px;filter:brightness(1.55) contrast(1.15) saturate(1.5)') + '<div class="gl" style="left:420px;top:-130px;width:460px;height:460px;background:radial-gradient(circle,#fff9 0,#ffe9a855 25%,transparent 65%)"></div>' + T('SILENT', 'NIGHT', 'left:44px;top:50px', '#ffd400', (215, 240)) + art('sam', 'right:60px;bottom:-70px;width:350px', 0, ''),
 'chase-that-comet': lambda: img(n(35), 'left:-90px;top:-150px;width:1400px;height:931px;transform:scaleX(-1);filter:brightness(1.5) contrast(1.3) saturate(1.9)') + '<div class="fl"></div>' + art('sam', 'right:70px;bottom:20px;width:350px;transform:rotate(-16deg)', 1, '') + '<div class="he"></div>' + T('CHASE', 'THAT COMET!', 'left:44px;top:30px', '#7dff6b', (215, 150)),
 'look-up': lambda: img(f('gallery/instagram/BuFER0sBj_R.jpg'), 'left:0;top:-540px;width:1280px;height:1280px;filter:brightness(1.25) contrast(1.2) saturate(1.8)') + T('LOOK', 'UP!', 'left:44px;top:40px', '#ffd400', (270, 300)),
 'this-is-real': lambda: img(n(29), 'left:0;top:-330px;width:1280px;height:1280px;filter:brightness(1.35) contrast(1.15) saturate(1.45)') + art('greg', 'right:190px;bottom:-110px;width:430px', 1, '') + art('sam', 'right:-20px;bottom:-30px;width:260px', 1, '') + T('THIS IS', 'REAL?!', 'left:44px;bottom:36px', '#ff6bd6', (190, 240)),
 'earth-watch': lambda: img(n(29), 'left:-40px;top:-300px;width:1360px;height:1360px;filter:brightness(1.45) contrast(1.15) saturate(1.5)') + '<div style="position:absolute;inset:0;background:linear-gradient(90deg,#050814b0,transparent 60%)"></div><div class="gl" style="left:700px;top:-95px;width:640px;height:640px;background:radial-gradient(circle,#ffe9b0cc 50%,#ffc85a55 60%,transparent 71%)"></div>' + f'<div class="moon" style="left:775px;top:-20px;width:490px;height:490px;background-image:url(\'{f(FULL)}\');filter:brightness(1.15) sepia(.25)"></div>' + art('greg', 'left:720px;bottom:135px;width:360px', 1, '') + art('sam', 'left:1030px;bottom:150px;width:235px', 1, '') + '<div class="pill">LIVE 24/7</div>' + T('NIGHT SKY', '+ EARTH!', 'left:44px;top:112px', '#ffd400', (176, 196)) + WATCH(),
}
CSS = '''@font-face{font-family:A;src:url(data:font/ttf;base64,%s)}*{box-sizing:border-box;margin:0}body{width:1280px;height:720px;overflow:hidden;background:#050814;position:relative;font-family:A}
.ph{position:absolute;inset:0;background-size:cover;background-position:center}.gl,.moon,.ch,.sl,.sh,.fl,.he{position:absolute}.gl{border-radius:50%%}.moon{border-radius:50%%;background-size:109%%;background-position:center}
.sh{inset:0;background:linear-gradient(0deg,#050814cc,transparent 60%%)}
#t{position:absolute;color:#fff;text-transform:uppercase}#t b{display:block;font-weight:400;line-height:1.06;letter-spacing:1px;-webkit-text-stroke:22px #060814;paint-order:stroke fill;filter:drop-shadow(0 10px 0 #0009);white-space:nowrap}#t b+b{margin-top:-6px}
.ch svg{width:100%%;height:auto;display:block;overflow:visible}.ch{filter:drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 5px 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(0 12px 22px #000b)}.ch.no{filter:none}
.ch .xhat,.ch .shat{display:none}.ch.xmas .xhat{display:inline}.ch.hat-ny .shat-ny{display:inline}.ch.hat-val .shat-val{display:inline}.ch.hat-pat .shat-pat{display:inline}.ch.hat-jul4 .shat-jul4{display:inline}.ch.hat-fall .shat-fall{display:inline}.ch.hat-thx .shat-thx{display:inline}.ch.hat-easter .shat-easter{display:inline}.ch.hat-bday .shat-bday{display:inline}.ch .g-scope{display:none}
.pill{position:absolute;left:48px;top:30px;background:#f00;color:#fff;font-size:52px;line-height:1;padding:12px 24px 14px;border-radius:14px;letter-spacing:2px}
.row{position:absolute;left:44px;bottom:24px;display:flex;gap:14px}.tl{width:208px;height:134px;border:5px solid #fff;border-radius:16px;background:#000 center/cover;position:relative;overflow:hidden}.tl b{position:absolute;left:0;bottom:0;background:#060814e0;color:#fff;font-weight:400;font-size:27px;line-height:1;padding:5px 12px 7px;border-radius:0 12px 0 0}
.sl{width:240px;height:96px;filter:drop-shadow(0 2px 3px #0008)}.sl #stSleigh{position:absolute;inset:0}.sl .rig{position:absolute;inset:0}.sl svg.rb,.sl svg.rf{position:absolute;left:0;top:0;width:240px;height:96px;overflow:visible}.sl .sm{position:absolute;left:162px;top:-14px;width:50px}
.fl{right:20px;bottom:0;width:0;height:0}.he{right:92px;bottom:170px;width:310px;height:310px;border-radius:50%%;border:12px solid #e9f2ff;background:radial-gradient(circle at 28%% 24%%,#ffffff99 0,#bfe0ff22 30%%,#bfe0ff10 70%%);box-shadow:0 0 0 5px #060814,inset 0 0 0 4px #0608}
''' % base64.b64encode(pathlib.Path('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf').read_bytes()).decode()
async def main():
    a = sys.argv[1:]; out = pathlib.Path(a[a.index('--out')+1] if '--out' in a else 'thumbs/live'); want = [x for x in a if x in S] or list(S)
    async with async_playwright() as p:
        b = await p.chromium.launch(); g = await b.new_page(viewport={'width': 1280, 'height': 720})
        for w in want:
            await g.set_content(f'<meta charset=utf-8><style>{CSS}</style>{S[w]()}', wait_until='networkidle'); await g.evaluate('document.fonts.ready'); await g.wait_for_timeout(300)
            await g.screenshot(path=str(out/f'{w}.jpg'), type='jpeg', quality=90); print(w)
        await b.close()

# --- any sky event: make_thumb.py uses this for every --kicker "LIVE ..." (Greg, 2026-12-22: daily refresh in the bold look) ---
def moon_age(d): return ((d - datetime.date(2000, 1, 6)).days + .4) % 29.530588   # days since new Moon, good to about half a day
FULL = 'gallery/seestar/moon-2025-11-04.jpg'
def moon_bg(d):
    a = moon_age(d); u, z = (FULL, 1) if 12.3 <= a <= 17.3 else ('gallery/seestar/moon-2026-02-27.jpg', 0) if 9.5 <= a < 12.3 else ('gallery/seestar/moon-2025-12-27.jpg', 0) if 6 <= a < 9.5 else ('gallery/seestar/moon-2026-04-14.jpg', 0) if a >= 24.5 else ('', 0)
    if not u: return img(n(23), 'filter:contrast(1.25) brightness(1.1)')
    sky = img(n(28), 'filter:brightness(.4) saturate(1.3)')
    if z: return sky + '<div class="gl" style="left:520px;top:-150px;width:1000px;height:1000px;background:radial-gradient(circle,#ffdf9acc 48%,#ffb84055 58%,transparent 70%)"></div>' + f'<div class="moon" style="left:640px;top:-40px;width:760px;height:760px;background-image:url(\'{f(u)}\')"></div>'
    return sky + f'<div style="position:absolute;left:520px;top:-300px;width:900px;height:1600px;background:url(\'{f(u)}\') center/cover;mix-blend-mode:screen;transform:translateY(-160px);filter:brightness(1.3)"></div>'
POOL = {  # photo number on the main branch, css that puts the subject on the right, clear of the words
 'meteor': [(20, 'left:0;top:-420px;width:1280px;height:1600px;filter:brightness(1.55) contrast(1.3) saturate(1.7) hue-rotate(-35deg)'), (20, 'left:0;top:-300px;width:1280px;height:1600px;filter:brightness(1.6) contrast(1.35) saturate(1.5)')],
 'comet': [(35, 'left:-375px;top:-411px;width:1700px;height:1131px;filter:brightness(1.5) contrast(1.3) saturate(1.9)'), (43, 'filter:brightness(1.5) contrast(1.3) saturate(1.5)'), (1, 'top:-330px;height:1280px;filter:brightness(1.4) contrast(1.2) saturate(1.6)')],
 'planets': [(37, 'left:0;top:-60px;width:1600px;height:1067px;filter:brightness(1.5) saturate(1.5)'), (38, 'left:0;top:-122px;width:1500px;height:989px;filter:brightness(1.55) contrast(1.15) saturate(1.5)')],
 'christmas': [(38, 'left:0;top:-122px;width:1280px;height:844px;filter:brightness(1.55) contrast(1.15) saturate(1.5)')],
 'stars': [(28, 'top:-280px;height:1280px;filter:brightness(1.15) contrast(1.15) saturate(1.5)'), (18, 'filter:brightness(1.25) contrast(1.15) saturate(1.5)'), (29, 'top:-330px;height:1280px;filter:brightness(1.35) contrast(1.15) saturate(1.45)')],
 'nebula': [(29, 'top:-330px;height:1280px;filter:brightness(1.35) contrast(1.15) saturate(1.45)'), (31, 'filter:brightness(1.25) contrast(1.15) saturate(1.4)'), (44, 'left:100px;filter:brightness(1.4) contrast(1.2) saturate(1.4)')],
 'galaxy': [(22, 'left:200px;top:-300px;width:1280px;height:1280px;filter:brightness(1.3) contrast(1.2) saturate(1.4)')],
 'eclipse': [(26, 'left:200px;filter:contrast(1.1)'), (33, 'left:150px;filter:saturate(1.3)')],
 'blood-moon': [(39, 'left:250px;top:-280px;width:1280px;height:1280px;filter:brightness(1.3) saturate(1.3)'), (40, 'left:200px;top:-300px;width:1280px;height:1280px;filter:brightness(1.2) saturate(1.3)')]}
COL = ['#ffd400', '#5ff5ff', '#7dff6b', '#ff8af0', '#ffb02e']
# The Greg & Sam profile bubble (chars/cam.svg) in a different pose, ring color and place each day (Greg, 2026-12-29)
def bubble(pose, css, ring, cls=''):
    _k[0] += 1; k = f'k{_k[0]}_'; t = (R/'chars/cam.svg').read_text().replace('class="c-root"', f'class="c-root {pose} {cls}"', 1)
    t = re.sub(r'id="([^"]+)"', lambda m: f'id="{k}{m[1]}"', t); t = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{k}{m[1]})', t); t = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{k}{m[1]}"', t)
    return f'<div class="bub" style="{css};border-color:{ring}">{t}</div>'
BUBCSS = '.bub{position:absolute;width:260px;height:260px;border:9px solid;border-radius:50%;overflow:hidden;box-shadow:0 8px 26px #000c;background:#101a38}.bub svg{width:100%;height:100%;display:block}'
CLOSE = {'jupiter': ('gallery/instagram/yhy3nQBlqX.jpg', '48% 50%/660px'), 'saturn': ('gallery/instagram/4jt86Lhltx.jpg', '50% 52%/900px')}   # his own close-ups, shown in a ring beside the bright "star"
async def live(theme, t1, t2, kicker, out, bg='', hat='', xmas=False, day=None):
    """Greg, 2026-12-29 (after viewer feedback): one real picture, wide, not cut close; 2 to 5 words as a question; the bubble; no row of small tiles."""
    import html
    d = day or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5))).date(); k = d.toordinal()
    if bg: back = img(bg, 'filter:brightness(1.2) saturate(1.3)')
    elif theme == 'moon': back = moon_bg(d)
    else: o = POOL.get('planets' if theme in CLOSE else theme) or POOL['stars']; i, css = o[0 if theme in CLOSE else k % len(o)]; css = 'left:-60px;top:-110px;width:1360px;height:906px;transform:scaleY(-1);filter:brightness(1.4) saturate(1.5)' if theme in CLOSE else css; back = img(n(i), css)
    c = COL[k % 5]; low = k % 2 and theme not in CLOSE
    if theme in CLOSE: u, z = CLOSE[theme]; back += f'<div style="position:absolute;left:740px;top:120px;width:470px;height:470px;border-radius:50%;border:9px solid {c};background:#000 url(\'{f(u)}\') {z};box-shadow:0 0 50px #000;filter:brightness(1.12) saturate(1.3)"></div>'
    words = T(html.escape(t1), html.escape(t2), 'left:320px;bottom:36px' if low else 'left:44px;top:112px', c, (124, 124))
    bub = bubble(('wave', 'point', 'boop', 'moon')[k % 4], 'left:28px;bottom:24px', c, ('xmas ' if xmas else '') + (f'hat-{hat}' if hat else ''))
    shade = 'linear-gradient(0deg,#050814b0,transparent 50%)' if low else 'linear-gradient(90deg,#050814a0,transparent 55%)'
    body = back + f'<div style="position:absolute;inset:0;background:{shade}"></div>' + f'<div class="pill" style="font-size:44px;top:26px">{html.escape(kicker)}</div>' + words + bub
    async with async_playwright() as p:
        b = await p.chromium.launch(); g = await b.new_page(viewport={'width': 1280, 'height': 720})
        await g.set_content(f'<meta charset=utf-8><style>{CSS}{BUBCSS}</style>{body}', wait_until='networkidle'); await g.evaluate('document.fonts.ready')
        await g.evaluate("w=>{for(const e of document.querySelectorAll('#t b')){e.style.width='max-content';let s=parseFloat(e.style.fontSize);while(e.offsetWidth>w&&s>60){s-=3;e.style.fontSize=s+'px'}}}", 780 if low else 660)
        await g.wait_for_timeout(300); await g.screenshot(path=out, type='jpeg', quality=90); await b.close()
    print('ok live', theme or 'photo', out)
async def live_old(theme, t1, t2, kicker, out, bg='', hat='', xmas=False, day=None):
    import html
    d = day or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5))).date(); k = d.toordinal()
    if bg: back = img(bg, 'filter:brightness(1.2) saturate(1.3)')
    elif theme == 'moon': back = moon_bg(d)
    else: o = POOL.get(theme) or POOL['stars']; i, css = o[k % len(o)]; back = img(n(i), css)
    h = ('xmas ' if xmas else '') + (f'hat-{hat}' if hat else '')
    # Greg, 2026-12-27: Greg and Sam are always a pair, and the picture shows everything we watch
    who = art('greg', 'left:720px;bottom:135px;width:360px', 1, h) + art('sam', 'left:1030px;bottom:150px;width:235px', 1, h)
    row = WATCH()
    t1, t2 = html.escape(t1), html.escape(t2)
    body = back + '<div style="position:absolute;inset:0;background:linear-gradient(90deg,#050814a0,transparent 55%)"></div>' + who + f'<div class="pill">{html.escape(kicker)}</div>' + NAME('left:350px;top:34px;width:340px') + T(t1, t2, 'left:44px;top:112px', COL[k % 5], (205, 235)) + row
    async with async_playwright() as p:
        b = await p.chromium.launch(); g = await b.new_page(viewport={'width': 1280, 'height': 720})
        await g.set_content(f'<meta charset=utf-8><style>{CSS}</style>{body}', wait_until='networkidle'); await g.evaluate('document.fonts.ready')
        await g.evaluate("()=>{for(const e of document.querySelectorAll('#t b')){e.style.width='max-content';let s=parseFloat(e.style.fontSize);while(e.offsetWidth>650&&s>70){s-=4;e.style.fontSize=s+'px'}}const t=document.getElementById('t'),B=[...t.children];while(t.offsetHeight>405){for(const e of B)e.style.fontSize=parseFloat(e.style.fontSize)*.98+'px'}t.style.top=(112+Math.max(0,(415-t.offsetHeight)/2))+'px';const P=document.querySelector('.pill'),N=document.querySelector('.nm'),x=P.offsetLeft+P.offsetWidth+26;N.style.left=x+'px';N.style.width=Math.min(340,710-x)+'px'}")
        await g.wait_for_timeout(300); await g.screenshot(path=out, type='jpeg', quality=90); await b.close()
    print('ok bold', theme or 'photo', out)
if __name__ == '__main__': asyncio.run(main())
