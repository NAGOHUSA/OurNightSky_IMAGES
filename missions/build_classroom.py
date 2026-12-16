"""Build the Classroom Sky Crew printables: python3 missions/build_classroom.py  (needs playwright + Chrome)
Writes missions/classroom-quick-start.pdf and missions/sky-crew-certificate.pdf from the two .src.html files (the cam picture is inlined)."""
import asyncio,os,re
from playwright.async_api import async_playwright
d=os.path.dirname(os.path.abspath(__file__))
cam=open(os.path.join(d,'..','chars','cam.svg')).read()
cam=re.sub(r'animation:[^;}]*','animation:none',cam)   # still picture for print
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
        for name,land in (('classroom-quick-start',False),('sky-crew-certificate',True)):
            html=open(os.path.join(d,name+'.src.html')).read().replace('__CAM__',cam)
            pg=await b.new_page();await pg.set_content(html,wait_until='load')
            await pg.pdf(path=os.path.join(d,name+'.pdf'),format='Letter',landscape=land,print_background=True,margin={'top':'0','bottom':'0','left':'0','right':'0'})
            print('ok',name)
        await b.close()
asyncio.run(main())
