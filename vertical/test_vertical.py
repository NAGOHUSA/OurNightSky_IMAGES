#!/usr/bin/env python3
"""Overlay generation and a short ffmpeg compose using a repo sky clip."""
import datetime as dt
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
ET = ZoneInfo('America/New_York')

import importlib.util
spec = importlib.util.spec_from_file_location('overlay', HERE / 'overlay.py')
overlay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(overlay)


class OverlayTests(unittest.TestCase):
    def test_overlay_png_is_vertical_with_camera_hole(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / 'overlay.png'
            mode = Path(d) / 'mode.txt'
            event = Path(d) / 'event.txt'
            when = dt.datetime(2026, 12, 31, 14, 0, tzinfo=ET)
            overlay.write_outputs(out, mode, event, REPO / 'sched-data.js', when, REPO)
            im = Image.open(out)
            self.assertEqual(im.size, (720, 1280))
            self.assertEqual(im.mode, 'RGBA')
            # Camera window is transparent so the live picture shows through.
            self.assertEqual(im.getpixel((360, overlay.CAM_Y + 10))[3], 0)
            # Top banner stays opaque.
            self.assertEqual(im.getpixel((360, 40))[3], 255)
            self.assertEqual(mode.read_text().strip(), 'SKY CAMERA')
            text = event.read_text()
            self.assertNotIn('\u2014', text)
            self.assertTrue(text.strip())

    def test_night_mode_label(self):
        when = dt.datetime(2026, 12, 31, 22, 0, tzinfo=ET)
        self.assertEqual(overlay.mode_label(when), 'METEOR WATCH')

    def test_upcoming_event_from_sched(self):
        text = (REPO / 'sched-data.js').read_text()
        when = dt.datetime(2026, 12, 31, 18, 0, tzinfo=dt.timezone.utc)
        ev = overlay.upcoming_event(text, when)
        self.assertIn('New Year', ev)
        self.assertNotIn('\u2014', ev)


class FfmpegTests(unittest.TestCase):
    def test_compose_vertical_clip(self):
        src = REPO / 'meteors' / 'meteor-2026-11-14-0207.mp4'
        self.assertTrue(src.is_file())
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            overlay.write_outputs(d / 'overlay.png', d / 'mode.txt', d / 'event.txt',
                                  REPO / 'sched-data.js', dt.datetime(2026, 12, 31, 22, 0, tzinfo=ET), REPO)
            font = REPO / 'thumbs' / 'replay' / 'Anton-Regular.ttf'
            out = d / 'out.mp4'
            vf = (
                "[0:v]scale=720:405:force_original_aspect_ratio=increase,crop=720:405,setsar=1,fps=24[cam];"
                "color=c=0x060814:s=720x1280:r=24[bg];[bg][cam]overlay=0:268[base];"
                "[1:v]format=rgba[ov];[base][ov]overlay=0:0:format=auto,"
                f"drawtext=fontfile={font}:textfile={d / 'mode.txt'}:reload=1:x=(w-text_w)/2:y=700:fontsize=40:fontcolor=0xFFD678:borderw=3:bordercolor=0x060814,"
                f"drawtext=fontfile={font}:textfile={d / 'event.txt'}:reload=1:x=(w-text_w)/2:y=754:fontsize=26:fontcolor=white:borderw=2:bordercolor=0x060814,"
                "format=yuv420p[v]"
            )
            cmd = ['ffmpeg', '-nostdin', '-hide_banner', '-loglevel', 'error', '-y',
                   '-stream_loop', '-1', '-i', str(src),
                   '-loop', '1', '-i', str(d / 'overlay.png'),
                   '-filter_complex', vf, '-map', '[v]', '-an',
                   '-c:v', 'libx264', '-preset', 'veryfast', '-t', '2', '-pix_fmt', 'yuv420p', str(out)]
            subprocess.run(cmd, check=True, timeout=60)
            self.assertGreater(out.stat().st_size, 1000)
            probe = subprocess.check_output(
                ['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                 '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(out)],
                text=True).strip()
            self.assertEqual(probe, '720,1280')
            # Save a still for visual check.
            still = Path('/tmp/vertical-test/composed.jpg')
            still.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(out), '-frames:v', '1', str(still)], check=True)


if __name__ == '__main__':
    unittest.main()
