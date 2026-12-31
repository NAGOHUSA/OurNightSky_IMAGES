#!/usr/bin/env python3
"""Static 9:16 overlay for the vertical sky-camera stream.

Writes a PNG with a transparent window for the camera. Mode, event and the main-show
links are drawn into the PNG with Pillow, so ffmpeg does not need drawtext.
Regenerate every few minutes. Family-friendly, no em dashes.
"""
from __future__ import annotations

import argparse
import datetime as dt
import math
import os
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 720, 1280
CAM_W, CAM_H = 720, 405
CAM_Y = 268
ET = ZoneInfo('America/New_York')
LAT, LON = 32.46, -83.73
HERE = Path(__file__).resolve().parent
REPO = HERE.parent

NAVY = (6, 10, 22, 255)
TEAL = (94, 234, 212, 255)
GOLD = (255, 214, 120, 255)
WHITE = (255, 255, 255, 255)
SOFT = (210, 220, 235, 255)


def font(size, bold=False):
    names = []
    if bold:
        names += [
            REPO / 'thumbs' / 'replay' / 'Anton-Regular.ttf',
            Path('/System/Library/Fonts/Supplemental/Arial Bold.ttf'),
            Path('/Library/Fonts/Arial Bold.ttf'),
            Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
        ]
    names += [
        Path('/System/Library/Fonts/Supplemental/Arial.ttf'),
        Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
        Path('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'),
    ]
    for p in names:
        if p.is_file():
            try:
                return ImageFont.truetype(str(p), size)
            except OSError:
                continue
    return ImageFont.load_default()


def sun_alt_deg(when):
    """Sun height in degrees over Middle Georgia. Same sky as Meteor Watch."""
    t = when.timestamp()
    r = math.pi / 180
    n = t / 86400 + 2440587.5 - 2451545
    g = (357.528 + 0.9856003 * n) * r
    l = (280.46 + 0.9856474 * n + 1.915 * math.sin(g) + 0.02 * math.sin(2 * g)) * r
    e = 23.439 * r
    d = math.atan2(math.sin(e) * math.sin(l), math.sqrt(1 - (math.sin(e) * math.sin(l)) ** 2))
    a = math.atan2(math.cos(e) * math.sin(l), math.cos(l))
    H = (280.46062 + 360.98564737 * n - 83.6) * r - a
    s = math.sin(LAT * r) * math.sin(d) + math.cos(LAT * r) * math.cos(d) * math.cos(H)
    return math.degrees(math.asin(max(-1, min(1, s))))


def meteor_watch(when=None):
    """True from dark (Sun 8 degrees down) until 5 AM Eastern, like the main stream."""
    when = when or dt.datetime.now(ET)
    if when.tzinfo is None:
        when = when.replace(tzinfo=ET)
    else:
        when = when.astimezone(ET)
    if 5 <= when.hour < 12:
        return False
    return sun_alt_deg(when) < -8


def mode_label(when=None):
    return 'METEOR WATCH' if meteor_watch(when) else 'SKY CAMERA'


def parse_specials(text):
    """Upcoming one-time events from sched-data.js SCHED_SPECIAL."""
    block = text[text.find('SCHED_SPECIAL'):] if 'SCHED_SPECIAL' in text else text
    out = []
    for m in re.finditer(
        r"\['([^']+)','([^']+)','([^']*)','([^']*)','([^']*)'\]", block
    ):
        start, end, emoji, title, line = m.groups()
        try:
            a = dt.datetime.fromisoformat(start.replace('Z', '+00:00'))
            b = dt.datetime.fromisoformat(end.replace('Z', '+00:00'))
        except ValueError:
            continue
        out.append({'start': a, 'end': b, 'emoji': emoji, 'title': title, 'line': line})
    return out


def upcoming_event(sched_text, when=None):
    when = when or dt.datetime.now(dt.timezone.utc)
    if when.tzinfo is None:
        when = when.replace(tzinfo=dt.timezone.utc)
    now = when.astimezone(dt.timezone.utc)
    current, nxt = None, None
    for ev in parse_specials(sched_text or ''):
        if ev['start'] <= now < ev['end']:
            current = ev
            break
        if ev['start'] > now and (nxt is None or ev['start'] < nxt['start']):
            nxt = ev
    pick = current or nxt
    if not pick:
        return 'Look up tonight with Greg and Sam'
    title = pick['title'].replace('\u2014', ',').replace('\u2013', ',')
    title = ' '.join(title.split())
    if current:
        return title
    local = pick['start'].astimezone(ET)
    return f"{title}, {local:%b} {local.day}"


def starfield(im):
    px = im.load()
    # Cheap deterministic stars so the overlay is stable between runs.
    seed = 20261231
    for i in range(180):
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        x = seed % W
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        y = seed % H
        if CAM_Y <= y < CAM_Y + CAM_H:
            continue
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        bri = 140 + seed % 116
        r = 1 if seed % 7 else 2
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and not (CAM_Y <= yy < CAM_Y + CAM_H):
                    px[xx, yy] = (bri, bri, min(255, bri + 20), 255)


def paste_fit(base, src, box):
    x, y, w, h = box
    img = src.convert('RGBA')
    img.thumbnail((w, h), Image.Resampling.LANCZOS)
    ox = x + (w - img.width) // 2
    oy = y + (h - img.height) // 2
    base.alpha_composite(img, (ox, oy))


def draw_centered(draw, text, y, fnt, fill, max_w=680):
    text = text.replace('\u2014', ',').replace('\u2013', ',')
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw = bbox[2] - bbox[0]
    while tw > max_w and getattr(fnt, 'size', 12) > 16:
        fnt = font(fnt.size - 2, bold=True)
        bbox = draw.textbbox((0, 0), text, font=fnt)
        tw = bbox[2] - bbox[0]
    draw.text(((W - tw) / 2, y), text, font=fnt, fill=fill)
    return fnt


def build(mode, event, repo=None, main_id=None):
    repo = Path(repo) if repo else REPO
    im = Image.new('RGBA', (W, H), NAVY)
    starfield(im)
    # Soft teal band behind the camera window.
    band = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rectangle((0, CAM_Y - 8, W, CAM_Y + CAM_H + 8), fill=(20, 40, 70, 255))
    im = Image.alpha_composite(im, band)
    # Punch a transparent hole so the live camera shows through.
    hole = Image.new('L', (W, H), 255)
    hd = ImageDraw.Draw(hole)
    hd.rectangle((0, CAM_Y, W - 1, CAM_Y + CAM_H - 1), fill=0)
    im.putalpha(hole)

    draw = ImageDraw.Draw(im)
    name = repo / 'brand' / 'name.png'
    if name.is_file():
        paste_fit(im, Image.open(name), (40, 28, 640, 92))
    else:
        draw_centered(draw, 'OUR NIGHT SKY', 40, font(54, bold=True), WHITE)

    draw_centered(draw, 'OUR NIGHT SKY LIVE', 128, font(36, bold=True), TEAL)
    draw.rounded_rectangle((210, 178, 510, 230), radius=18, fill=(180, 30, 40, 255))
    draw_centered(draw, 'LIVE', 186, font(32, bold=True), WHITE)

    draw_centered(draw, mode, CAM_Y + CAM_H + 24, font(40, bold=True), GOLD)
    draw_centered(draw, event, CAM_Y + CAM_H + 74, font(26, bold=True), WHITE, max_w=660)
    if main_id:
        draw_centered(draw, 'Full show: youtube.com/watch?v=' + main_id, CAM_Y + CAM_H + 118, font(22, bold=True), TEAL)
        draw_centered(draw, 'youtube.com/@ournightskyus/live', CAM_Y + CAM_H + 148, font(22, bold=True), TEAL)
    else:
        draw_centered(draw, 'Full show: youtube.com/@ournightskyus/live', CAM_Y + CAM_H + 128, font(24, bold=True), TEAL)

    sticker = repo / 'merch' / 'greg-sam-sticker.png'
    if sticker.is_file():
        paste_fit(im, Image.open(sticker), (210, 980, 300, 250))
    draw_centered(draw, 'Greg and Sam', 1236, font(22, bold=True), SOFT)
    return im


def write_outputs(out_png, mode_file, event_file, sched_path, when=None, repo=None, main_id=None):
    when = when or dt.datetime.now(ET)
    mode = mode_label(when)
    sched = ''
    if sched_path and Path(sched_path).is_file():
        sched = Path(sched_path).read_text(encoding='utf-8', errors='replace')
    event = upcoming_event(sched, when)
    png = build(mode, event, repo=repo, main_id=main_id)
    out_png = Path(out_png)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_png.with_suffix('.tmp.png')
    png.save(tmp, 'PNG')
    tmp.replace(out_png)
    if mode_file:
        Path(mode_file).write_text(mode + '\n', encoding='utf-8')
    if event_file:
        Path(event_file).write_text(event + '\n', encoding='utf-8')
    return mode, event


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', required=True)
    p.add_argument('--mode-file')
    p.add_argument('--event-file')
    p.add_argument('--sched', default=str(REPO / 'sched-data.js'))
    p.add_argument('--repo', default=str(REPO))
    p.add_argument('--when', help='ISO time, for tests')
    p.add_argument('--main-id', default='', help='Current main broadcast id, for the watch URL')
    args = p.parse_args()
    when = dt.datetime.fromisoformat(args.when) if args.when else None
    if when and when.tzinfo is None:
        when = when.replace(tzinfo=ET)
    mode, event = write_outputs(args.out, args.mode_file, args.event_file, args.sched, when, args.repo,
                                main_id=args.main_id or None)
    print(f'{mode} | {event}')


if __name__ == '__main__':
    main()
