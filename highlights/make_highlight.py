#!/usr/bin/env python3
"""Night highlight video for Our Night Sky: BUILD ONLY, never uploads anything.

Turns one night's meteor clips from Greg's sky camera (and/or telescope captures) into a dated 5 to 15 minute video,
with a title card, a slow-motion replay of each meteor, chapter cards, and a slot for Greg's narration.

  python3 highlights/make_highlight.py --date 2026-11-15 [--clips DIR ...] [--out DIR] [--narration greg.wav]
         [--event "Leonids"] [--target 420] [--dry]

--clips   folders (or files) to look in. Default: ~/Movies/OurNightSkyStream/meteors and this repo's meteors/.
          Clips whose name holds the date (meteor-2026-11-15-0415.mp4) belong to that night; a clip recorded after
          midnight counts for the evening before. Pictures (.jpg/.png) count as telescope captures.
--narration  Greg's voice track. Without it the video gets a silent track and narration-slot.txt says where the voice goes.
--dry     only list the clips and the plan.

Writes to OUT (default highlights/out/<date>/, not committed):
  highlight-<date>.mp4, chapters.txt, title.txt, description.txt, thumbnail-concept.txt, thumbnail-draft.jpg,
  narration-slot.txt, plan.json
Needs only ffmpeg and ffprobe (Python 3.9 or newer). Runs "nice" so it stays polite on a busy machine; meant for the Mac, not the stream server.
"""
import argparse
import datetime as dt
import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
LIVE = 'https://www.youtube.com/@ournightskyus/live'
APP = 'https://apps.apple.com/us/app/our-night-sky-devotionals/id6751737620'
PLAY = 'https://live.ournightsky.us/play'
SUPPORT = 'https://buymeacoffee.com/ournightsky'
SHOP = 'https://live.ournightsky.us/shop/'
DISCORD = 'https://discord.gg/MkpgCucFbf'
DISCORD_AGE = 'Family-friendly community, ages 13+. New members agree to our house rules and tap verify to join the chat.'
W, H, FPS = 1280, 720, 24
SLOW = 0.35            # slow-motion replay speed, the same as the stream page
MIN_LEN, MAX_LEN = 300, 900
VIDEO = {'.mp4', '.mov', '.m4v'}
IMAGE = {'.jpg', '.jpeg', '.png'}
OLD = re.compile(r'^meteor-\d\d\.mp4$')   # older processed clips, out of the stream rotation (meteors.js)


def run(cmd, **kw):
    return subprocess.run(['nice', '-n', '15'] + cmd, check=True, stdin=subprocess.DEVNULL, **kw)


def duration(f):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                         capture_output=True, text=True).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return 0.0


def clip_night(name):
    """(night date, time) from names like meteor-2026-11-15-0415.mp4; after midnight counts for the evening before."""
    m = re.search(r'(20\d\d)-(\d\d)-(\d\d)[-_](\d\d)(\d\d)', name)
    if not m:
        return None, None
    y, mo, d, hh, mm = map(int, m.groups())
    try:
        t = dt.datetime(y, mo, d, hh, mm)
    except ValueError:
        return None, None
    night = t.date() - dt.timedelta(days=1) if hh < 12 else t.date()
    return night, t


def meteor_info():
    """Entries from meteors.js, by file name (file, date, title)."""
    info = {}
    try:
        text = (ROOT / 'meteors' / 'meteors.js').read_text()
        for obj in re.findall(r'\{[^{}]*\}', text[text.index('window.METEORS'):]):
            f = re.search(r'"file"\s*:\s*"([^"]+)"', obj)
            if not f:
                continue
            d = re.search(r'"date"\s*:\s*"([^"]+)"', obj)
            ti = re.search(r'"title"\s*:\s*"([^"]+)"', obj)
            info[f.group(1)] = {'date': d.group(1) if d else None, 'title': ti.group(1) if ti else ''}
    except Exception:
        pass
    return info


def listed_night(entry):
    """Night from a meteors.js date such as 'Nov 15, 2026'. The list gives the calendar day, so a morning clip is taken as
    the night before only when the file name carries the hour."""
    try:
        return dt.datetime.strptime(entry.get('date') or '', '%b %d, %Y').date()
    except ValueError:
        return None


def gather(paths, night, include_old=False, collection=False, info=None):
    files = []
    for p in paths:
        p = pathlib.Path(p).expanduser()
        if p.is_file():
            files.append(p)
        elif p.is_dir():
            files += sorted(x for x in p.iterdir() if x.suffix.lower() in VIDEO | IMAGE)
    seen, out = set(), []
    for f in files:
        key = f.name.lower()
        if key in seen or (OLD.match(f.name) and not include_old):
            continue
        n, t = clip_night(f.name)
        if n is None and info and f.name in info:
            n = listed_night(info[f.name])
        if collection:
            if not f.name.lower().startswith('meteor') and f.suffix.lower() not in IMAGE:
                continue   # a collection is meteors (and telescope pictures), not time-lapses or other clips
        elif n != night:
            continue
        seen.add(key)
        out.append({'file': f, 'time': t, 'image': f.suffix.lower() in IMAGE})
    out.sort(key=lambda c: (c['time'] or dt.datetime.min, c['file'].name))
    return out


def yt_len(t):
    return len(t.encode('utf-16-le')) // 2


def make_title(night, meteors, scopes, event, collection=False):
    d = f'{night:%b} {night.day}'
    if collection:
        c = f'{meteors} Meteors Caught on Our Sky Camera ☄️ Best Of'
        return c if yt_len(c) <= 60 else 'Meteors Caught on Our Sky Camera ☄️'
    if event:
        cands = [f'{event} Meteors Caught on Camera, {d} ☄️', f'{event} Meteors, {d} ☄️ Night Sky Highlights']
    elif meteors and scopes:
        cands = [f'Meteors and Telescope Views, {d} ☄️🔭', f'Night Sky Highlights, {d} ☄️']
    elif scopes:
        cands = [f'Through Greg\'s Telescope, {d} 🔭 Night Sky Highlights', f'Telescope Night, {d} 🔭']
    else:
        n = f'{meteors} Meteors' if meteors > 1 else 'A Meteor'
        cands = [f'{n} Caught on Our Sky Camera, {d} ☄️', f'Meteors Caught on Camera, {d} ☄️', f'Night Sky Highlights, {d} ☄️']
    for c in cands:
        if yt_len(c) <= 60:
            return c
    return cands[-1][:60]


SWIFT = HERE / 'draw_text.swift'   # Mac fallback: draws the card text with AppKit when ffmpeg has no drawtext filter
_DRAWTEXT = None


def have_drawtext():
    global _DRAWTEXT
    if _DRAWTEXT is None:
        out = subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True).stdout
        _DRAWTEXT = ' drawtext ' in out
    return _DRAWTEXT


FONT = ROOT / 'thumbs' / 'replay' / 'Anton-Regular.ttf'   # Anton, SIL Open Font License (thumbs/replay/Anton-OFL.txt)


def dt_text(text):
    """Escape text for ffmpeg drawtext (textfile=...)."""
    return text.replace('\\', '').replace('%', '\\%')


def draw(text, size, y, color='white', border=6):
    f = TMPDIR / f'txt{abs(hash((text, size, y)))}.txt'
    f.write_text(dt_text(text))
    return (f"drawtext=fontfile='{FONT}':textfile='{f}':fontsize={size}:fontcolor={color}:borderw={border}:"
            f"bordercolor=0x060814:x=(w-text_w)/2:y={y}")


def card(path, lines, sub='', bg=None):
    """A 1280x720 card: Greg's picture darkened (or plain night blue), the Our Night Sky name, big lines. Uses ffmpeg only."""
    if not have_drawtext():
        return card_swift(path, lines, sub, bg)
    chain = []
    y = 250
    for i, line in enumerate(lines):
        chain.append(draw(line, 110 if i == 0 else 72, y))
        y += 130 if i == 0 else 90
    if sub:
        chain.append(draw(sub, 40, y + 20, '0x7FE3D0', 4))
    text = ','.join(chain)
    name = ROOT / 'brand' / 'name.png'
    if bg and pathlib.Path(bg).exists():
        inputs = ['-i', str(bg)]
        base = f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},eq=brightness=-0.22:saturation=0.9[b0]' 
    else:
        inputs = ['-f', 'lavfi', '-i', f'color=c=0x060814:s={W}x{H}']
        base = '[0:v]null[b0]'
    if name.exists():
        fc = f'{base};[1:v]scale=360:-1[nm];[b0][nm]overlay=(W-w)/2:70[b1];[b1]{text}[o]'
        inputs += ['-i', str(name)]
    else:
        fc = f'{base};[b0]{text}[o]'
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', fc, '-map', '[o]', '-frames:v', '1', '-q:v', '2', str(path)])


def card_swift(path, lines, sub='', bg=None):
    """Same card as card(), drawn by highlights/draw_text.swift (macOS AppKit) and saved as JPEG."""
    spec, y = [], 250
    for i, line in enumerate(lines):
        spec.append(f"{line}|{110 if i == 0 else 72}|{y}|white")
        y += 130 if i == 0 else 90
    if sub:
        spec.append(f'{sub}|40|{y + 20}|7FE3D0')
    png = pathlib.Path(str(path) + '.png')
    name = ROOT / 'brand' / 'name.png'
    run(['swift', str(SWIFT), 'card', str(png), str(bg) if bg and pathlib.Path(bg).exists() else '-',
         str(name) if name.exists() else '-', ';'.join(spec)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    run(['ffmpeg', '-v', 'error', '-y', '-i', str(png), '-q:v', '2', str(path)])
    if png.exists():
        png.unlink()


def label_png(path, text):
    if not have_drawtext():
        run(['swift', str(SWIFT), 'label', str(path), text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return
    """A small caption box, drawn as a transparent PNG with ffmpeg drawtext."""
    f = TMPDIR / (pathlib.Path(path).stem + '-label.txt')
    f.write_text(dt_text(text))
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=black@0.0:s=900x64,format=rgba', '-vf',
         f"drawtext=fontfile='{FONT}':textfile='{f}':fontsize=38:fontcolor=white:box=1:boxcolor=0x040814@0.75:boxborderw=14:x=14:y=(h-text_h)/2,"
         f"crop=iw:ih:0:0,format=rgba",
         '-frames:v', '1', str(path)])


TMPDIR = pathlib.Path(tempfile.mkdtemp(prefix='ons-highlight-text-'))


ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', str(FPS),
       '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-ac', '2', '-video_track_timescale', '24000']
FIT = f'scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={FPS},format=yuv420p'


def still_segment(img, seconds, out):
    run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-t', f'{seconds}', '-i', str(img),
         '-f', 'lavfi', '-t', f'{seconds}', '-i', 'anullsrc=r=48000:cl=stereo',
         '-vf', f'{FIT},fade=in:st=0:d=0.4,fade=out:st={max(0, seconds - 0.4)}:d=0.4', '-shortest', *ENC, str(out)])


def clip_segment(src, out, slow=False, label=None, hold=0.0, image=False):
    """One clip (or picture) as a segment, optionally slowed down, with a small label and a frozen last frame."""
    inputs, filters = [], []
    if image:
        inputs += ['-loop', '1', '-framerate', str(FPS), '-t', '8', '-i', str(src)]
        vf = f'{FIT}'
    else:
        inputs += ['-i', str(src)]
        vf = (f'setpts=(PTS-STARTPTS)/{SLOW},' if slow else '') + FIT
    if hold:
        vf += f',tpad=stop_mode=clone:stop_duration={hold:.2f}'
    vf += ',fade=in:st=0:d=0.25'
    filters.append(f'[0:v]{vf}[v0]')
    n = 1
    if label:
        inputs += ['-i', str(label)]
        filters.append(f'[v0][1:v]overlay=40:H-h-40[v1]')
        vout = '[v1]'
        n = 2
    else:
        vout = '[v0]'
    inputs += ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo']
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(filters), '-map', vout, '-map', f'{n}:a',
         '-shortest', *ENC, str(out)])


def hms(sec):
    sec = int(sec)
    h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f'{h}:{m:02d}:{s:02d}' if h else f'{m}:{s:02d}'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--date', required=True, help='the night, YYYY-MM-DD (the evening it got dark)')
    ap.add_argument('--clips', nargs='*', default=[str(pathlib.Path('~/Movies/OurNightSkyStream/meteors').expanduser()), str(ROOT / 'meteors')])
    ap.add_argument('--out')
    ap.add_argument('--narration', help="Greg's narration audio (wav/mp3/m4a)")
    ap.add_argument('--event', help='meteor shower or event name for the title, e.g. Leonids')
    ap.add_argument('--target', type=float, default=420, help='wanted length in seconds (300 to 900)')
    ap.add_argument('--include-old', action='store_true', help='also use the older processed meteor-01 to meteor-11 clips')
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--collection', action='store_true',
                   help='use every meteor clip found, from many nights (a sample or a best-of), dated --date')
    a = ap.parse_args()
    night = dt.date.fromisoformat(a.date)
    target = min(MAX_LEN, max(MIN_LEN, a.target))
    out = pathlib.Path(a.out) if a.out else HERE / 'out' / night.isoformat()
    info = meteor_info()
    clips = gather(a.clips, night, a.include_old, a.collection, info)
    if not clips:
        sys.exit(f'no clips dated {night} in: ' + ', '.join(map(str, a.clips)))
    meteors = [c for c in clips if not c['image']]
    scopes = [c for c in clips if c['image']]
    for c in clips:
        c['dur'] = 8.0 if c['image'] else duration(c['file'])
        c['title'] = info.get(c['file'].name, {}).get('title', '')
    title = make_title(night, len(meteors), len(scopes), a.event, a.collection)
    print(f'{night:%A, %b} {night.day}, {night.year}: {len(meteors)} video clips, {len(scopes)} pictures')
    for c in clips:
        print(f"  {c['time']:%H:%M} " if c['time'] else '  --:-- ', c['file'].name, f"{c['dur']:.1f}s", c['title'])
    print('title:', title, f'({yt_len(title)} characters)')
    if a.dry:
        return

    out.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='ons-highlight-'))
    try:
        # frames for cards: the first clip
        frame = tmp / 'frame.jpg'
        first = clips[0]['file']
        if clips[0]['image']:
            shutil.copy(first, frame)
        else:
            run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.5', '-i', str(first), '-frames:v', '1', '-q:v', '2', str(frame)])
        segs, chapters = [], []   # chapters: (segment index, label)
        intro = tmp / 'intro.jpg'
        head = a.event.upper() + ' METEORS' if a.event else ('METEORS ON OUR SKY CAMERA' if meteors else "GREG'S TELESCOPE")
        if a.collection:
            head = 'METEORS ON OUR SKY CAMERA'
        card(intro, [head, 'FROM MANY NIGHTS' if a.collection else f'{night:%B} {night.day}, {night.year}'.upper()], 'Our Night Sky with Greg & Sam', frame)
        segs.append(('intro', intro, 5.0))
        chapters.append((0, 'Meteors from many nights' if a.collection else f'{night:%B} {night.day}: the night begins'))

        # plan: normal speed + slow-motion replay for videos; pictures 8 s. If too short, add a second slow pass and holds.
        base = 5.0 + 6.0
        for c in clips:
            base += c['dur'] + (c['dur'] / SLOW + 1.0 if not c['image'] else 0)
        passes = 1
        if base < target and meteors:
            extra = sum(c['dur'] / SLOW for c in meteors)
            if base + extra <= MAX_LEN:
                passes = 2
                base += extra
        hold = 0.0
        if base < target:
            hold = min(6.0, (target - base) / max(1, len(clips)))
        if base + hold * len(clips) > MAX_LEN:
            hold = max(0.0, (MAX_LEN - base) / max(1, len(clips)))

        lab_slow = tmp / 'slow.png'
        label_png(lab_slow, 'Slow motion replay')
        lab_again = tmp / 'again.png'
        label_png(lab_again, 'Slow motion, one more time')
        chapters.append((len(segs), 'Meteors caught on our sky camera' if meteors else "Through Greg's telescope"))
        for i, c in enumerate(clips, 1):
            when = f"{c['time']:%-I:%M %p}" if c['time'] else ''
            lab = tmp / f'lab{i}.png'
            kind = 'Telescope capture' if c['image'] else 'Sky camera'
            label_png(lab, f'{kind} {i}' + (f' · {when} ET' if when else ''))
            month = None
            if a.collection:
                n, _ = clip_night(c['file'].name)
                if n is None and c['file'].name in info:
                    n = listed_night(info[c['file'].name])
                month = f'{n:%B %Y}' if n else None
            segs.append((f'clip{i}', c, {'label': lab, 'slow': False, 'month': month}))
        if scopes and meteors:
            chapters.append((None, 'scope-later'))
        outro = tmp / 'outro.jpg'
        card(outro, ['KEEP LOOKING UP!', 'WATCH LIVE 24/7'], 'youtube.com/@ournightskyus/live', frame)
        plan_scopes_start = None

        built = []   # (name, path, chapter label or None)
        seen_month = [None]
        slow_seen = [False]
        idx = 0
        for name, src, x in segs:
            p = tmp / f'{len(built):03d}.mp4'
            if name == 'intro':
                still_segment(src, x, p)
                built.append((name, p, chapters[0][1]))
            else:
                clip_segment(src['file'], p, label=x['label'], hold=hold if src['image'] else 0, image=src['image'])
                lab = None
                if src['image'] and meteors and plan_scopes_start is None:
                    plan_scopes_start = len(built)
                    lab = "Through Greg's telescope"
                elif len(built) == 1:
                    lab = chapters[1][1]
                if x.get('month') and x['month'] != seen_month[0]:
                    seen_month[0] = x['month']
                    lab = 'Meteors from ' + x['month']
                built.append((name, p, lab))
                if not src['image']:
                    for k in range(passes):
                        q = tmp / f'{len(built):03d}.mp4'
                        clip_segment(src['file'], q, slow=True, label=lab_slow if k == 0 else lab_again, hold=hold / max(1, passes))
                        built.append((name + f'-slow{k}', q, 'Slow-motion replays' if not slow_seen[0] else None))
                        slow_seen[0] = True
        # a quiet night with only a clip or two: show the clips once more, each time slower, until the video reaches 5 minutes
        body = [b for b in built if b[0] != 'intro']
        length = sum(duration(b[1]) for b in built) + 6.0
        again = 0
        while length < MIN_LEN and body and again < 12:
            again += 1
            for j, (name, src_p, _) in enumerate(body):
                q = tmp / f'{len(built):03d}.mp4'
                lab = tmp / f'again{again}.png'
                label_png(lab, 'Watch them again' if again == 1 else 'Once more, slowly')
                run(['ffmpeg', '-v', 'error', '-y', '-i', str(src_p), '-i', str(lab), '-filter_complex',
                     f"[0:v]setpts=(PTS-STARTPTS)/{0.8 if again == 1 else 0.6:.2f},fps={FPS}[v0];[v0][1:v]overlay=40:H-h-40[v]",
                     '-map', '[v]', '-map', '0:a', *ENC, str(q)])
                built.append((f'again{again}', q, 'Watch them again' if again == 1 and j == 0 else None))
                length += duration(q)
                if length >= MIN_LEN:
                    break
        p = tmp / f'{len(built):03d}.mp4'
        still_segment(outro, 6.0, p)
        built.append(('outro', p, 'Keep looking up!'))

        # join, measure chapter times
        lst = tmp / 'list.txt'
        lst.write_text(''.join(f"file '{b[1]}'\n" for b in built))
        silent = tmp / 'silent.mp4'
        run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(silent)])
        t, chaps = 0.0, []
        for name, p, lab in built:
            if lab:
                chaps.append((t, lab))
            t += duration(p)
        total = duration(silent)

        final = out / f'highlight-{night.isoformat()}.mp4'
        if a.narration:
            # Greg's voice on top; the silent track stays so the file always has audio
            run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', a.narration, '-filter_complex',
                 '[1:a]aresample=48000,aformat=channel_layouts=stereo,apad[n];[0:a][n]amix=inputs=2:duration=first:normalize=0[a]',
                 '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', str(final)])
        else:
            run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-c', 'copy', '-movflags', '+faststart', str(final)])

        # tidy chapters: first at 0:00, at least 10 s apart, at least 3
        clean = []
        for t, lab in chaps:
            if clean and t - clean[-1][0] < 10:
                continue
            clean.append((t, lab))
        chap_text = '\n'.join(f'{hms(t)} {lab}' for t, lab in clean)
        (out / 'chapters.txt').write_text(chap_text + '\n')
        (out / 'title.txt').write_text(title + '\n')
        scope_name = "Greg's telescope"
        desc = (f'🔴 Watch the real night sky LIVE right now with Greg & Sam: {LIVE}\n\n'
                + (f'{len(meteors)} meteors caught on our sky camera over many nights, ' if a.collection else
                 f"{'Meteors caught' if meteors else 'Views'} on {'our sky camera' if meteors else scope_name} on the night of "
                 f'{night:%B} {night.day}, {night.year}, ') + 'each shown again in slow motion.\n\n'
                f'CHAPTERS\n{chap_text}\n\n'
                f'🎮 Your phone is the controller! Play along with the stream in our free iPhone app: {APP}\n'
                f'On Android, play at {PLAY}\n\n'
                f'☕ Support the stream: {SUPPORT}\n'
                f"🛍️ Greg & Sam's shop (shirts, hats and stickers): {SHOP}\n"
                f'Pull up a blanket and join the Our Night Sky Discord: {DISCORD}\n'
                f'{DISCORD_AGE}\n\n'
                'Keep looking up!\n\n#nightsky #meteors #astronomy\n')
        (out / 'description.txt').write_text(desc)
        (out / 'thumbnail-concept.txt').write_text(
            f'Thumbnail concept ({night:%b} {night.day})\n'
            '- One real frame from this night, shown whole: the brightest meteor with its trail (pick the frame by eye).\n'
            '- 2 to 5 big words as a hook, e.g. "DID YOU SEE IT?" or "HOW MANY METEORS?".\n'
            "- Greg & Sam profile bubble, a different pose, color or place from the neighboring videos.\n"
            '- No row of small tiles. Never the striped shirt.\n'
            '- Draft below: a frame with the date, only a starting point for the real thumbnail.\n')
        draft = tmp / 'draft.jpg'
        card(draft, ['DID YOU', 'SEE IT?'], f'{night:%B} {night.day}, {night.year}'.upper(), frame)
        shutil.copy(draft, out / 'thumbnail-draft.jpg')
        (out / 'narration-slot.txt').write_text(
            "Slot for Greg's narration\n"
            f'- Video length: {hms(total)} ({total:.1f} s).\n'
            + ('- Narration mixed in: ' + a.narration + '\n' if a.narration else
               '- No narration yet: the video has a silent audio track.\n')
            + '- Record one take for the whole video, starting at 0:00, and keep it under the video length.\n'
            + f'- Then run again with: --narration <your file>. The voice is mixed in and the picture is not re-encoded.\n'
            + '- Suggested beats: intro card, each meteor as it appears ("watch the top right"), the slow-motion replay, the outro.\n')
        (out / 'plan.json').write_text(json.dumps({'night': night.isoformat(), 'title': title, 'seconds': round(total, 1),
                                                   'clips': [c['file'].name for c in clips], 'slow_passes': passes,
                                                   'hold': round(hold, 2), 'narration': a.narration}, indent=1))
        print(f'built {final} ({hms(total)}, {total:.1f} s)')
        print(chap_text)
        if not MIN_LEN <= total <= MAX_LEN:
            print(f'note: length is outside 5 to 15 minutes; add clips or change --target')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
