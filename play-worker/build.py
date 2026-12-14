"""Build dist/worker.js from worker.src.js + ../games-data.js (the stream page uses the same file)."""
import os
d=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(d,'worker.src.js')).read().replace('/*__GAMES__*/',open(os.path.join(d,'..','games-data.js')).read())
os.makedirs(os.path.join(d,'dist'),exist_ok=True);open(os.path.join(d,'dist','worker.js'),'w').write(src);print('ok',len(src))
