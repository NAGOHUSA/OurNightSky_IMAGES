"""Builds cam.svg: Greg + Sam in a round 'streamer cam' bubble, with CSS hooks for blinking, looking around, waving and pointing.
State classes go on the root <svg>: wave, point, samout (Sam left the cam to wander the stream)."""
import re
g=open('greg.svg').read(); s=open('sam.svg').read()
def between(t,a,b):
    i=t.index(a); j=t.index(b,i) if b else t.index('</svg>')
    return t[i:j]
gdefs=between(g,'<defs>','</defs>')+'</defs>'
body=between(g,'<!-- body / shirt -->','<!-- raised arm')
arm=between(g,'<!-- raised arm','<!-- collar -->')
collar=between(g,'<!-- collar -->','<!-- ears -->')
head=between(g,'<!-- ears -->',None)
# pupils move, lids blink
head=head.replace('<circle cx="186" cy="171" r="8.5"','<g class="c-gp"><circle cx="186" cy="171" r="8.5"',1)
head=head.replace('<circle cx="255" cy="168" r="2.4" fill="#fff"/>','<circle cx="255" cy="168" r="2.4" fill="#fff"/></g>',1)
head=head.replace('<!-- brows -->','<g class="c-glid"><ellipse cx="184" cy="172" rx="17" ry="13" fill="#f3cdae"/><ellipse cx="256" cy="172" rx="17" ry="13" fill="#f3cdae"/></g>\n<!-- brows -->')
head=head.replace('<path d="M196 252 q24 16 48 0"','<path class="c-smile" d="M196 252 q24 16 48 0"')
sdefs=between(s,'<defs>','</defs>')+'</defs>'
sbody=s[s.index('</defs>')+7:s.rindex('</svg>')]
sbody=sbody.replace('<circle cx="159" cy="174" r="18"','<g class="c-sp"><circle cx="159" cy="174" r="18"',1)
sbody=sbody.replace('<circle cx="248" cy="184" r="3" fill="#fff" opacity=".85"/>','<circle cx="248" cy="184" r="3" fill="#fff" opacity=".85"/></g><g class="c-slid"><ellipse cx="159" cy="172" rx="24" ry="25" fill="#1d2029"/><ellipse cx="241" cy="172" rx="24" ry="25" fill="#1d2029"/></g>',1)
point='''<g class="c-point"><path d="M296 382 C326 334 350 284 364 240 L398 250 C388 304 362 362 332 406 Z" fill="url(#st)" stroke="#0e1118" stroke-width="3"/>
 <g transform="translate(384 226) rotate(38)"><g fill="url(#sk)" stroke="#c58f6b" stroke-width="2.5" stroke-linejoin="round">
  <rect x="-22" y="-66" width="15" height="60" rx="7.5"/>
  <rect x="-24" y="-20" width="48" height="44" rx="16"/>
  <rect x="-20" y="-4" width="34" height="13" rx="6.5"/></g>
  <path d="M8 -18 v12 M18 -16 v12" stroke="#c58f6b" stroke-width="2.5" stroke-linecap="round"/></g></g>'''
css='''<style>
.c-root .c-gp{animation:cLook 9s ease-in-out infinite}
@keyframes cLook{0%,12%{transform:translate(0,0)}18%,32%{transform:translate(-5px,1px)}38%,50%{transform:translate(0,0)}56%,70%{transform:translate(5px,-1px)}76%,88%{transform:translate(2px,-5px)}94%,100%{transform:translate(0,0)}}
.c-root .c-sp{animation:cLookS 7s ease-in-out infinite}
@keyframes cLookS{0%,20%{transform:translate(0,0)}28%,45%{transform:translate(-6px,-2px)}52%,70%{transform:translate(6px,0)}78%,100%{transform:translate(0,0)}}
.c-glid ellipse,.c-slid ellipse{transform-box:fill-box;transform-origin:50% 0;transform:scaleY(0);animation:cBlink 5.3s infinite}
.c-slid ellipse{animation-duration:4.1s;animation-delay:1.3s}
@keyframes cBlink{0%,93%,100%{transform:scaleY(0)}96%{transform:scaleY(1)}}
.c-ghead{transform-origin:220px 300px;animation:cBob 6s ease-in-out infinite}
@keyframes cBob{0%,100%{transform:rotate(0)}30%{transform:rotate(-2.5deg)}65%{transform:rotate(2deg)}}
.c-gbody{animation:cBreath 4s ease-in-out infinite}@keyframes cBreath{50%{transform:translateY(2px)}}
.c-wave,.c-point{transform:translateY(320px);transition:transform .7s cubic-bezier(.3,1.4,.5,1)}
.c-root.wave .c-wave,.c-root.point .c-point{transform:none}
.c-root.wave .g-hand{transform-origin:372px 210px;animation:cWave .45s ease-in-out infinite alternate}
@keyframes cWave{from{transform:rotate(-12deg)}to{transform:rotate(12deg)}}
.c-root.point .c-gp{animation:none;transform:translate(3px,-3px);transition:transform .4s}
.c-root.point .c-sp{animation:none;transform:translate(5px,-5px);transition:transform .4s}
.c-root.point .c-ghead{animation:none;transform:rotate(3deg);transition:transform .6s}
.c-smile{transform-box:fill-box;transform-origin:50% 0;transition:transform .4s}.c-root.wave .c-smile,.c-root.point .c-smile{transform:scale(1.15,1.35)}
.c-sam{transition:transform .8s ease-in,opacity .8s}.c-root.samout .c-sam{transform:translate(160px,60px);opacity:0}
.c-root.samout .c-gp{animation:cHunt 2.4s ease-in-out infinite}
@keyframes cHunt{0%,100%{transform:translate(-6px,1px)}50%{transform:translate(6px,1px)}}
.c-root:not(.xmas) .xhat{display:none}
.c-zzz,.c-dim{display:none}.c-root.sleep .c-zzz,.c-root.sleep .c-dim{display:block}
.c-zzz text{font:800 34px Outfit,Arial;fill:#cfe0ff;opacity:0;animation:cZ 3.6s ease-out infinite}
.c-zzz text:nth-child(2){animation-delay:1.2s;font-size:26px}.c-zzz text:nth-child(3){animation-delay:2.4s;font-size:20px}
@keyframes cZ{0%{opacity:0;transform:translate(0,0)}20%{opacity:1}100%{opacity:0;transform:translate(26px,-70px)}}
.c-root.sleep .c-glid ellipse,.c-root.sleep .c-slid ellipse{animation:none;transform:scaleY(1)}
.c-root.sleep .c-gp,.c-root.sleep .c-sp{animation:none}
.c-root.sleep .c-ghead{animation:cSnore 5s ease-in-out infinite}@keyframes cSnore{0%,100%{transform:rotate(6deg)}50%{transform:rotate(8deg) translateY(3px)}}
.c-root.sleep .sam-head{animation:none;transform:rotate(-12deg)}
.c-root.sleep .c-smile{transform:scale(.6,.4)}
.c-root.sleep .sam-tongue{display:none}
.c-root.boop .c-sam{transform:translate(-62px,-58px) rotate(-14deg);transition:transform .45s cubic-bezier(.3,1.5,.6,1)}
.c-root.boop .c-glid ellipse{animation:none;transform:scaleY(.65)}
.c-root.sneeze .sam-head{animation:cSneeze 1.1s ease-in-out 2}
@keyframes cSneeze{0%,30%{transform:rotate(0)}45%{transform:rotate(-8deg) translateY(-10px)}55%{transform:rotate(12deg) translateY(12px)}70%,100%{transform:rotate(0)}}
.c-root.sneeze .c-glid ellipse{animation:none;transform:scaleY(.5)}
.c-root.moon .c-sp{animation:none;transform:translate(5px,-7px)}.c-root.moon .sam-head{animation:cBark .35s ease-in-out 6 alternate}
@keyframes cBark{from{transform:rotate(-4deg)}to{transform:rotate(-12deg) translateY(-6px)}}
.c-root.moon .c-gp{animation:none;transform:translate(4px,-4px)}
.c-root.yawn .c-smile{transform:scale(1.1,3)}.c-root.yawn .c-glid ellipse{animation:none;transform:scaleY(.7)}
.c-root.spin .c-sam{transform-origin:300px 300px;animation:cSpin .9s ease-in-out 2}
@keyframes cSpin{0%{transform:rotate(0)}50%{transform:rotate(180deg) translateY(-14px)}100%{transform:rotate(360deg)}}
.c-root.spin .c-smile{transform:scale(1.15,1.4)}
</style>'''
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" class="c-root">
{css}
{gdefs.replace('</defs>','')}{sdefs.replace('<defs>','')}
<defs><clipPath id="cc"><circle cx="200" cy="200" r="196"/></clipPath>
<radialGradient id="cbg" cx="50%" cy="20%" r="85%"><stop offset="0" stop-color="#22336a"/><stop offset=".6" stop-color="#0d1838"/><stop offset="1" stop-color="#060a18"/></radialGradient></defs>
<g clip-path="url(#cc)">
 <rect width="400" height="400" fill="url(#cbg)"/>
 <g fill="#fff"><circle cx="60" cy="70" r="2"/><circle cx="120" cy="40" r="1.4"/><circle cx="330" cy="60" r="2.2"/><circle cx="360" cy="140" r="1.3"/><circle cx="40" cy="160" r="1.5"/><circle cx="280" cy="30" r="1.2"/><circle cx="90" cy="120" r="1"/></g>
 <path d="M300 40 a28 28 0 1 0 22 46 a22 22 0 1 1 -22 -46z" fill="#ffe7a8" opacity=".9"/>
 <rect class="c-dim" width="400" height="400" fill="#020410" opacity=".45"/>
 <g transform="translate(-46 22) scale(.86)">
  <g class="c-gbody">{body}{collar}</g>
  <g class="c-wave">{arm}</g>{point}
  <g class="c-ghead">{head}</g>
 </g>
 <g class="c-sam"><g transform="translate(196 196) scale(.53)">{sbody}</g></g>
</g>
<g class="c-zzz"><text x="40" y="150">Z</text><text x="62" y="124">z</text><text x="80" y="104">z</text></g>
<circle cx="200" cy="200" r="196" fill="none" stroke="#7fe3d0" stroke-width="7"/>
</svg>'''
open('cam.svg','w').write(svg); print(len(svg))
