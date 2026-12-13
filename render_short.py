#!/usr/bin/env python3
"""Render a vertical 'Tonight's sky' Short: sky time-lapse from evening to dawn.
usage: render_short.py YYYY-MM-DD out.mp4 [page_url]   (date = the evening, Eastern time)"""
import asyncio,subprocess,sys,os,tempfile,datetime as dt
from playwright.async_api import async_playwright
date=sys.argv[1];out=sys.argv[2];url=sys.argv[3] if len(sys.argv)>3 else 'http://127.0.0.1:8090/index.html'
FPS=30;SEC=40;HOLD=2
y,m,d=map(int,date.split('-'))
start=dt.datetime(y,m,d,23,30,tzinfo=dt.timezone.utc)   # 6:30 PM Eastern
end=start+dt.timedelta(hours=12)                        # 6:30 AM Eastern
async def main(tmp):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.goto(url+('&' if '?' in url else '?')+'mode=short');await pg.wait_for_function('window.READY===true',timeout=30000)
        await pg.evaluate(f'shortSetup({int(start.timestamp()*1000)})');await pg.wait_for_timeout(1500)
        n=FPS*SEC;frames=[0]*(FPS*HOLD)+list(range(n))+[n-1]*(FPS*HOLD)
        for i,k in enumerate(frames):
            ms=start.timestamp()*1000+(end-start).total_seconds()*1000*k/(n-1)
            await pg.evaluate(f'renderAt({ms},{i*1000/FPS})')
            await pg.screenshot(path=f'{tmp}/f{i:05d}.jpg',type='jpeg',quality=88)
        await b.close()
        return len(frames)
tmp=tempfile.mkdtemp();cnt=asyncio.run(main(tmp));dur=cnt/FPS
music=os.path.join(os.path.dirname(os.path.abspath(__file__)),'ambient.mp3')
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',f'{tmp}/f%05d.jpg','-ss','30','-i',music,'-t',f'{dur}',
 '-af',f'afade=t=in:d=1.5,afade=t=out:st={dur-2}:d=2','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',out],check=True)
print('wrote',out,f'{dur:.1f}s')
