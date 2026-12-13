# Our Night Sky — The Sky Right Now (24/7 YouTube stream)

Runs `index.html` (the live sky over Middle Georgia, plus a space weather scene every 9 minutes: live Sun, SOHO coronagraph, aurora forecast) in a hidden browser on a cloud server and streams it to YouTube around the clock with original ambient music (`ambient.mp3`).

- Restarts every 11 hours so each replay is saved (YouTube archives up to 12 hours). Keep replays Public so the hours count toward YPP.
- Optional settings go in `/etc/ons/settings.env`, e.g. `ONS_MODE=sleep`, `ONS_RES=1280x720`, `ONS_BITRATE=3000k`.
- Logs: `journalctl -u ons-stream -f`. Restart: `systemctl restart ons-stream`.
- Update the page or music: re-run `setup.sh`.

## Server setup (Oracle Cloud Always Free, Ubuntu 24.04, VM.Standard.A1.Flex, 4 OCPU / 24 GB)
Paste into Advanced options > Management > cloud-init script, with your stream key on line 2:

    #!/bin/bash
    echo 'YOUR-YOUTUBE-STREAM-KEY' > /root/ons.key
    curl -fsSL https://raw.githubusercontent.com/NAGOHUSA/OurNightSky_IMAGES/live-stream/setup.sh | bash

The stream key is a secret: never commit it to this repo.

Design and support by Nagoh Creative.
- Scene rotation: sky (9 min) → space weather (3 min) → sky (9 min) → Comet Hunter SOHO time-lapse (3 min). Timing: `?sky=540&sun=180&comet=180` (seconds); `?scene=sun|comet` starts on that scene.
- `?music=1` plays ambient.mp3 from the page itself (for OBS browser sources; check "Control audio via OBS"). The server kit adds music with ffmpeg instead.

## Scenes (about a 33-minute cycle)
Sky (6 min) → Gallery of Our Night Sky photos (2) → Space weather (2.5) → Sky (6) → NASA picture (2) → Coming up: sky events + rocket launches (2.5) → Sky (6) → Comet Hunter SOHO time-lapse (2.5) → Earth from DSCOVR/EPIC (2).
- Meteor showers in their active window draw their radiant and live meteor streaks on the dome; near the peak a banner appears at the top. Full moon nights get a banner too.
- The support card rotates: Buy Me a Coffee, merch, Substack.
- `?fast=30` speeds the rotation for testing; `?nasakey=KEY` uses your own api.nasa.gov key instead of DEMO_KEY.
- Edit `index.src.html`, then run `python3 build.py index.html` to rebuild `index.html`.

## Daily Shorts
`render_short.py YYYY-MM-DD out.mp4 [page_url]` renders a 44-second vertical "Tonight's sky over Georgia" time-lapse (6:30 PM to 6:30 AM) with planets, Moon, shower meteors, a verse and music. Needs Python Playwright, Chrome and ffmpeg; serve this folder over http first (`python3 -m http.server 8090`).
