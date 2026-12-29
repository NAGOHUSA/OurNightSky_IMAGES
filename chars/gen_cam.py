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
/* Sam is out on the sky camera picture (body.samsky, fun/mx.js): Greg alone, moved to the middle; Sam's own props stay away */
.c-greg,.c-props{transition:transform .8s ease-in-out}
body.samsky .c-root .c-sam{transform:translate(160px,60px);opacity:0}
body.samsky .c-root .c-greg,body.samsky .c-root .c-props{transform:translateX(52px)}
body.samsky .c-root .p-bino,body.samsky .c-root .p-scope,body.samsky .c-root .p-shades,body.samsky .c-root .p-bone,body.samsky .c-root .p-huh,body.samsky .c-root .p-love{opacity:0}
@keyframes cHunt{0%,100%{transform:translate(-6px,1px)}50%{transform:translate(6px,1px)}}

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
.c-root:not(.xmas) .xhat{display:none}
.shat{display:none}.c-root.hat-ny .shat-ny{display:inline}.c-root.hat-val .shat-val{display:inline}.c-root.hat-pat .shat-pat{display:inline}.c-root.hat-jul4 .shat-jul4{display:inline}.c-root.hat-fall .shat-fall{display:inline}.c-root.hat-thx .shat-thx{display:inline}.c-root.hat-easter .shat-easter{display:inline}.c-root.hat-bday .shat-bday{display:inline}
.c-props>g{opacity:0;transition:opacity .35s,transform .5s cubic-bezier(.3,1.4,.5,1)}
.c-root.phone .p-phone,.c-root.coffee .p-mug,.c-root.map .p-map,.c-root.bino .p-bino,.c-root.scope .p-scope,.c-root.shades .p-shades,.c-root.bone .p-bone,.c-root.huh .p-huh,.c-root.love .p-love,.c-root.meteor .p-meteor,.c-root.confetti .p-confetti,.c-root.snow .p-snow{opacity:1}
.p-mug{transform:translateY(120px)}.c-root.coffee .p-mug{transform:none}
.p-mug .mallow{display:none}.c-root.xmas .p-mug .mallow{display:block}.c-root.xmas .p-mug .band{fill:#2e8b57}
.p-mug .steam{animation:pSteam 1.6s ease-in-out infinite}.p-mug .s2{animation-delay:.8s}@keyframes pSteam{0%{opacity:0;transform:translateY(8px)}50%{opacity:.9}100%{opacity:0;transform:translateY(-10px)}}
.c-root.coffee .c-smile{transform:scale(.6,.5)}.c-root.coffee .c-gp{animation:none;transform:translate(-2px,2px)}
.p-phone{transform:translateY(130px)}.c-root.phone .p-phone{transform:none}.c-root.phone .c-gp{animation:none;transform:translate(-3px,5px)}.p-phone .glow{animation:pGlow 1.2s ease-in-out infinite alternate}@keyframes pGlow{to{fill:#bff5ea}}
.p-map{transform:translateY(120px)}.c-root.map .p-map{transform:none}.c-root.map .c-gp{animation:none;transform:translate(-3px,4px)}
.p-bino,.p-scope,.p-shades{transform:translateY(60px)}.c-root.bino .p-bino,.c-root.scope .p-scope,.c-root.shades .p-shades{transform:none}
.c-root.bino .sam-head,.c-root.scope .sam-head{animation:none;transform:rotate(-6deg)}
.c-root.bino .p-bino{animation:pScan 2.4s ease-in-out infinite}@keyframes pScan{0%,100%{transform:translateX(-4px)}50%{transform:translateX(5px) translateY(-3px)}}
.c-root.shades .sam-head{animation:cBark .5s ease-in-out 4 alternate}
.p-bone{transform:scale(.3);transform-origin:302px 330px}.c-root.bone .p-bone{transform:none}.c-root.bone .sam-tongue{display:none}
.c-root.huh .sam-head{animation:none;transform:rotate(14deg)}.p-huh text{animation:pPop .8s ease-in-out infinite alternate}@keyframes pPop{to{transform:translateY(-6px)}}
.p-love path{animation:pLove 1.8s ease-out infinite}.p-love path:nth-child(2){animation-delay:.6s}@keyframes pLove{0%{transform:translateY(20px);opacity:0}30%{opacity:1}100%{transform:translateY(-50px);opacity:0}}
.c-root.meteor .p-meteor{animation:pMet 1.1s ease-in 2}@keyframes pMet{0%{transform:translate(-200px,-90px);opacity:0}20%{opacity:1}100%{transform:translate(60px,26px);opacity:0}}
.c-root.meteor .c-gp,.c-root.meteor .c-sp{animation:none;transform:translate(-5px,-6px)}.c-root.meteor .c-smile{transform:scale(1.1,2.2)}
.p-confetti rect{animation:pConf 2.2s linear infinite}@keyframes pConf{0%{transform:translateY(0) rotate(0)}100%{transform:translateY(440px) rotate(540deg)}}
.p-snow circle{animation:pSnow 2.6s linear infinite}.p-snow circle:nth-child(2){animation-delay:.7s}.p-snow circle:nth-child(3){animation-delay:1.3s}.p-snow circle:nth-child(4){animation-delay:1.9s}
@keyframes pSnow{0%{transform:translateY(0)}100%{transform:translateY(360px)}}
.c-root.snow .sam-tongue{transform:scaleY(1.6)!important;animation:none}.c-root.snow .c-sp{animation:none;transform:translate(0,-7px)}
</style>'''
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" class="c-root">
{css}
{gdefs.replace('</defs>','')}{sdefs.replace('<defs>','')}
<defs><linearGradient id="pmet" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient><clipPath id="cc"><circle cx="200" cy="200" r="196"/></clipPath>
<radialGradient id="cbg" cx="50%" cy="20%" r="85%"><stop offset="0" stop-color="#22336a"/><stop offset=".6" stop-color="#0d1838"/><stop offset="1" stop-color="#060a18"/></radialGradient></defs>
<g clip-path="url(#cc)">
 <rect width="400" height="400" fill="url(#cbg)"/>
 <g fill="#fff"><circle cx="60" cy="70" r="2"/><circle cx="120" cy="40" r="1.4"/><circle cx="330" cy="60" r="2.2"/><circle cx="360" cy="140" r="1.3"/><circle cx="40" cy="160" r="1.5"/><circle cx="280" cy="30" r="1.2"/><circle cx="90" cy="120" r="1"/></g>
 <path d="M300 40 a28 28 0 1 0 22 46 a22 22 0 1 1 -22 -46z" fill="#ffe7a8" opacity=".9"/>
 <rect class="c-dim" width="400" height="400" fill="#020410" opacity=".45"/>
 <g class="c-greg"><g transform="translate(-46 22) scale(.86)">
  <g class="c-gbody">{body}{collar}</g>
  <g class="c-wave">{arm}</g>{point}
  <g class="c-ghead">{head}</g>
 </g></g>
 <g class="c-sam"><g transform="translate(196 196) scale(.53)">{sbody}</g></g>
<g class="c-props">
 <!-- shooting star across the cam sky -->
 <g class="p-meteor"><path d="M30 40 L210 118" stroke="url(#pmet)" stroke-width="5" stroke-linecap="round"/><circle cx="210" cy="118" r="5" fill="#fff"/></g>
 <!-- confetti -->
 <g class="p-confetti"><rect x="40" y="-20" width="9" height="14" rx="2" fill="#ff5a6a" style="animation-delay:0s"/><rect x="90" y="-20" width="9" height="14" rx="2" fill="#ffd27f" style="animation-delay:0.3s"/><rect x="140" y="-20" width="9" height="14" rx="2" fill="#7fe3d0" style="animation-delay:0.1s"/><rect x="190" y="-20" width="9" height="14" rx="2" fill="#9fc3ff" style="animation-delay:0.5s"/><rect x="240" y="-20" width="9" height="14" rx="2" fill="#ff9ad5" style="animation-delay:0.2s"/><rect x="290" y="-20" width="9" height="14" rx="2" fill="#ffd27f" style="animation-delay:0.6s"/><rect x="340" y="-20" width="9" height="14" rx="2" fill="#7fe3d0" style="animation-delay:0.35s"/><rect x="70" y="-20" width="9" height="14" rx="2" fill="#9fc3ff" style="animation-delay:0.8s"/><rect x="220" y="-20" width="9" height="14" rx="2" fill="#ff5a6a" style="animation-delay:0.9s"/><rect x="320" y="-20" width="9" height="14" rx="2" fill="#ff9ad5" style="animation-delay:1s"/></g>
 <!-- snowflakes for Sam to catch -->
 <g class="p-snow" fill="#fff"><circle cx="300" cy="-10" r="5"/><circle cx="250" cy="-40" r="3.5"/><circle cx="350" cy="-70" r="3"/><circle cx="200" cy="-30" r="3"/></g>
 <!-- Greg's mug: coffee, or cocoa with marshmallows at Christmas -->
 <g class="p-mug"><g transform="translate(128 262)">
  <path d="M-6 -46 q-8 -10 0 -20 q8 -10 0 -20" class="steam" fill="none" stroke="#dfe7f3" stroke-width="3" stroke-linecap="round"/>
  <path d="M10 -46 q-8 -10 0 -20 q8 -10 0 -20" class="steam s2" fill="none" stroke="#dfe7f3" stroke-width="3" stroke-linecap="round"/>
  <rect x="-22" y="-40" width="44" height="50" rx="7" fill="#f4f6fa" stroke="#9aa6b8" stroke-width="3"/>
  <path d="M22 -30 c18 0 18 26 0 26" fill="none" stroke="#9aa6b8" stroke-width="6"/>
  <rect x="-22" y="-26" width="44" height="12" fill="#d62839" class="band"/>
  <g class="mallow"><rect x="-16" y="-48" width="12" height="10" rx="3" fill="#fff"/><rect x="2" y="-50" width="12" height="10" rx="3" fill="#fff" stroke="#e8e8e8"/></g>
  <ellipse cx="-30" cy="-12" rx="16" ry="12" fill="#f3cdae" stroke="#c58f6b" stroke-width="2.5"/></g></g>
 <!-- Greg's star map -->
 <g class="p-map"><g transform="translate(150 318) rotate(-6) scale(.8)">
  <rect x="-70" y="-46" width="140" height="92" rx="6" fill="#f3ead2" stroke="#b9a77e" stroke-width="3"/>
  <path d="M-48 -20 L-20 -6 L8 -26 L34 -10 M-30 20 L-4 8 L24 24" stroke="#4a5a8a" stroke-width="2" fill="none"/>
  <g fill="#2b3a6a"><circle cx="-48" cy="-20" r="3.5"/><circle cx="-20" cy="-6" r="3.5"/><circle cx="8" cy="-26" r="3.5"/><circle cx="34" cy="-10" r="3.5"/><circle cx="-30" cy="20" r="3"/><circle cx="-4" cy="8" r="3"/><circle cx="24" cy="24" r="3"/></g>
  <ellipse cx="-72" cy="10" rx="14" ry="11" fill="#f3cdae" stroke="#c58f6b" stroke-width="2.5"/><ellipse cx="72" cy="10" rx="14" ry="11" fill="#f3cdae" stroke="#c58f6b" stroke-width="2.5"/></g></g>
 <!-- Sam's binoculars -->
 <g class="p-bino"><g transform="translate(302 284)">
  <rect x="-6" y="-6" width="12" height="12" fill="#1c2030"/>
  <circle cx="-22" cy="0" r="16" fill="#23283a" stroke="#0d0f16" stroke-width="3"/><circle cx="22" cy="0" r="16" fill="#23283a" stroke="#0d0f16" stroke-width="3"/>
  <circle cx="-22" cy="0" r="9" fill="#3d6fb8"/><circle cx="22" cy="0" r="9" fill="#3d6fb8"/><circle cx="-25" cy="-4" r="3" fill="#cfe2ff"/><circle cx="19" cy="-4" r="3" fill="#cfe2ff"/>
  <ellipse cx="-34" cy="18" rx="11" ry="8" fill="#fff" stroke="#c9d1dd" stroke-width="2"/><ellipse cx="34" cy="18" rx="11" ry="8" fill="#fff" stroke="#c9d1dd" stroke-width="2"/></g></g>
 <!-- Sam's little telescope -->
 <g class="p-scope"><g transform="translate(322 282) rotate(-38)">
  <rect x="0" y="-9" width="70" height="18" rx="4" fill="#c9a14a" stroke="#7a5a1c" stroke-width="2.5"/>
  <rect x="62" y="-12" width="16" height="24" rx="3" fill="#a9822f" stroke="#7a5a1c" stroke-width="2.5"/>
  <rect x="-10" y="-6" width="12" height="12" rx="2" fill="#555c6e"/></g>
  <ellipse cx="340" cy="306" rx="10" ry="8" fill="#fff" stroke="#c9d1dd" stroke-width="2"/></g>
 <!-- Sam's sunglasses -->
 <g class="p-shades"><g transform="translate(302 286)">
  <rect x="-40" y="-14" width="32" height="24" rx="8" fill="#0b0c10"/><rect x="8" y="-14" width="32" height="24" rx="8" fill="#0b0c10"/>
  <path d="M-8 -6 h16" stroke="#0b0c10" stroke-width="5"/><path d="M-34 -8 l10 0" stroke="#5a6480" stroke-width="3" stroke-linecap="round"/><path d="M14 -8 l10 0" stroke="#5a6480" stroke-width="3" stroke-linecap="round"/></g></g>
 <!-- Greg checks his phone -->
 <g class="p-phone"><g transform="translate(150 300) rotate(-10)">
  <rect x="-24" y="-44" width="48" height="84" rx="8" fill="#1b1f2a" stroke="#0b0d12" stroke-width="3"/>
  <rect x="-19" y="-36" width="38" height="66" rx="4" fill="#7fe3d0" class="glow"/>
  <circle cx="-4" cy="-10" r="5" fill="#ffd27f"/><path d="M-14 10 h28 M-14 18 h20" stroke="#0d3b38" stroke-width="3" stroke-linecap="round"/>
  <ellipse cx="0" cy="38" rx="20" ry="13" fill="#f3cdae" stroke="#c58f6b" stroke-width="2.5"/></g></g>
 <!-- Sam's biscuit -->
 <g class="p-bone"><g transform="translate(302 330) rotate(-6)">
  <rect x="-22" y="-6" width="44" height="12" rx="6" fill="#e7c48a" stroke="#a8803f" stroke-width="2.5"/>
  <circle cx="-24" cy="-6" r="7" fill="#e7c48a" stroke="#a8803f" stroke-width="2.5"/><circle cx="-24" cy="6" r="7" fill="#e7c48a" stroke="#a8803f" stroke-width="2.5"/>
  <circle cx="24" cy="-6" r="7" fill="#e7c48a" stroke="#a8803f" stroke-width="2.5"/><circle cx="24" cy="6" r="7" fill="#e7c48a" stroke="#a8803f" stroke-width="2.5"/></g></g>
 <!-- question marks and hearts over Sam -->
 <g class="p-huh" font-family="Outfit,Arial" font-weight="800" fill="#ffd27f"><text x="330" y="220" font-size="40">?</text><text x="352" y="196" font-size="28">?</text></g>
 <g class="p-love" fill="#ff5a7a"><path d="M300 230 c-8 -10 -22 -2 -14 10 l14 12 l14 -12 c8 -12 -6 -20 -14 -10z"/><path d="M336 214 c-6 -8 -16 -2 -10 7 l10 9 l10 -9 c6 -9 -4 -15 -10 -7z"/></g>
</g>
</g>
<g class="c-zzz"><text x="40" y="150">Z</text><text x="62" y="124">z</text><text x="80" y="104">z</text></g>
<circle cx="200" cy="200" r="196" fill="none" stroke="#7fe3d0" stroke-width="7"/>
</svg>'''
open('cam.svg','w').write(svg); print(len(svg))
