#!/usr/bin/env python3
"""Breaking Sky News: puts one of Greg's own photos on the live stream right away, with Greg & Sam.
usage: python3 breaking/make_breaking.py event.json photo1.jpg [photo2.jpg ...] [clip.mov]     (needs: pip install pillow, ffmpeg for a clip)
       python3 breaking/make_breaking.py --off        (takes it off the air)
Then commit and push breaking/. No page build: the page looks at breaking.js every 20 seconds.
event.json: {"headline","text","lines":[["s","..."],["g","..."]], "shot":"2026-12-20 20:50" (Eastern, when the photo was taken),
             "hours":4 (time on air, 0.5 to 12), "every":12 (minutes between showings, 8 to 60),
             "after":"A giant halo around the Moon"   title once the breaking run is over: the photos then join the gallery for good (archive.js),
             "after_video":"...", "shot_video":"2026-12-20 21:07"   only with a clip (at most one, 3 to 20 s; it joins "Caught on camera")}"""
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys
import zoneinfo

from PIL import Image, ImageFilter, ImageOps

HERE = pathlib.Path(__file__).resolve().parent
ET = zoneinfo.ZoneInfo('America/New_York')
W, H = 1056, 594


def picture(p):
    """The whole photo, never stretched, cropped or enlarged; the rest of the frame is a dark blurred copy. Drops EXIF (location)."""
    im = ImageOps.exif_transpose(Image.open(p)).convert('RGB')
    bg = ImageOps.fit(im, (W // 4, H // 4)).filter(ImageFilter.GaussianBlur(9)).resize((W, H)).point(lambda v: int(v * .55))
    im.thumbnail((W, H), Image.LANCZOS)
    bg.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    return bg


def main():
    out = HERE / 'breaking.js'
    if sys.argv[1:] == ['--off']:
        out.write_text('window.ONS_BREAK=null;\n')
        return print('off the air (after you push)')
    d, photos = json.loads(pathlib.Path(sys.argv[1]).read_text()), sys.argv[2:]
    clips = [p for p in photos if p.lower().endswith(('.mov', '.mp4', '.m4v'))]
    photos = [p for p in photos if p not in clips]
    now, err = dt.datetime.now(ET), []
    cf = json.loads((HERE.parent / 'chatfilter.json').read_text())
    bad = re.compile(r'\b(' + '|'.join(map(re.escape, cf['exact'])) + r')\b', re.I)

    def check(k, t, m):
        if not 0 < len(t) <= m:
            err.append(f'{k}: must be 1 to {m} characters (now {len(t)})')
        if re.search('[–—<>]', t):
            err.append(f'{k}: no long dashes and no < or >')
        if bad.search(t):
            err.append(f'{k}: blocked word')
    check('headline', d['headline'], 48)
    check('text', d['text'], 165)
    if not 3 <= len(d['lines']) <= 9 or {w for w, _ in d['lines']} != {'g', 's'}:
        err.append('lines: 3 to 9, from both Greg (g) and Sam (s)')
    for n, (_, t) in enumerate(d['lines'], 1):
        check(f'line {n}', t, 125)
    if not 1 <= len(photos) <= 4:
        err.append('1 to 4 photos')
    shot = dt.datetime.strptime(d['shot'], '%Y-%m-%d %H:%M').replace(tzinfo=ET)
    if not dt.timedelta(minutes=-5) <= now - shot <= dt.timedelta(hours=24):
        err.append('shot: must be within the last 24 hours, or it is not breaking news')
    hours, every = d.get('hours', 4), d.get('every', 12)
    if not .5 <= hours <= 12 or not 8 <= every <= 60:
        err.append('hours must be 0.5 to 12, every 8 to 60')
    check('after', d.get('after', ''), 60)
    vshot = None
    if clips:
        check('after_video', d.get('after_video', ''), 60)
        vshot = dt.datetime.strptime(d['shot_video'], '%Y-%m-%d %H:%M').replace(tzinfo=ET)
        sec = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', clips[0]], text=True))
        if len(clips) > 1 or not 3 <= sec <= 20:
            err.append(f'one clip of 3 to 20 seconds (now {len(clips)}, {sec:.0f} s)')
    if err:
        sys.exit('NOT made, nothing changed:\n- ' + '\n- '.join(err))
    eid, pics = f'{now:%Y%m%d-%H%M%S}', [picture(p) for p in photos]
    names = [f'breaking/{eid}-{n}.jpg' for n in range(1, len(pics) + 1)]
    for f, im in zip(names, pics):
        im.save(HERE.parent / f, 'JPEG', quality=86)
    # the photos again without the dark frame, for the gallery later
    gal = [f'breaking/{eid}-g{n}.jpg' for n in range(1, len(pics) + 1)]
    for f, p in zip(gal, photos):
        im = ImageOps.exif_transpose(Image.open(p)).convert('RGB')
        im.thumbnail((1040, 1000), Image.LANCZOS)
        im.save(HERE.parent / f, 'JPEG', quality=86)
    vid = f'breaking/{eid}.mp4' if clips else None
    if vid:   # no sound, no location data
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', clips[0], '-an', '-map_metadata', '-1', '-vf', "scale='min(1280,iw)':-2,fps=24", '-c:v', 'libx264', '-preset', 'slow',
                        '-crf', '23', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(HERE.parent / vid)], check=True)
    ms = lambda t: int(t.timestamp() * 1000)
    js = {'id': eid, 'until': ms(now + dt.timedelta(hours=hours)), 'every': every, 'shot': ms(shot), 'img': names,
          'headline': d['headline'], 'text': d['text'], 'lines': d['lines']}
    if vid:
        js['vid'] = {'f': vid, 'shot': ms(vshot)}
    arc = HERE / 'archive.js'
    old = json.loads(arc.read_text()[len('window.ONS_BRKS='):].rstrip(';\n')) if arc.exists() else []
    old.append({'id': eid, 'from': js['until'], 'date': f'{shot:%b} {shot.day}, {shot.year}', 'title': d['after'], 'img': gal, 'vid': vid, 'vtitle': d.get('after_video')})
    arc.write_text('window.ONS_BRKS=' + json.dumps(old, ensure_ascii=False) + ';\n')
    out.write_text('window.ONS_BREAK=' + json.dumps(js, ensure_ascii=False) + ';\n')
    with (HERE / 'history.tsv').open('a') as h:
        h.write(f"{now:%Y-%m-%d %H:%M}\t{eid}\t{d['headline']}\n")
    print('ready:', d['headline'], '| on air until', f'{now + dt.timedelta(hours=hours):%a %-I:%M %p ET}', '| now commit and push breaking/')


main()
