import asyncio,base64,importlib.util,pathlib,sys
from playwright.async_api import async_playwright
O=pathlib.Path('/home/claude/ons');M=pathlib.Path('/home/claude/onsmain/images');T=pathlib.Path('/home/claude/th')
sys.argv=['x'];sp=importlib.util.spec_from_file_location('mb',O/'thumbs/make_bold.py');mb=importlib.util.module_from_spec(sp);sp.loader.exec_module(mb)
def u(p): p=pathlib.Path(p);return f"data:image/{'png' if p.suffix=='.png' else 'jpeg'};base64,"+base64.b64encode(p.read_bytes()).decode()
N=lambda i:M/f'night-sky- ({i}).jpg';I=lambda n:O/f'gallery/instagram/{n}.jpg';S=lambda n:O/f'gallery/seestar/{n}.jpg'
def ph(p,w,x,y,f='',e=''): return f'<img src="{u(p)}" style="position:absolute;width:{w}px;left:{x}px;top:{y}px;filter:{f or "none"};{e}">'
def tx(t,css,size,font='A',c='#fff',sw=16): return f'<div class="w" style="font-family:{font};font-weight:{700 if font=='S' else 400};font-size:{size}px;color:{c};-webkit-text-stroke:{sw}px #060814;{css}">{t}</div>'
pair=lambda x,b,s=1,h='':mb.art('greg',f'left:{x}px;bottom:{b}px;width:{int(200*s)}px',0,h)+mb.art('sam',f'left:{x+int(185*s)}px;bottom:{b}px;width:{int(130*s)}px',0,h)
sam=lambda css,h='':mb.art('sam',css,0,h)
L=lambda css:f'<div style="position:absolute;inset:0;background:{css}"></div>'
D={
'live':lambda:ph(I('yhy3nQBlqX'),1500,170,-370,'brightness(1.12) contrast(1.12) saturate(1.45)')+'<div class="pill">LIVE</div>'+tx('LOOK UP','left:44px;top:150px',170)+pair(50,-30,1.15,'hat-ny'),
'16jMGIDEQeI':lambda:ph(I('BM0LPwCjfs_'),1280,0,-95,'saturate(1.25) contrast(1.05)')+tx('SEE IT?','right:50px;top:36px',150,'P','#fff',18),
'bSwwwpiSvtU':lambda:ph(S('moon-2025-11-04'),1010,140,-130,'brightness(1.2) contrast(1.1)')+'<div style="position:absolute;left:-200px;right:-200px;top:610px;height:600px;border-radius:50%;background:#02040a"></div>'+pair(480,62,.9),
'gcyz9KQvwWk':lambda:ph(N(13),1300,-10,-70,'brightness(1.2) saturate(1.35)')+tx('BY DESIGN?','left:0;right:0;text-align:center;top:530px',130,'P','#fff',0),
'2z-qmNtXEjs':lambda:ph(I('BLsBBBmD94Z'),1010,-930,900,'saturate(1.3)','transform:none')+ph(I('BLsBBBmD94Z'),900,190,-190,'saturate(1.35) brightness(1.1)','transform:rotate(28deg)')+tx('IT\'S<br>COMING','left:50px;top:40px',130,'A','#ffd98a'),
'K1uz9p0KlBc':lambda:ph(I('BE5r3YEhlgm'),1280,0,-690,'brightness(1.25) saturate(1.25)')+tx('Be still','left:70px;top:60px',170,'S','#fff',0),
'KOAz7dTweac':lambda:ph(T/'src/bh.png',1280,0,0)+tx('NO WAY<br>OUT','left:44px;bottom:30px',150,'A','#fff'),
'4EmBU2_bclU':lambda:ph(N(11),1280,0,-540,'saturate(1.3) contrast(1.08) brightness(1.12)'),
'ap-NsRRmWio':lambda:ph(N(38),1300,-10,-120,'brightness(1.6) contrast(1.15) saturate(1.45)')+tx('REAL?','left:60px;top:200px',170,'P','#fff',14),
'IK71nvnVVcw':lambda:ph(T/'src/gem.jpg',3000,0,-1960,'brightness(1.3) contrast(1.15) saturate(1.2)')+tx('RIGHT<br>THERE','right:60px;top:60px;text-align:right',170,'A','#7dff6b'),
'Pan6NiFzE40':lambda:ph(N(31),1360,-20,0,'brightness(1.4) contrast(1.15) saturate(1.35)')+tx('LOOK<br>CLOSER','right:50px;bottom:110px;text-align:right',105,'P'),
'CyWZA5Tt1tg':lambda:ph(I('_iQ_lEhlo3'),1280,0,-270,'brightness(1.4) contrast(1.4) saturate(1.3)')+tx('IT\'S<br>ICE','right:50px;top:60px;text-align:right',170,'A','#bfe9ff'),
'cYpg3N5HN9c':lambda:ph(T/'fr/cYpg3N5HN9c-2.jpg',1560,-110,-190,'brightness(1.5) contrast(1.15)'),
'HfRuge5eP-M':lambda:ph(S('img-2039'),2000,-250,-1210,'brightness(1.45) contrast(1.2) saturate(1.4)')+tx('SEE THE<br>HORSE?','left:44px;bottom:40px',110,'P'),
'x5egKLOERx0':lambda:ph(S('moon-2026-02-27'),1500,-120,-1010,'brightness(1.3) contrast(1.15)'),
'FzAn5XpxMPs':lambda:ph(S('img-2040'),1280,0,-330,'brightness(1.2) contrast(1.1) saturate(1.35)'),
'bpuuPRP05dc':lambda:ph(S('moon-2026-02-23'),1500,20,-1010,'brightness(1.15)')+tx('90 MINUTES','left:50px;top:50px',120,'A','#fff'),
'oc4o9Bo-qDs':lambda:ph(N(44),1560,-140,-130,'brightness(1.5) contrast(1.2) saturate(1.5)')+tx('A ROSE<br>IN SPACE','left:44px;bottom:30px',105,'S','#fff',0),
'8YrZx1C3Yng':lambda:ph(T/'fr/8YrZx1C3Yng-1.jpg',2700,-710,-420,'brightness(1.05)'),
'woCSJHaObjE':lambda:ph(I('BOcmWZcjkv7'),1500,-215,-60,'brightness(1.35) contrast(1.25) saturate(1.4)')+tx('GOT ONE!','left:44px;bottom:34px',150,'A','#ffd400'),
'2EmjNpG4HFU':lambda:ph(I('BFe1FbZhlgV'),2300,-420,-800,'brightness(1.3) contrast(1.15) saturate(1.5)')+tx('SEE ITS<br>MOON?','left:40px;top:40px',95,'P'),
'zAp8vvgfb5g':lambda:ph(I('CY7xd3xsZxM_1'),1700,-240,-230,'brightness(1.1) contrast(1.12) sepia(.25)'),
}
F='/usr/share/fonts/truetype/google-fonts/ofl/'
import glob
def ff(n,pat):
    p=sorted(glob.glob(F+pat));return f"@font-face{{font-family:{n};src:url(data:font/ttf;base64,{base64.b64encode(open(p[0],'rb').read()).decode()})}}" if p else print('nofont',n) or ''
CSS=mb.CSS+ff('P','archivoblack/*.ttf')+ff('S','../Lora-Italic-Variable.ttf').replace('font-family:S','font-family:S;font-weight:400 700')+'body{background:#000!important}.w{position:absolute;line-height:1.02;paint-order:stroke fill;filter:drop-shadow(0 6px 14px #000b);white-space:nowrap}'
async def go(ks):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');g=await b.new_page(viewport={'width':1280,'height':720})
        for k in ks:
            await g.set_content(f'<meta charset=utf-8><style>{CSS}</style>{D[k]()}',wait_until='load');await g.evaluate('document.fonts.ready');await g.wait_for_timeout(250)
            await g.screenshot(path=str(T/f'out/{k}.jpg'),type='jpeg',quality=92)
        await b.close()
import os
asyncio.run(go(os.environ.get('K','').split() or list(D)))
