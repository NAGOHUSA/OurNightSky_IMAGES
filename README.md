# Our Night Sky — The Sky Right Now (24/7 YouTube stream)

Runs `index.html` (the live sky over cities across the US and the southern hemisphere, plus space weather, comet candidates, Roman, Voyager and more) in a hidden browser on a cloud server and streams it to YouTube around the clock with original ambient music (`ambient.mp3`).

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
- Timing per scene in seconds, e.g. `?sky=150&cand=150`; `?scene=cand|roman|voyager|south|…` starts on that scene.
- `?music=1` plays ambient.mp3 from the page itself (for OBS browser sources; check "Control audio via OBS"). The server kit adds music with ffmpeg instead.

## Scenes (about a 29-minute cycle, nothing stays up longer than 2.5 min)
Sky over a US city (2.5) → Gallery (1.25) → Space weather (1.5) → Sky, next US city (2.5) → Comet candidates (2.5) → Southern sky (1.5) → Roman Space Telescope (1.5) → Sky, next US city (2.5) → Voyager right now (1.5) → Coming up: sky events + launches (1.5) → Devotional app (0.67) → Earth from DSCOVR/EPIC (1.25) → Sky, next US city (2.5) → NASA picture (1.25) → Comet Hunter SOHO time-lapse (1.25) → Southern sky (1.5).
- **Cities.** Sky scenes rotate through New York, Chicago, Denver, Los Angeles, Atlanta, Dallas, Phoenix, Seattle, Kansas City, Boston, Anchorage and Honolulu. Southern scenes rotate through Sydney, Auckland, Perth, Cape Town and Santiago. Cities where it is currently dark come first. Clock, sunrise/sunset, Moon, planets, clouds and aurora odds follow the city on screen. `?city=nyc|chi|den|la|atl|dfw|phx|sea|kc|bos|anc|hnl|syd|akl|per|cpt|scl` picks the starting city (sleep and Short modes default to Kansas City).
- **Southern sky** adds Alpha Centauri, the Southern Cross and the Magellanic Clouds. Voyager 1 and 2 are marked on the dome whenever they are above the horizon.
- **Comet candidates** reads the newest reports from comets.ournightsky.us (status.json → reports/*). It shows the top 3 leads across all four cameras, blinks the real frames around each track with the fitted position circled, animates the cut-out strip and the stacked tile, and lists plain-language reasons for and against each lead.
- **Roman Space Telescope** cycles the first-light images (NASA/STScI/Caltech-IPAC) stored in `roman/`, resampled from the official deep-zoom files. `?rbase=roman/` loads them locally.
- **Voyager** shows live distance from Earth and the Sun, radio light time, speed and instrument status, plus a top-down map. Positions come from JPL Horizons state vectors (Dec 2026 and Dec 2028) baked into the page and interpolated, so no network is needed. Refresh the vectors every year or two.
- **Supporters.** `&sup=https://ons-supporters.<you>.workers.dev` turns on Buy Me a Coffee thank-you cards and approved "Dedicate tonight's sky" banners. Setup is in `supporters-worker/README.md`.
- **Viewer count.** With `?ytkey=YOUTUBE_DATA_API_KEY&ytchan=CHANNEL_ID` (or `&vid=VIDEO_ID`) a "N watching now" pill appears next to LIVE, refreshed every minute. It stays hidden without a key. Keep the key in the OBS URL only; never commit it.
- Meteor showers draw their radiant and live streaks; a banner appears near peaks and full moons. The support card rotates every 30 s: App Store (twice per round), Buy Me a Coffee, Substack, merch.
- `?fast=30` speeds the rotation for testing; `?nasakey=KEY` uses your own api.nasa.gov key instead of DEMO_KEY.
- Edit `index.src.html`, then run `python3 build.py index.html` (needs `pip install segno` for new QR codes) and rename `index.new.html` to `index.html`.

## Daily Shorts
`render_short.py YYYY-MM-DD out.mp4 [page_url]` renders a 44-second vertical "Tonight's sky across America" time-lapse (add `?city=nyc` etc. to the page URL for one city) (6:30 PM to 6:30 AM) with planets, Moon, shower meteors, a verse and music. Needs Python Playwright, Chrome and ffmpeg; serve this folder over http first (`python3 -m http.server 8090`).
