import re,os,pathlib
src=open('/home/claude/th/mk.py').read()
head,tail=src.split("D={",1);tail=tail[tail.index("F='/usr/share"):]
exec(head)
_n=[0]
def bub(pose,css,ring='#7fe3d0',hat='',size=236):
    _n[0]+=1;k=f'b{_n[0]}_';t=(O/'chars/cam.svg').read_text().replace('class="c-root"',f'class="c-root {pose} {hat}"',1)
    t=re.sub(r'id="([^"]+)"',lambda m:f'id="{k}{m[1]}"',t);t=re.sub(r'url\(#([^)]+)\)',lambda m:f'url(#{k}{m[1]})',t);t=re.sub(r'href="#([^"]+)"',lambda m:f'href="#{k}{m[1]}"',t)
    return f'<div class="bub" style="{css};width:{size}px;height:{size}px;border-color:{ring}">{t}</div>'
# whole picture, never cut: soft copy behind, sharp copy in front with faded side edges
def fit(p,w,h,x,y,f='',fade=12):
    m=f'linear-gradient(90deg,transparent,#000 {fade}%,#000 {100-fade}%,transparent)' if fade else 'none'
    return f'<div style="position:absolute;inset:-60px;background:url({u(p)}) center/cover;filter:blur(38px) {f} brightness(.85)"></div><img src="{u(p)}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;object-fit:cover;filter:{f or "none"};-webkit-mask-image:{m}">'
BL='left:26px;bottom:22px';BLr='right:30px;top:26px';TL='left:26px;top:24px'
def T(a,b,css,c='#ffd400',s=118,al='left'): return f'<div class="tt" style="{css};font-size:{s}px;text-align:{al}">{a}<br><span style="color:{c}">{b}</span></div>'
def T1(a,css,c='#fff',s=118): return f'<div class="tt" style="{css};font-size:{s}px;color:{c}">{a}</div>'

HP='<path d="M100 190 C95 60 305 60 300 190" fill="none" stroke="#0b1230" stroke-width="22"/><path d="M100 190 C95 60 305 60 300 190" fill="none" stroke="#7fe3d0" stroke-width="13"/><rect x="78" y="160" width="40" height="74" rx="18" fill="#7fe3d0" stroke="#0b1230" stroke-width="5"/><rect x="282" y="160" width="40" height="74" rx="18" fill="#7fe3d0" stroke="#0b1230" stroke-width="5"/>'
def bub2(kind,css,ring,bg,hat='',size=250):
    g=lambda c,sh=1:mb.art('greg',c,sh,hat,'no');s_=lambda c,sh=1:mb.art('sam',c,sh,hat,'no')
    b={'shock':g('left:-14%;top:4%;width:92%')+s_('left:56%;top:38%;width:50%'),
       'sam':s_('left:4%;top:6%;width:92%'),
       'samfront':g('left:26%;top:2%;width:80%')+s_('left:-6%;top:30%;width:66%'),
       'calm':g('left:-14%;top:4%;width:92%',0)+s_('left:56%;top:38%;width:50%',0),
       'phones':g('left:-14%;top:4%;width:92%',0)+s_('left:52%;top:36%;width:54%',0).replace('</svg>',HP+'</svg>')}[kind]
    return f'<div class="bub" style="{css};width:{size}px;height:{size}px;border-color:{ring};background:{bg}">{b}</div>'
sp=lambda t,c:f'<span style="color:{c}">{t}</span>'
def P(h,css,s=110,font='A'): return f'<div class="tt" style="{css};font-size:{s}px;font-family:{font};line-height:1.1">{h}</div>'
R='right:36px';BLUE='radial-gradient(circle,#3b6fe0,#14245c)';RED='radial-gradient(circle,#ff7a4d,#a11d2f)';PUR='radial-gradient(circle,#a45cff,#371a78)';TEAL='radial-gradient(circle,#38d6bd,#0c5561)';GOLD='radial-gradient(circle,#ffd95c,#c97a12)';PINK='radial-gradient(circle,#ff8ac0,#8c1f63)'
D={
'live':lambda:ph(N(37),1280,0,-60,'brightness(1.25) saturate(1.4)')+f'<div style="position:absolute;left:690px;top:110px;width:480px;height:480px;border-radius:50%;border:9px solid #ffd400;background:#000 url({u(I("yhy3nQBlqX"))}) 48% 50%/660px;box-shadow:0 0 50px #000;filter:brightness(1.12) saturate(1.3)"></div><div class="pill" style="font-size:44px;top:26px">LIVE</div>'+P("WHAT'S THAT<br>"+sp('BRIGHT LIGHT?','#ffd400'),'left:44px;top:120px',104)+bub('point',BL,'#ffd400','hat-ny',260),
'16jMGIDEQeI':lambda:ph(I('BM0LPwCjfs_'),1010,-150,0,'saturate(1.2)')+L('linear-gradient(270deg,#000 34%,transparent 48%)')+P('DID YOU<br>'+sp('SEE IT?!','#ffc45e'),R+';bottom:80px;text-align:right',140)+bub2('shock',R+';top:26px','#fff',BLUE,'hat-ny',290),
'bSwwwpiSvtU':lambda:ph(S('moon-2025-11-04'),700,290,10,'brightness(1.2) contrast(1.1)')+P('WHY','left:50px;top:60px',170)+P(sp('SO BIG?','#7fe3d0'),'right:30px;top:290px',140)+bub2('samfront','left:30px;bottom:26px','#ff4d4d',TEAL,'xmas',290),
'gcyz9KQvwWk':lambda:ph(N(13),1180,50,-10,'brightness(1.25) saturate(1.35)')+P('ACCIDENT... '+sp('OR DESIGN?','#ffd400'),'left:0;right:0;top:36px;text-align:center',118)+bub('boop','left:520px;bottom:16px','#ff9d5c','',222),
'2z-qmNtXEjs':lambda:ph(I('BLsBBBmD94Z'),660,310,-55,'saturate(1.3) brightness(1.1)','transform:rotate(22deg)')+P('HOW MANY<br>'+sp('MOONS?!','#ffc45e'),'left:44px;top:40px',128)+bub2('shock','right:70px;bottom:80px','#ffc45e',PUR,'xmas',280),
'K1uz9p0KlBc':lambda:ph(I('BGkt7W9hlq6'),1330,-25,0,'brightness(1.12) saturate(1.2)')+P("CAN'T "+sp('SLEEP?','#d7e4ff'),'left:44px;top:44px',170)+bub('sleep','left:30px;bottom:26px','#9db8ff','',250),
'KOAz7dTweac':lambda:ph(T_/'src/bh.png',1280,-380,0)+P("WHAT'S<br>"+sp('INSIDE?','#ffb347'),R+';bottom:90px;text-align:right',150)+bub2('shock',R+';top:26px','#ffb347',RED,'',290),
'4EmBU2_bclU':lambda:ph(N(11),1280,0,-560,'saturate(1.3) contrast(1.05) brightness(1.1)')+P('WHO STOLE','left:44px;top:40px',118,'A')+P(sp('THE DAY?','#ffd400'),'right:70px;top:40px',118)+bub2('samfront','left:36px;bottom:30px','#ffd400',GOLD,'xmas',280),
'ap-NsRRmWio':lambda:ph(N(38),1280,0,-118,'brightness(1.55) contrast(1.12) saturate(1.4)')+P('STAR...<br>'+sp('OR PLANET?','#7fe3d0'),'left:44px;top:170px',118,'A')+bub('point','right:40px;top:36px','#ffd400','xmas',270),
'IK71nvnVVcw':lambda:ph(T_/'src/gem.jpg',1560,-10,-695,'brightness(1.25) contrast(1.15) saturate(1.2)')+P('DID YOU<br>'+sp('SEE THAT?!','#7dff6b'),'right:44px;top:50px;text-align:right',128)+bub2('sam','right:250px;bottom:30px','#7dff6b',BLUE,'',280),
'Pan6NiFzE40':lambda:ph(N(31),1360,-60,0,'brightness(1.4) contrast(1.12) saturate(1.3)')+P('CAN YOU FIND '+sp('THE HORSE?','#ffd400'),'left:300px;bottom:50px',92)+bub('point',BL,'#ff6bd6','',250),
'CyWZA5Tt1tg':lambda:'<div style="position:absolute;inset:0;background:#0d1315"></div>'+ph(I('_iQ_lEhlo3'),800,-40,0,'brightness(1.45) contrast(1.3) saturate(1.3)','-webkit-mask-image:linear-gradient(90deg,#000 62%,transparent 98%)')+P("WHAT'S<br>"+sp('THAT RING?','#bfe9ff'),R+';bottom:100px;text-align:right',122)+bub2('shock',R+';top:26px','#bfe9ff',TEAL,'',290),
'cYpg3N5HN9c':lambda:ph(T_/'fr/cYpg3N5HN9c-2.jpg',1340,-30,-46,'brightness(1.5) contrast(1.12)')+P('WHAT '+sp('IS','#ffd400')+' THAT?!','left:330px;bottom:50px',142)+bub2('shock','left:30px;bottom:26px','#fff',PUR,'',280),
'HfRuge5eP-M':lambda:ph(T_/'src/img-2039-r.jpg',1290,-5,-5,'brightness(1.45) contrast(1.15) saturate(1.35)')+P('A HORSE... '+sp('IN SPACE?','#ffd400'),'left:44px;top:36px',112)+bub('boop','left:40px;bottom:30px','#ff6a5c','',270),
'x5egKLOERx0':lambda:'<div style="position:absolute;inset:0;background:#030a17"></div>'+ph(S('moon-2026-02-27'),920,-110,-460,'brightness(1.3) contrast(1.15)','-webkit-mask-image:linear-gradient(90deg,#000 85%,transparent)')+P('STARE FOR<br>'+sp('1 HOUR?!','#7fe3d0'),R+';top:60px;text-align:right',120)+bub2('sam','right:230px;bottom:50px','#7fe3d0',GOLD,'',290),
'FzAn5XpxMPs':lambda:ph(T_/'src/img-2040-r.jpg',1290,-5,-5,'brightness(1.15) contrast(1.08) saturate(1.3)')+P('STARS ARE '+sp('BORN HERE?!','#ffe08a'),'left:300px;bottom:46px',94)+bub2('calm','left:30px;bottom:26px','#ffe08a',BLUE,'',250),
'bpuuPRP05dc':lambda:ph(S('moon-2026-02-23'),1000,340,-620,'brightness(1.15)')+P("WHERE'S THE<br>"+sp('OTHER HALF?','#ffd400'),'left:44px;top:40px',112)+bub2('shock','left:40px;bottom:36px','#ffd400',RED,'',300),
'oc4o9Bo-qDs':lambda:ph(N(44),1280,-190,-50,'brightness(1.5) contrast(1.15) saturate(1.4)')+L('linear-gradient(270deg,#0f0a22 15%,transparent 34%)')+P('A ROSE<br>'+sp('IN SPACE?!','#ffb3cc'),R+';top:60px;text-align:right',130)+bub('boop','right:200px;bottom:44px','#ff5c8a','',290),
'8YrZx1C3Yng':lambda:ph(T_/'fr/8YrZx1C3Yng-1.jpg',1900,-250,-205,'brightness(1.05)')+P('DID YOU<br>'+sp('MISS IT?','#ffd400'),'left:36px;top:50px',104)+bub2('sam','right:36px;top:36px','#c77dff',PINK,'',230),
'woCSJHaObjE':lambda:'<div style="position:absolute;inset:0;background:#2f2766"></div>'+ph(I('BOcmWZcjkv7'),820,-20,-60,'brightness(1.4) contrast(1.2) saturate(1.35)','-webkit-mask-image:linear-gradient(90deg,#000 55%,transparent 99%)')+P('CAUGHT ON<br>'+sp('CAMERA?!','#ffd400'),R+';bottom:100px;text-align:right',124)+bub2('shock',R+';top:26px','#ffd400',PINK,'',290),
'2EmjNpG4HFU':lambda:ph(I('BFe1FbZhlgV'),1900,-300,-640,'brightness(1.35) contrast(1.12) saturate(1.5)')+P('WHICH','left:40px;top:40px',130)+P(sp('NIGHT?','#ff9d5c'),'right:40px;top:40px',124)+bub('point','left:36px;bottom:30px','#ff9d5c','',290),
'zAp8vvgfb5g':lambda:ph(I('CY7xd3xsZxM_1'),1280,0,-70,'brightness(1.15) contrast(1.1) sepia(.25)')+P('WHY THE '+sp('WOLF?','#ffd98a'),'left:330px;bottom:46px',140)+bub2('samfront','left:34px;bottom:28px','#ffd98a',PUR,'',280),
}
T_=pathlib.Path('/home/claude/th')
tail=tail.replace("T/f'out/{k}.jpg'","T_/f'out2/{k}.jpg'").replace("CSS=mb.CSS+","CSS=mb.CSS+'.tt{position:absolute;line-height:1.08;color:#fff;white-space:nowrap;-webkit-text-stroke:18px #060814;paint-order:stroke fill;filter:drop-shadow(0 7px 0 #0008)}.bub{position:absolute;border:9px solid;border-radius:50%;overflow:hidden;box-shadow:0 8px 26px #000c;background:#101a38}.bub svg{width:100%;height:100%;display:block}'+")
exec(tail)
