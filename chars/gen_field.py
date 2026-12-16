#!/usr/bin/env python3
"""Writes chars/field.svg: Greg & Sam stargazing in an open field (hills, telescope, an active sky, Sam running around).
Self-contained SVG with CSS animations (transforms and opacity only, so it is light on the stream server).
Used by the stream's "Meet Greg & Sam" scene and by live.ournightsky.us. Run after changing greg.svg or sam.svg."""
import re, random, pathlib
D = pathlib.Path(__file__).resolve().parent
def inner(name, pre):
    t = (D / name).read_text()
    t = re.sub(r'id="([^"]+)"', lambda m: f'id="{pre}{m.group(1)}"', t)
    t = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{pre}{m.group(1)})', t)
    t = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{pre}{m.group(1)}"', t)
    return re.sub(r'<svg [^>]*viewBox="([^"]+)"[^>]*>', lambda m: f'<svg viewBox="{m.group(1)}" __POS__>', t, count=1)
def swap(t, old, new):
    assert t.count(old) == 1, 'greg.svg changed: ' + old[:50]
    return t.replace(old, new)
# greg.svg is waist-up. Out in the field he needs a whole body: the same head, waving arm and shirt, plus legs, boots and the other arm.
g = inner('greg.svg', 'fg')
i = g.index('<g class="g-scope">'); j = g.index('<!-- body / shirt -->')
scope, g = g[i:j], g[:i] + g[j:]
g = swap(g, 'viewBox="0 0 440 540" __POS__', 'viewBox="0 -40 440 860" x="136" y="206" width="202" height="395"')
body = '<path d="M96 540 C100 420 140 360 220 352 C300 360 340 420 344 540 Z" fill="url(#fgst)" stroke="#0e1118" stroke-width="3"/>'
g = swap(g, body, '''<g stroke="#15233d" stroke-width="3" stroke-linejoin="round">
 <path d="M132 540 C128 620 130 700 132 776 L206 776 C208 720 212 670 220 626 C228 670 232 720 234 776 L308 776 C310 700 312 620 308 540 Z" fill="#34548a"/></g>
<g fill="none" stroke="#27406b" stroke-width="3" stroke-linecap="round"><path d="M220 566 V626"/><path d="M150 586 q18 12 34 -4M290 586 q-18 12 -34 -4"/><path d="M134 758 H206M234 758 H307"/></g>
<g stroke="#2a180d" stroke-width="3" stroke-linejoin="round"><path d="M134 768 H206 V806 H98 C96 786 114 780 134 776 Z" fill="#7a4a2a"/><path d="M306 768 H234 V806 H342 C344 786 326 780 306 776 Z" fill="#7a4a2a"/><path d="M96 804 H208 V814 H96 ZM232 804 H344 V814 H232 Z" fill="#3a2416"/></g>
<path d="M124 470 C122 410 150 358 220 352 C284 354 326 368 331 402 C326 430 318 450 317 480 L318 574 Q220 588 122 574 Z" fill="url(#fgst)" stroke="#0e1118" stroke-width="3"/>
<path d="M98 548 C92 566 92 586 104 594 C116 600 130 592 130 574 L130 548 Z" fill="url(#fgsk)" stroke="#c58f6b" stroke-width="2.5"/>
<path class="g-arm" d="M156 372 C112 396 96 470 92 552 L134 556 C136 500 146 456 164 428 Z" fill="url(#fgsk)" stroke="#c58f6b" stroke-width="3"/>
<path class="g-slv" d="M160 368 C120 388 102 428 94 466 L146 480 C150 458 156 444 168 428 Z" fill="url(#fgst)" stroke="#0e1118" stroke-width="3" stroke-linejoin="round"/>''')
greg = ('<ellipse cx="237" cy="597" rx="66" ry="9" fill="#000" opacity=".28"/><svg viewBox="30 320 140 220" x="34" y="452" width="92" height="145">' + scope + '</svg>' + g)
sam = inner('sam.svg', 'fs').replace('__POS__', 'x="-58" y="-136" width="116" height="136"')
R = random.Random(7)
stars = ''
for i in range(70):
    x, y, r = R.uniform(10, 1190), R.uniform(8, 330) ** 1.0, R.choice([.8, 1, 1, 1.3, 1.7])
    tw = f' class="fld-tw" style="animation-delay:{R.uniform(0, 5):.1f}s;animation-duration:{R.uniform(2.4, 5):.1f}s"' if i % 4 == 0 else ''
    stars += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{R.uniform(.45, .95):.2f}"{tw}/>'
tufts = ''.join(f'<path d="M{x} {y} l-5 -13 M{x} {y} l1 -16 M{x} {y} l7 -12" stroke="#2f6a4a" stroke-width="2.2" stroke-linecap="round" fill="none"/>'
                for x, y in [(60, 590), (240, 612), (420, 575), (560, 618), (700, 588), (850, 610), (980, 580), (1120, 604), (330, 628), (1040, 628)])
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 640" class="fld" role="img" aria-label="Greg and his puppy Sam stargazing in an open field with a telescope while meteors cross the sky">
<style>
.fld-tw{{animation:fldTw 3s ease-in-out infinite alternate}}@keyframes fldTw{{from{{opacity:.25}}to{{opacity:1}}}}
.fld-au{{animation:fldAu 9s ease-in-out infinite alternate}}.fld-au2{{animation:fldAu 13s ease-in-out -4s infinite alternate}}@keyframes fldAu{{from{{opacity:.12;transform:translateX(-18px)}}to{{opacity:.5;transform:translateX(18px)}}}}
.fld-m{{opacity:0;animation:fldM 9s linear infinite}}.fld-m2{{opacity:0;animation:fldM 13s linear 4s infinite}}.fld-m3{{opacity:0;animation:fldM 17s linear 8s infinite}}
@keyframes fldM{{0%{{opacity:0;transform:translateX(0)}}2%{{opacity:1}}9%{{opacity:0;transform:translateX(340px)}}100%{{opacity:0;transform:translateX(340px)}}}}
.fld-sat{{animation:fldSat 48s linear infinite}}@keyframes fldSat{{from{{transform:translate(-40px,40px)}}to{{transform:translate(1260px,-90px)}}}}
.fld-run{{animation:fldRun 22s linear infinite}}
@keyframes fldRun{{0%{{transform:translate(470px,548px)}}17%{{transform:translate(1010px,590px)}}22%{{transform:translate(1010px,590px)}}36%{{transform:translate(640px,520px)}}44%{{transform:translate(640px,520px)}}60%{{transform:translate(1090px,560px)}}66%{{transform:translate(1090px,560px)}}90%{{transform:translate(470px,548px)}}100%{{transform:translate(470px,548px)}}}}
.fld-hop{{animation:fldHop .42s ease-out infinite alternate}}@keyframes fldHop{{from{{transform:translateY(0)}}to{{transform:translateY(-15px)}}}}
.fld-spin{{transform-box:fill-box;transform-origin:50% 55%;animation:fldSpin 22s linear infinite}}
@keyframes fldSpin{{0%,17%{{transform:rotate(0) scale(1)}}21.5%{{transform:rotate(360deg) scale(1)}}37%{{transform:rotate(360deg) translateY(0)}}39%{{transform:rotate(360deg) translateY(-70px)}}41%{{transform:rotate(360deg) translateY(0)}}42%{{transform:rotate(360deg) translateY(-50px)}}43.5%{{transform:rotate(360deg) translateY(0)}}60%{{transform:rotate(360deg) scale(1)}}61.5%{{transform:rotate(348deg) scale(1.06)}}63%{{transform:rotate(372deg) scale(1.06)}}64.5%{{transform:rotate(348deg) scale(1.06)}}66%,100%{{transform:rotate(360deg) scale(1)}}}}
.fld .sam-tail{{transform-box:fill-box;transform-origin:10% 90%;animation:fldTail .3s ease-in-out infinite alternate}}@keyframes fldTail{{from{{transform:rotate(-12deg)}}to{{transform:rotate(14deg)}}}}
.fld .g-hand{{transform-box:fill-box;transform-origin:40% 95%;animation:fldWave 1.1s ease-in-out infinite alternate}}@keyframes fldWave{{from{{transform:rotate(-7deg)}}to{{transform:rotate(9deg)}}}}
.fld-glow{{animation:fldTw 4s ease-in-out infinite alternate}}
</style>
<defs>
 <linearGradient id="fldSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050a1f"/><stop offset=".55" stop-color="#10214f"/><stop offset="1" stop-color="#27407a"/></linearGradient>
 <linearGradient id="fldAuG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fe3d0" stop-opacity="0"/><stop offset=".5" stop-color="#5fe0a8" stop-opacity=".9"/><stop offset="1" stop-color="#7fe3d0" stop-opacity="0"/></linearGradient>
 <linearGradient id="fldAuP" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b58cff" stop-opacity="0"/><stop offset=".5" stop-color="#b58cff" stop-opacity=".7"/><stop offset="1" stop-color="#7fe3d0" stop-opacity="0"/></linearGradient>
 <linearGradient id="fldMt" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
 <radialGradient id="fldMw" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#cfd9ff" stop-opacity=".22"/><stop offset="1" stop-color="#cfd9ff" stop-opacity="0"/></radialGradient>
 <clipPath id="fldClip"><rect width="1200" height="640" rx="26"/></clipPath>
</defs>
<g clip-path="url(#fldClip)">
 <rect width="1200" height="640" fill="url(#fldSky)"/>
 <ellipse cx="640" cy="150" rx="620" ry="70" fill="url(#fldMw)" transform="rotate(-18 640 150)"/>
 <path class="fld-au" d="M-40 250 C200 150 420 300 640 210 S1040 150 1260 240 L1260 330 C1040 250 860 330 640 300 S200 250 -40 340z" fill="url(#fldAuG)"/>
 <path class="fld-au2" d="M-40 210 C260 130 480 250 760 170 S1100 130 1260 190 L1260 260 C1080 210 900 270 700 240 S220 210 -40 280z" fill="url(#fldAuP)"/>
 {stars}
 <g transform="translate(1040 96)"><circle r="34" fill="#f4f0dc"/><circle cx="14" cy="-8" r="31" fill="#0b1638"/></g>
 <circle class="fld-sat" r="2.2" fill="#ffe9a8"/>
 <g transform="translate(900 60) rotate(153)"><rect class="fld-m" x="-120" y="-1.5" width="120" height="3" rx="1.5" fill="url(#fldMt)"/></g>
 <g transform="translate(520 40) rotate(153)"><rect class="fld-m2" x="-90" y="-1.5" width="90" height="3" rx="1.5" fill="url(#fldMt)"/></g>
 <g transform="translate(1150 170) rotate(153)"><rect class="fld-m3" x="-150" y="-2" width="150" height="4" rx="2" fill="url(#fldMt)"/></g>
 <path d="M0 430 C160 350 300 380 470 420 S780 340 960 390 S1140 380 1200 360 L1200 640 L0 640z" fill="#0f2244"/>
 <path d="M0 470 C220 400 420 470 640 450 S1020 400 1200 450 L1200 640 L0 640z" fill="#13302f"/>
 <g transform="translate(905 404)" fill="#0c211f"><rect x="-4" y="0" width="8" height="34"/><circle cy="-10" r="26"/><circle cx="-18" cy="4" r="17"/><circle cx="18" cy="4" r="17"/></g>
 <path d="M0 540 C260 480 520 530 760 505 S1080 500 1200 530 L1200 640 L0 640z" fill="#1b4a3a"/>
 {tufts}
 <g transform="translate(372 560)"><path d="M0 -92 L-34 0 M0 -92 L34 0 M0 -92 L4 0" stroke="#aeb9cf" stroke-width="6" stroke-linecap="round"/><g transform="translate(0 -96) rotate(-38)"><rect x="-22" y="-17" width="150" height="34" rx="12" fill="#e8eef8"/><rect x="118" y="-21" width="26" height="42" rx="8" fill="#c9d3e6"/><rect x="-40" y="-8" width="22" height="16" rx="4" fill="#8d9ab5"/><circle class="fld-glow" cx="146" cy="0" r="7" fill="#9fc3ff"/></g><circle cy="-94" r="9" fill="#6f7d99"/></g>
 {greg}
 <g class="fld-run"><g class="fld-hop"><ellipse cx="0" cy="2" rx="40" ry="7" fill="#000" opacity=".25"/><g class="fld-spin">{sam}</g></g></g>
</g></svg>
'''
(D / 'field.svg').write_text(svg)
print('field.svg', len(svg))
