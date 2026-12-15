import math
def bumpy(pts,amp=9,closed=True):
    # pts: list of (x,y) outline; build path with outward quadratic bumps between successive points
    d=f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    n=len(pts)
    cx=sum(p[0] for p in pts)/n; cy=sum(p[1] for p in pts)/n
    for i in range(n if closed else n-1):
        a=pts[i];b=pts[(i+1)%n]
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        vx,vy=mx-cx,my-cy;L=math.hypot(vx,vy) or 1
        d+=f" Q{mx+vx/L*amp:.1f} {my+vy/L*amp:.1f} {b[0]:.1f} {b[1]:.1f}"
    return d+" Z"
def ear(side):
    s=1 if side=='R' else -1
    base=[(200+s*72,110),(200+s*100,140),(200+s*118,180),(200+s*124,222),(200+s*126,262),(200+s*122,300),(200+s*110,334),(200+s*86,350),(200+s*62,340),(200+s*52,306),(200+s*54,262),(200+s*58,214),(200+s*60,168),(200+s*62,128)]
    curls=''.join(f'<path d="M{200+s*x-9:.0f} {y} q9 -11 18 0"/>' for x,y in [(98,170),(110,214),(106,258),(100,300),(80,330),(74,236),(82,282),(76,190)])
    return f'<g class="sam-ear{side}"><path d="{bumpy(base,10)}" fill="#14161c" stroke="#3a4258" stroke-width="3" stroke-linejoin="round"/><g fill="none" stroke="#56607a" stroke-width="3" stroke-linecap="round">{curls}</g></g>'
top=bumpy([(130,130),(150,100),(178,84),(200,80),(222,84),(250,100),(270,130)],8,closed=False)
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 470" width="400" height="470">
<defs>
 <radialGradient id="ir" cx="45%" cy="40%" r="60%"><stop offset="0" stop-color="#9a6a3c"/><stop offset=".65" stop-color="#4f2d15"/><stop offset="1" stop-color="#1c0f06"/></radialGradient>
 <linearGradient id="wf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e4e9f1"/></linearGradient>
 <radialGradient id="bk" cx="45%" cy="35%" r="70%"><stop offset="0" stop-color="#343a49"/><stop offset="1" stop-color="#121419"/></radialGradient>
</defs>
<g class="sam-tail"><path d="M276 404 C330 400 356 352 344 322 C334 346 312 372 278 380 Z" fill="#14161c" stroke="#3a4258" stroke-width="3"/></g>
<g class="sam-body">
 <path d="M146 230 C112 270 102 350 118 420 C126 446 150 456 200 456 C250 456 274 446 282 420 C298 350 288 270 254 230 Z" fill="url(#bk)" stroke="#3a4258" stroke-width="3"/>
 <path d="{bumpy([(156,236),(244,236),(256,280),(258,330),(250,380),(228,410),(200,418),(172,410),(150,380),(142,330)],9)}" fill="url(#wf)"/>
 <g fill="none" stroke="#c9d1dd" stroke-width="2.5" stroke-linecap="round"><path d="M176 322 q6 6 12 0"/><path d="M212 340 q6 6 12 0"/><path d="M188 372 q6 6 12 0"/></g>
 <path d="M164 384 C160 412 162 436 164 448 L194 448 C196 430 196 406 194 384 Z" fill="url(#wf)"/>
 <path d="M206 384 C204 406 204 430 206 448 L236 448 C238 436 240 412 236 384 Z" fill="url(#wf)"/>
 <path d="{bumpy([(150,446),(164,436),(184,434),(198,444),(196,458),(152,458)],5)}" fill="#fff"/>
 <path d="{bumpy([(202,444),(216,434),(236,436),(250,446),(248,458),(204,458)],5)}" fill="#fff"/>
 <g stroke="#b5bfcd" stroke-width="2.5" stroke-linecap="round"><path d="M166 456v-9M180 456v-9M220 456v-9M234 456v-9"/></g>
</g>
<g class="sam-head">
 {ear('L')}{ear('R')}
 <path d="{top}" fill="#14161c" stroke="#3a4258" stroke-width="3"/>
 <ellipse cx="200" cy="172" rx="86" ry="82" fill="url(#bk)" stroke="#3a4258" stroke-width="3"/>
 <g fill="none" stroke="#56607a" stroke-width="3" stroke-linecap="round"><path d="M152 106 q10-12 20 0"/><path d="M190 90 q10-12 20 0"/><path d="M228 106 q10-12 20 0"/></g>
 <path d="M193 110 C188 140 178 168 162 194 C150 214 152 240 178 252 L222 252 C248 240 250 214 238 194 C222 168 212 140 207 110 Z" fill="url(#wf)"/>
 <ellipse cx="200" cy="228" rx="55" ry="38" fill="#fff"/>
 <circle cx="164" cy="236" r="5.5" fill="#2a2d35"/><circle cx="173" cy="247" r="3.5" fill="#2a2d35"/>
 <g class="sam-eyes">
  <ellipse cx="159" cy="172" rx="22" ry="23" fill="#0b0b0e"/><ellipse cx="241" cy="172" rx="22" ry="23" fill="#0b0b0e"/>
  <circle cx="159" cy="174" r="18" fill="url(#ir)"/><circle cx="241" cy="174" r="18" fill="url(#ir)"/>
  <circle cx="160" cy="177" r="9" fill="#0a0604"/><circle cx="242" cy="177" r="9" fill="#0a0604"/>
  <circle cx="152" cy="165" r="7" fill="#fff"/><circle cx="234" cy="165" r="7" fill="#fff"/>
  <circle cx="166" cy="184" r="3" fill="#fff" opacity=".85"/><circle cx="248" cy="184" r="3" fill="#fff" opacity=".85"/>
 </g>
 <g fill="none" stroke="#6b7590" stroke-width="3.5" stroke-linecap="round"><path d="M140 145 q14-10 30 -2"/><path d="M230 143 q16-8 30 2"/></g>
 <path d="M178 206 C178 194 222 194 222 206 C222 222 208 230 200 230 C192 230 178 222 178 206 Z" fill="#0d0e12"/>
 <ellipse cx="192" cy="202" rx="8" ry="4.5" fill="#50566a"/>
 <path d="M200 230 v10 M200 240 q-12 12 -24 4 M200 240 q12 12 24 4" fill="none" stroke="#2a2d35" stroke-width="3" stroke-linecap="round"/>
 <path class="sam-tongue" d="M191 246 q9 26 18 0 Z" fill="#ff8fa3" stroke="#e06a83" stroke-width="2"/>
 <g stroke="#9aa3b4" stroke-width="1.6" stroke-linecap="round" opacity=".8"><path d="M156 222 l-30 -6M156 230 l-30 4M244 222 l30 -6M244 230 l30 4"/></g>
 <g class="xhat" transform="translate(204 98) rotate(9) scale(1 1)"><path d="M-80 4 C-68 -55 -20 -100 8 -102 C56 -105 100 -75 112 -30 C96 -45 76 -40 72 4 Z" fill="#d62839" stroke="#7a1020" stroke-width="3"/><path d="M-48 -50 C-24 -80 0 -90 24 -92" fill="none" stroke="#ff5a6a" stroke-width="5" stroke-linecap="round" opacity=".6"/><circle cx="114" cy="-28" r="19" fill="#fff" stroke="#d8dde6" stroke-width="2"/><rect x="-88" y="-13" width="176" height="35" rx="18" fill="#fff" stroke="#d8dde6" stroke-width="2"/></g>
 <g class="shat shat-ny" transform="translate(206 96) rotate(10)"><path d="M-30 6 L4 -78 L34 6 Z" fill="#6a3fc4" stroke="#2d1a5e" stroke-width="3"/><path d="M-18 -22 L22 -22 M-24 -6 L28 -6 M-10 -44 L14 -44" stroke="#ffd27f" stroke-width="6"/><circle cx="4" cy="-82" r="10" fill="#ffd27f" stroke="#b38a2e" stroke-width="2"/><path d="M4 -92 l-6 -12 M4 -92 l6 -12 M4 -92 l0 -14" stroke="#ff5a6a" stroke-width="3"/></g>
 <g class="shat shat-val" transform="translate(200 100)"><path d="M-70 10 Q0 -40 70 10" fill="none" stroke="#ff5a7a" stroke-width="7" stroke-linecap="round"/><path d="M-30 -18 q-6 -26 -14 -44 M30 -18 q6 -26 14 -44" fill="none" stroke="#c9d1dd" stroke-width="3"/><path d="M-44 -62 c-10 -12 -28 -2 -18 12 l18 16 l18 -16 c10 -14 -8 -24 -18 -12z" fill="#ff3d6e"/><path d="M44 -62 c-10 -12 -28 -2 -18 12 l18 16 l18 -16 c10 -14 -8 -24 -18 -12z" fill="#ff3d6e"/></g>
 <g class="shat shat-pat" transform="translate(204 92) rotate(8)"><rect x="-50" y="-6" width="100" height="14" rx="6" fill="#127a3c" stroke="#0a4a24" stroke-width="3"/><rect x="-32" y="-70" width="64" height="66" rx="6" fill="#16924a" stroke="#0a4a24" stroke-width="3"/><rect x="-32" y="-24" width="64" height="14" fill="#111"/><rect x="-10" y="-27" width="20" height="20" rx="3" fill="none" stroke="#ffd27f" stroke-width="4"/></g>
 <g class="shat shat-jul4" transform="translate(204 92) rotate(8)"><rect x="-50" y="-6" width="100" height="14" rx="6" fill="#1f3c8a" stroke="#0e1f4a" stroke-width="3"/><rect x="-32" y="-72" width="64" height="68" rx="6" fill="#fff" stroke="#8a1f2a" stroke-width="3"/><rect x="-32" y="-72" width="64" height="7" fill="#d62839"/><rect x="-32" y="-58" width="64" height="7" fill="#d62839"/><rect x="-32" y="-44" width="64" height="7" fill="#d62839"/><rect x="-32" y="-30" width="64" height="7" fill="#d62839"/><rect x="-32" y="-22" width="64" height="16" fill="#1f3c8a"/><g fill="#fff"><circle cx="-18" cy="-14" r="3"/><circle cx="0" cy="-14" r="3"/><circle cx="18" cy="-14" r="3"/></g></g>
 <g class="shat shat-fall" transform="translate(204 104) rotate(6)"><path d="M-62 6 C-60 -60 60 -60 62 6 Z" fill="#f08a24" stroke="#a5520c" stroke-width="3"/><path d="M-62 6 h124" stroke="#c86a14" stroke-width="12" stroke-linecap="round"/><path d="M-30 -40 v38 M0 -48 v46 M30 -40 v38" stroke="#d1721a" stroke-width="3"/><path d="M0 -50 c4 -14 12 -18 22 -16 c-2 10 -10 16 -22 16z" fill="#3c9a3c"/><rect x="-4" y="-62" width="8" height="14" rx="3" fill="#6b4a2a"/></g>
 <g class="shat shat-thx" transform="translate(204 92) rotate(8)"><rect x="-52" y="-6" width="104" height="14" rx="6" fill="#222" stroke="#000" stroke-width="3"/><path d="M-30 -4 L-24 -66 L24 -66 L30 -4 Z" fill="#2b2b2b" stroke="#000" stroke-width="3"/><rect x="-28" y="-24" width="56" height="12" fill="#5a3b1c"/><rect x="-10" y="-27" width="20" height="18" rx="2" fill="none" stroke="#ffd27f" stroke-width="4"/></g>
 <g class="shat shat-easter" transform="translate(200 104)"><path d="M-74 6 Q0 -34 74 6" fill="none" stroke="#5aa05a" stroke-width="6"/><g transform="translate(-62 -2)"><circle r="9" fill="#ff9ad5"/><circle r="4" fill="#ffe27a"/></g><g transform="translate(-36 -16)"><circle r="9" fill="#fff"/><circle r="4" fill="#ffe27a"/></g><g transform="translate(-10 -22)"><circle r="9" fill="#b49aff"/><circle r="4" fill="#ffe27a"/></g><g transform="translate(16 -22)"><circle r="9" fill="#ff9ad5"/><circle r="4" fill="#ffe27a"/></g><g transform="translate(42 -16)"><circle r="9" fill="#fff"/><circle r="4" fill="#ffe27a"/></g><g transform="translate(66 -2)"><circle r="9" fill="#b49aff"/><circle r="4" fill="#ffe27a"/></g></g>
 <g class="shat shat-bday" transform="translate(206 96) rotate(10)"><path d="M-30 6 L4 -78 L34 6 Z" fill="#ff5a7a" stroke="#a3203f" stroke-width="3"/><g fill="#ffd27f"><circle cx="-6" cy="-16" r="5"/><circle cx="14" cy="-34" r="5"/><circle cx="0" cy="-54" r="4"/><circle cx="18" cy="-6" r="4"/></g><circle cx="4" cy="-82" r="10" fill="#7fe3d0" stroke="#2f8f7f" stroke-width="2"/></g>
</g>
</svg>'''
open('sam.svg','w').write(svg)
