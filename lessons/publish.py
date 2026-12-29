#!/usr/bin/env python3
"""Puts a finished lesson on the list that the live stream AND live.ournightsky.us/lessons read.
usage: python3 lessons/publish.py lessons/<file>.js <lesson>.mp4            adds or refreshes the lesson (makes the silent 720p stream clip)
       python3 lessons/publish.py lessons/<file>.js --yt <youtube id>       adds its YouTube id (the website shows a lesson only once it has one)
       python3 lessons/publish.py <lesson>.mp4 --upload <copy>.mp4          makes the copy for YouTube, under 3.6 MB (Chrome's upload limit is about 3.8 MB)
A lesson appears by itself at 7:00 AM Eastern on its date. The stream keeps the newest 8 clips; the website keeps every lesson."""
import datetime, json, os, pathlib, re, subprocess, sys
from zoneinfo import ZoneInfo
D = pathlib.Path(__file__).resolve().parent
KEEP = 8


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *map(str, a)], check=True, env={**os.environ, 'SVT_LOG': '1'})


if '--upload' in sys.argv:
    src, out = sys.argv[1], pathlib.Path(sys.argv[3])
    for crf in (42, 46, 50, 55):
        ff('-i', src, '-c:v', 'libsvtav1', '-preset', 9, '-svtav1-params', 'tune=0', '-crf', crf, '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '80k', '-movflags', '+faststart', out)
        if out.stat().st_size < 3_600_000:
            break
    print(out, crf, out.stat().st_size); sys.exit()
f = pathlib.Path(sys.argv[1]); slug = f.stem; date = slug[:10]
F = D / 'feed.json'; L = json.loads(F.read_text())['lessons'] if F.exists() else []
x = next((l for l in L if l['slug'] == slug), None) or {'slug': slug, 'date': date}
if '--yt' in sys.argv:
    assert 'title' in x, 'add the lesson first'
    x['yt'] = sys.argv[sys.argv.index('--yt') + 1]; assert re.fullmatch(r'[\w-]{11}', x['yt'])
else:
    js = f.read_text().replace('const LESSON', 'globalThis.LESSON', 1)
    J = json.loads(subprocess.run(['node', '-e', js + ';console.log(JSON.stringify(LESSON))'], capture_output=True, text=True, check=True).stdout)
    for k in ('about', 'idea', 'tryit'):
        assert J.get(k) and not re.search('[–—]', J[k]), f'{k} is missing or has a long dash'
    (D / 'video').mkdir(exist_ok=True); clip = D / 'video' / f'{slug}.mp4'
    ff('-i', sys.argv[2], '-an', '-vf', 'scale=1280:720:flags=lanczos', '-c:v', 'libx264', '-preset', 'veryslow', '-tune', 'animation', '-crf', 27, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', clip)
    sec = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(clip)], text=True))
    at = datetime.datetime.fromisoformat(date + 'T07:00').replace(tzinfo=ZoneInfo('America/New_York'))
    x.update(title=J['title'], about=J['about'], idea=J['idea'], tryit=J['tryit'], at=int(at.timestamp() * 1000), sec=round(sec, 1), clip=clip.name,
             ask={**J['ask']}, script=[[b['who'], b['text']] for b in J['beats'] if b.get('text')])
L = sorted([l for l in L if l['slug'] != slug] + [x], key=lambda l: l['date'], reverse=True)
for l in L[KEEP:]:                       # old clips leave the stream (and the repo), the lesson stays on the website
    if l.pop('clip', None):
        (D / 'video' / f"{l['slug']}.mp4").unlink(missing_ok=True)
F.write_text(json.dumps({'lessons': L}, ensure_ascii=False, indent=1) + '\n')
(D / 'feed.js').write_text('window.ONS_LESSONS=' + json.dumps([{k: l[k] for k in ('date', 'title', 'at', 'sec', 'clip') if k in l} for l in L[:KEEP]], ensure_ascii=False) + ';\n')
print(slug, 'on the list;', len(L), 'lessons', x.get('yt', 'no YouTube id yet'))
