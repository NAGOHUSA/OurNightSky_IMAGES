"""Rebuild index.html from index.src.html.
usage: python3 build.py index.html   (reads star data, QR codes and gallery from the current index.html)
Needs: pip install segno  (only to (re)make QR codes)"""
import json,re,sys
old=open(sys.argv[1] if len(sys.argv)>1 else 'index.html').read()
S=re.search(r'const S=(\[\[.*?\]\]);',old,re.S).group(1)
L=re.search(r'const L=(\[\[.*?\]\]);',old,re.S).group(1)
QR=json.loads(re.search(r'const QR=(\{.*?\});\n',old,re.S).group(1))
GAL=re.search(r'const GAL=(\[.*?\]),GB',old,re.S).group(1)

# Southern-sky stars and lines (RA h, Dec deg, mag), added once
EXTRA_S=[['Alpha Centauri',14.660,-60.834,-.27],['Imai',12.252,-58.749,2.79],['Avior',8.375,-59.509,1.86],
         ['Miaplacidus',9.220,-69.717,1.67],['Peacock',20.427,-56.735,1.94],['Atria',16.811,-69.028,1.91]]
EXTRA_L=[['Acrux','Gacrux'],['Mimosa','Imai'],['Alpha Centauri','Hadar']]
for n,ra,de,m in EXTRA_S:
    if f"'{n}'" not in S: S=S[:-1]+f",['{n}',{ra},{de},{m}]]"
for a,b in EXTRA_L:
    if f"['{a}','{b}']" not in L: L=L[:-1]+f",['{a}','{b}']]"

# QR codes (white background, dark modules) for the rotating support card
URLS={'app':'https://apps.apple.com/us/app/our-night-sky-devotionals/id6751737620','play':'https://live.ournightsky.us/play/?s=qr','stk':'https://live.ournightsky.us/stickers/?s=qr','cls':'https://live.ournightsky.us/classroom/?s=qr',
      # Driftwood, Greg's sailing game (scene `driftwood`): App Store, Google Play, website
      'dwios':'https://apps.apple.com/us/app/driftwood-sailing-adventure/id6824701648','dwand':'https://play.google.com/store/apps/details?id=com.nagohcreative.driftwood','dwweb':'https://driftwood.nagohcreative.com',
      # Our Night Sky app (scene `apps`): Google Play, and a page that sends each phone to its own store
      'onsand':'https://play.google.com/store/apps/details?id=com.nagohcreative.ournightsky','appx':'https://live.ournightsky.us/app/?s=qr',
      # "Dedicate tonight's sky" in Greg's Buy Me a Coffee shop (card every 30 minutes)
      'ded':'https://buymeacoffee.com/ournightsky/e/609873',
      # Greg & Sam's shop (scene `shop`, once an hour)
      'shop':'https://live.ournightsky.us/shop/'}
def qr_svg(url,err='m'):
    import segno
    q=segno.make(url,error=err,boost_error=False);m=q.matrix;n=len(m)+4
    d=''.join(f'M{x+2},{y+2}h1v1h-1z' for y,row in enumerate(m) for x,v in enumerate(row) if v)
    return f'<svg viewBox="0 0 {n} {n}" shape-rendering="crispEdges"><rect width="{n}" height="{n}" fill="#fff"/><path d="{d}" fill="#04060c"/></svg>'
for k,u in URLS.items():
    QR[k]=qr_svg(u,'l' if k=='ded' else 'm')   # always rebuilt, so a changed URL can never leave a stale code on screen

src=open('index.src.html').read()
CHAT=open('chatfilter.json').read()
import time as _t
BUILD=str(int(_t.time()))
open('version.js','w').write("window.ONS_BUILD='"+BUILD+"';\n")
_fj=open('fun/data.js').read()+open('fun/fun.js').read()+open('fun/fun2.js').read()+open('fun/ny.js').read()+open('fun/earth-map.js').read()+open('fun/earth.js').read()+open('fun/planets.js').read()+open('fun/cases.js').read()+open('fun/lapse.js').read()+open('fun/lessons.js').read()+open('fun/shop.js').read()+open('fun/mx.js').read()+open('fun/grow.js').read()+open('fun/calm.js').read();src=src.replace('__FUN_HTML__',open('fun/fun.html').read()+open('fun/fun2.html').read()+open('fun/ny.html').read()+open('fun/earth.html').read()+open('fun/planets.html').read()+open('fun/cases.html').read()+open('fun/lapse.html').read()+open('fun/lessons.html').read()+open('fun/shop.html').read()+open('fun/grow.html').read()).replace('__FUN_JS__',_fj).replace('__FUN_CSS__',open('fun/fun.css').read()+open('fun/fun2.css').read()+open('fun/ny.css').read()+open('fun/earth.css').read()+open('fun/planets.css').read()+open('fun/cases.css').read()+open('fun/lapse.css').read()+open('fun/lessons.css').read()+open('fun/shop.css').read()+open('fun/mx.css').read()+open('fun/grow.css').read())   # eight fun things (fun/)
src=src.replace('__TV_CSS__',open('tv.css').read()+open('fun/calm.css').read())   # the TV layout: one grid for every screen
import re as _re
def _svg(f,pre):
    t=open(f).read();t=_re.sub(r'id="([^"]+)"',lambda m:f'id="{pre}{m.group(1)}"',t);t=_re.sub(r'url\(#([^)]+)\)',lambda m:f'url(#{pre}{m.group(1)})',t)
    return _re.sub(r' width="\d+" height="\d+"','',t,count=1)
src=src.replace('__SAM_SVG__',_svg('chars/sam.svg','sam_')).replace('__GREG_SVG__',_svg('chars/greg.svg','greg_')).replace('__CAM_SVG__',_svg('chars/cam.svg','cam_')).replace('__SAM_SVG2__',_svg('chars/sam.svg','st_')).replace('__SAM_SVG3__',_svg('chars/sam.svg','nws_')).replace('__GREG_SVG2__',_svg('chars/greg.svg','nwg_')).replace('__SAM_SVG4__',_svg('chars/sam.svg','bks_')).replace('__GREG_SVG3__',_svg('chars/greg.svg','bkg_')).replace('__SAM_SVG5__',_svg('chars/sam.svg','wxs_')).replace('__SAM_MX__',_svg('chars/sam.svg','mxs_')).replace('__CAM_LINES__',open('chars/lines.js').read()).replace('__FIELD_SVG__',open('chars/field.svg').read())
src=src.replace('__SEESTAR__',open('gallery/seestar.json').read()).replace('__INSTA__',open('gallery/instagram.json').read()).replace('__GAMES__',open('games-data.js').read()+'\n'+open('sched-data.js').read()+'\n;\n'+open('sky-events.js').read()).replace('__MYSTERY__',open('mystery-data.js').read()).replace('__CLASSROOM__',open('classroom-data.js').read()).replace('__BUILD__',BUILD).replace('__CHATFILTER__',CHAT).replace('__STARS__',S).replace('__LINES__',L).replace('__QRS__',json.dumps(QR)).replace('__GALLERY__',GAL)
src=src.replace('__SKYCAL_CSS__',open('sky-events-view.css').read()).replace('__SKYCAL_JS__',open('sky-events-view.js').read())
open('index.new.html','w').write(src)
print('ok',len(src),'-> index.new.html (check it, then rename to index.html)')
