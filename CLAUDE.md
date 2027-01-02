# Our Night Sky 24/7 live stream page (branch `live-stream`)

This branch IS the live stream. The Oracle Cloud server `ons-stream` (129.80.80.194, Ubuntu 24.04, Always Free
A1, 2 OCPU/12 GB) pulls this branch into /home/ubuntu/ons-live every 2 minutes (`server/ons-sync.sh`, systemd timer) and shows
`index.html` full-screen to YouTube with Chromium + ffmpeg (`server/run-stream.sh`).

## How to ship a page update
1. Edit `index.src.html` (or `supporters.js`, `meteors/meteors.js`, `roman/`), then `python3 build.py index.html`
   and rename `index.new.html` to `index.html`. build.py also writes a new `version.js`.
2. If you edit `index.html` directly instead, bump `version.js` (`window.ONS_BUILD='<unix time>'`) yourself.
   The page on the stream only reloads when this value changes.
3. Commit and push to `live-stream`. It is on the stream within about 2-3 minutes. No server login needed.

## Rules
- Never commit secrets. The YouTube stream key and the YouTube API key (`ytkey`) live only in
  `/etc/ons/stream.env` on the server (`YT_STREAM_KEY`, `PAGE_QUERY`).
- Page settings come from the URL query, set in `PAGE_QUERY` on the server (currently music=1, ytchan, ytkey).
- `server/` holds the live server scripts. A changed `server/run-stream.sh` is installed automatically and
  restarts the stream (a short gap on YouTube), so change it only when needed.
- Stream output: 1280x720, 24 fps, keyframe every 2 s, ~3 Mbps, about 80% CPU. Heavier animations can drop frames.
- Since 2026-12-22 the sky map (`drawDome`) draws only while the `sky` or `south` screen is up. Before that it drew 30 times a second behind every screen (browser work fell by about a quarter to a third on the others in a test). Keep hidden screens idle.
- **Unattended restarts can take the channel dark (found 2026-12-15).** After a broadcast ends, the stream key alone did not start a new one:
  it stayed dark after a 45 s gap and again after a 3-minute gap, with the server sending normally. Both times it went live only after
  Studio's Live Control Room was opened (a new broadcast appeared, stuck on "Preparing stream") and `ons-stream` was then stopped and started
  (60 s and 15 s gaps both worked). Why YouTube needs the Control Room is not confirmed.
- So the service itself has no time limit (Greg, 2026-12-15), and a crash restarts in 2 s so YouTube continues the same broadcast. Broadcasts must stay under 12 h:
  the 21 h one of Dec 15 still said "Processing will begin shortly" 11 days later, and only saved replays count toward the 4,000 hours.
  Avoid leaving the stream off for more than a few seconds: a 45 s gap ended the broadcast.
- `server/ons-live.py` (`ons-live.timer`, every minute) runs the broadcasts through the YouTube API: goes live again if YouTube is dark while
  the server is sending, and starts the next broadcast at 1:20 AM, 5:40 AM and 2:40 PM ET (`SWITCH_AT`; Greg, 2026-12-26: quiet times, not the 9 AM to 1 PM and 6 to 10 PM peaks), or after 11 h at the latest. It does nothing until Greg signs in once with
  `sudo python3 server/ons-signin.py client.json` (sudo, because /etc/ons belongs to root; use a separate Google Cloud project so it does not share the page's 10,000 daily units), which writes `/etc/ons/yt-live-oauth.json`. Log: `journalctl -u ons-live`. State: `~/.ons-live.json`.
  **On since 2026-12-26, 10:25 AM ET.** First real switch: the next broadcast stuck on "Preparing stream" (feed healthy) and the channel was dark about 6 minutes.
  Now it restarts `ons-stream` by itself after about 25 s of that (`bounce()`, at most every 4 minutes); that brought it back at 10:31 AM ET. So expect a gap of a minute or two at each switch.
  **The broadcast id changes three times a day:** never store one in a task or a page. Find the current one through youtube.com/@ournightskyus/live.
- **Welcome message in live chat (Greg, 2026-12-26):** `ons-live.py` posts it once at the start of every new broadcast (`welcome()`, `greet()`): live.ournightsky.us, the app, teachers. The Android wording
  follows `android` in ONSLIVE `data/apps.json` by itself. Keep it under 200 characters. The YouTube API cannot pin it, so a pin is by hand and is lost at each switch.
- **Every finished broadcast becomes a proper replay by itself (Greg, 2026-12-28: "make sure this is part of a regular fix"; the Live tab was a wall of LIVE NOW pictures with one title).** `replays()` in `ons-live.py`,
  about 10 minutes after a broadcast ends: title "Night Sky Replay, Dec 27 Evening: <event>" and a picture from `thumbs/replay/` (REPLAY badge, date written on by ffmpeg, a different photo eight days running; made by `thumbs/make_replay.py`).
  Evening takes the event from the live title: the words before "Tonight", so keep starting live titles with "<event> Tonight". Overnight and daytime get their own true wording, Saturday evening adds the Cosmic Quiz Show.
  Description, tags and Public stay as they are; a title that already says Replay is left alone; failures retry every 30 minutes, 8 times. Never touches the live broadcast. Goes back to Dec 26, 10 AM ET only.
- `server/ons-watch.py` is the first attempt, **disabled on the server; do not enable it**: its 3-minute gap ends the broadcast and nothing replaces it.
- The old `stream.sh`/`setup.sh`/`ons-stream.service` at the branch root are the earlier kit, not what runs now.

## TV layout (Greg, 2026-12-25: "some boxes are hard to read, even on the TV... a professional UI, not cramped, not a lot of empty space")
- **`tv.css`** (build.py puts it in last) is the layout for the wide stream. Vertical Shorts are not touched: everything is inside `@media (min-aspect-ratio:1/1)`.
- **The page is 1920x1080 but goes out at 1280x720, so text shrinks by a third. Nothing under 24px (22px only for photo credits and the vote card).** That was the reason boxes could not be read: labels were 13 to 18px in grey.
- One grid: header 36-170, content 192-786 (main window 1056x594 at x 64, side panel 712x594 at x 1144), rail 824-1016, footer. New screens use the same boxes; keep clear of the strip below y=800.
- The rail is the same on every screen: Greg & Sam | LIVE SKY (or what they say) | QR card or vote/trivia | verse | sky camera. Viewer messages (`#chat`) take the two middle places for a few seconds. The supporter's name moved from under the clock to the footer; data credits take turns there, the Nagoh Creative credit always stays.
- LIVE SKY facts (`ltFacts()`) must stay under about 90 letters. A web address breaks after its slash and `ltFit()` shrinks the text until it fits in width as well as height (Greg, 2026-12-29: live.ournightsky.us/classroom was cut off beside the big picture); Greg & Sam's bubble uses it too. Star map names never overlap (`LB` in `drawDome`). `comets/skychart.js` has a new option `text` (bigger letters), not yet copied to ONSLIVE.
- Older sizes and positions further down in this file are from before this change; tv.css wins. To go back: empty tv.css is not enough (font sizes in index.src.html changed too), revert the commit.

## Supporter cards with a QR code (Greg, 2026-12-27 and 12-28)
- "Dedicate tonight's sky" at 10 and 40 past the hour, "This page sponsored by <name>" (Buy Me a Coffee code, supporters take turns) at 25 and 55 past; 30 s each. Not during prayer, quiz, breaking news, fireworks or a serious earthquake. Tests: `?dedcard=1`, `?sponcard=1`. The small sponsor line in the footer stays.
- Beside a big picture the card is 360x360: the text must stay at three lines or fewer, or the code is pushed out of the card (it was cut off on Dec 28).

## Calm layout (Greg, 2026-12-27: "one big picture, fewer boxes"; the normal look since that night)
- Files `fun/calm.css` and `fun/calm.js` (build.py puts them in last, after tv.css). `body.calm`. **To go back to the old look:** change `!=='0'` to `==='1'` in calm.js, rebuild, push. `?calm=0` shows the old look in a test.
- Why: people who came from YouTube search left after about 40 seconds (Dec 20 to 26). Newcomers should see one thing.
- **Big picture screens** (`BIG`: windows, gallery, meteor, metcam, scope): the 1056x594 window is shown at 1408x792 (still no larger than its own pixels at the 1280x720 output), Greg & Sam top right, ONE card under them. Telescope and sky camera side by side (`body.duo`) keep the old two windows.
- **Other screens** keep their boxes; the bottom row is Greg & Sam and ONE wide card. The card takes turns: LIVE SKY 22 s, verse 25 to 40 s by length, LIVE SKY, QR code 30 s. Greg & Sam's lines, votes and trivia, and viewers' messages take its place while they are up.
- **One timer for the card (Greg, 2026-12-28: "rotates too fast... jumpy between tiles").** Only `fun/calm.js` changes it. Before, facts (14 s), verses, codes, messages (6 to 9 s), Greg & Sam and trivia each had their own clock and cut each other off. Everything now asks `cardHold()` and waits until the card on screen has been read; messages stay 14 s or more by length (`readMs`), 10 s when more than three wait. Greg & Sam do not talk over a vote, trivia or message. **New things for this spot go through `chatQ` or `camSay()`, never a timer of their own.** Watch it: `?calmlog=1`. No vote card during the prayer.
- **Greg, 2026-12-31: no on-screen 'watching now' viewer count, at any number. Do not bring it back.**
- **Back since 2026-12-28 (Greg asked):** The sky camera window in the bottom right corner on every screen (`body.skc`, set in calm.js; the one card gets shorter to make room). Not while the camera already has the main screen or stands beside the telescope, nor during breaking news. If the telescope is live behind another screen, its window takes that corner.
- Not shown: countdown pill, like and subscriber goal, garland, the tiles beside the world cameras. Supporters stay in the footer, dedications in the header.
- After dark, Greg's own camera is left out of the world cameras until stars are recognised (`lwGood`): a cloudy picture at full size is a poor first impression. By day it is always in.
- Classes put on body must not match a class used elsewhere (`.cv` and `.big` broke the page in testing).
- Load, one test browser, old and calm (% of one core): windows 59/65, gallery 49/63, meteor clips 36/79, night camera 55/65, news 63/56.
- Judge on Jan 5: the stream's average view time and the stay of search viewers against Dec 20 to 26.

## The name in brush lettering (Greg, 2026-12-28)
- "Our Night Sky" as a title is always the picture `brand/name.png` (white, teal SKY), the same as on both websites: stream header (`.nmI`), live, replay and video thumbnails (`NAME()` in make_bold.py, `#nm` in thumb.html). Made in Canva (Avallon Caps, design DAHfCLs9n5w). The font is paid: never add the font file to this public repo. Headlines keep Anton and Outfit.
- `make_replay.py` was run again for all 24 replay pictures. Pictures already on YouTube were left as they are.

## No two pictures the same (Greg, 2026-12-28: "I don't like two thumbnails are the same, please try to avoid this")
- Two things that show side by side (a Substack article and its podcast episode, two videos, two replays, two Shorts) never share a thumbnail. Different photo AND different words. Look at the newest ones first.
- Podcast episodes have their own look: `python3 thumbs/make_podcast.py --t1 PLANET --t2 SOUNDS --photo 31 --color "#7dff6b" --out cover.jpg` (PODCAST badge, Greg & Sam in headphones, sound waves). Used so far: photo 31 (planet sounds), photo 20 (Quadrantids).

## Weekly highlights video (automatic)
- The stream is also saved as 1-minute recordings in `/home/ubuntu/rec` (no extra CPU: same encoded stream via
  ffmpeg tee). `ons-keep` (hourly) keeps only the 9:30-9:31 PM ET minutes for 9 days.
- `ons-weekly` (Sundays 10:15 AM ET) joins the last 7 nights into a ~14-minute video with one chapter per night
  in `/home/ubuntu/weekly/`, and uploads it with `server/yt_upload.py`, scheduled for Sunday 4:30 PM ET,
  once `/etc/ons/yt-oauth.json` exists (client_id, client_secret, refresh_token; scope youtube.upload).

## Chat games (in index.src.html, "Stargazer games")
Every ~5 minutes the support-card slot (bottom right) runs a chat round, rotating:
- **Vote** (3 min): viewers type 1/2/3 to pick the next screen; the winner plays next, subtitle says "picked by chat".
- **Sky trivia** (2.5 min): type A/B/C; first right answer 5 stars, others 3. Questions: `TRIVIA` array.
- **Top stargazers this week** leaderboard (resets Sunday). Stars: vote 1, hello 1 (once per 3 h), !here 2, trivia 3/5.
Chat commands: `!here <city>`, `!pray <request>`, `!verse`, `!stars`. Test locally with `?gamedemo=1&fast=6`.
Chat is polled once a minute (YouTube API quota), so rounds stay open at least 2.5 minutes.

## Play along on your phone (QR code)
- Phone page: https://live.ournightsky.us/play/ (repo NAGOHUSA/ONSLIVE, play/index.html, built with `node play-worker/make_site_page.js <onslive>/play/index.html`). API: Cloudflare Worker `ons-play` (https://ons-play.round-surf-f7de.workers.dev, free plan) with D1
  database `ons-play`. Source `play-worker/worker.src.js`; `python3 play-worker/build.py` makes `play-worker/dist/worker.js`
  (it injects `games-data.js`). Deploy: `npx wrangler deploy` in play-worker/, or upload dist/worker.js in the dashboard.
- **Which broadcast is live (2026-12-31):** `publish_live` in `server/ons-live.py` sends the main broadcast's id to POST `/api/livesave` (samkey from `local.js`) when it changes and every 4 minutes; GET `/api/live` gives it to the website (`live-player.js` in ONSLIVE), null when older than 15 minutes. Deploy the Worker first, then the server file. `clear_stuck_vertical` deletes a vertical broadcast this server made that is still Upcoming after 10 minutes: one of those broke YouTube's channel-wide player on Dec 31, and the iPhone app still uses that player.
- `games-data.js` (vote options, trivia, `roundAt()`) is shared by the stream page and the Worker. Rounds follow the
  clock (5-minute rounds: vote, trivia, leaderboard), so phones and stream always agree. Change it in one place, then
  rebuild BOTH the page (build.py) and the Worker, and deploy the Worker.
- Phones: light up the viewer map (city from Cloudflare's IP lookup, or typed), report Clear/Cloudy/Meteor/Space station,
  vote and answer trivia. The page polls `/api/feed` every 5 s and shows pins on the map, toasts, and tonight's totals.
- Only city-level places are stored; IPs only as a daily salted hash for rate limits. Events are deleted after 15 days.
- QR codes: the rotating support card, the game card and the map scene (URL in build.py `URLS['play']`).

## Thumbnails (thumbs/)
`python3 thumbs/make_thumb.py --theme meteor --t1 "GEMINIDS" --t2 "PEAK TONIGHT" --kicker "LIVE NOW" --out thumb.jpg`
1280x720 JPEG with big two-line text over Greg's own astrophotography (themes listed in make_thumb.py; `--bg file` for any other image, `--calm` for a teal kicker instead of red).
**NEW LOOK FOR ALL THUMBNAILS (Greg, 2026-12-29; beats older thumbnail notes below and any task's own wording):** one real picture shown whole, not cut close; 2 to 5 big words as a question or a surprising hook ("WHAT'S THAT / BRIGHT LIGHT?"); the Greg & Sam profile bubble with a different pose, color or place each time; no row of small tiles; neighbors never share a picture or a layout. The video must answer the question. For the live stream: `make_thumb.py --kicker "LIVE" --theme jupiter --t1 "WHAT'S THAT" --t2 "BRIGHT LIGHT?"` does it by itself (themes as before, plus `jupiter` and `saturn` with his own close-up in a ring); look at the result and never repeat yesterday's words. For videos, use `thumbs/picture/v2/mk2.py` on branch `picture-first-thumbs` as the model.
**Live stream thumbnails use the bold look (Greg, 2026-12-22, evening; replaces the six-camera wall of that morning).** `make_thumb.py` with `--kicker "LIVE NOW"` does it by itself through `thumbs/make_bold.py`: two huge lines, one of Greg's photos full frame for the theme (the Moon picture follows the real phase), Greg and/or Sam, three small camera tiles. Photo, color and who appears change with the date. Always use that kicker for the live stream, keep each line to about 9 letters, and look at the result before uploading. `--old-look` gives the camera wall. The daily refresh runs at 6:24 AM ET (was 3:47 PM): viewers peak 9 AM to 1 PM and again 6 to 10 PM.
**Live titles lead with tonight's sky event (Greg said yes, 2026-12-27) and stay SHORT (Greg, 2026-12-29):** "<event> Tonight <emoji> Night Sky Live Cam 24/7" and nothing after it, about 55 characters at most, for example "Jupiter Tonight 🪐 Night Sky Live Cam 24/7". This beats any longer wording in a task. Video titles too: about 55 characters, subject first, no "|" lists. Earth Watch (quakes, storms, volcanoes) stays in the description and the small thumbnail pictures, not in the title. Why: the Earth Watch title of Dec 27 got a 6.6% click rate in its first 7 hours, "Moon Meets Jupiter Tonight" 10.3% on Dec 26. That evening also had the quiz, so it is a hint. The event must be true for most of the US that night.
Keep it to 2-5 words, never the whole title. Every new video and every live title change gets a fresh thumbnail.
- Since 2026-12-30 (Greg approved): server/ons-live.py enforces the Dec 29 short live-title rule in code. Each new broadcast gets the short form "<event> Tonight <emoji> Night Sky Live Cam 24/7" (hard cap 60, emoji counts as 2; fallback "Night Sky Tonight 🔭 Night Sky Live Cam 24/7"), and the live broadcast is shortened too if its title grows long. Description, tags and thumbnail are not touched, and the stream is not restarted.

**Bold live and replay thumbnails (Greg, 2026-12-22: the old ones looked stale).** `python3 thumbs/make_bold.py [name]` writes thumbs/live/: one idea each, huge Anton text, one of Greg's own photos full frame, big surprised Greg & Sam. The seven replays and the live stream were changed that night (`thumbs/live/log.tsv`, earlier pictures in `thumbs/live/old/`). A finished replay never says LIVE; keep the bottom-right corner free for the time stamp; no two replays share a picture idea.

## Weekly video
`ons-weekly` (server, Sundays 10:15 AM ET) makes week-<start>.mp4: 25 s from each night's 9:30 PM ET minute, 720p, under 3.7 MB
(the browser upload tool's limit is 3.8 MB), plus week-<start>.full.mp4. It force-pushes the small file and chapters to this repo's
`weekly` branch when the deploy key /home/ubuntu/.ssh/ons_weekly_deploy exists; the Sunday 2:23 PM scheduled task uploads it from there.

## Sam the mascot and the Greg & Sam cam (2026-12-14)
- chars/sam.svg (from gen_sam.py), chars/greg.svg, chars/cam.svg (from gen_cam.py: round "streamer cam", state classes wave / point / samout on the root svg). build.py inlines them with id prefixes.
- Sam's random entrances follow the clock (samAt/samNear in games-data.js, shared with the play Worker). Spot Sam: chat "SAM" or the phone button (POST /api/sam); 5 stars first, 3 after; results card only for visits the page showed.
- Test: index.html?scene=gallery&sam=3&samact=peekL|peekR|trot|rocket|hang|duo
- Every thumbnail from thumbs/make_thumb.py carries the cam bubble (waving) bottom-left.
- Sam Spotter leaderboard: the Worker keeps every spot in D1 table `sam` (phones by voter id + typed YouTube name, chat as `yt:<channelId>` + YouTube name).
  The stream page relays chat spots to POST /api/samchat with `samkey` from `local.js` (server only, gitignored; only its SHA-256 is in worker.src.js). GET /api/samboard = week (Sunday ET) + all-time. The game's leaderboard round alternates Top Stargazers / Top Sam Spotters; a "New Top Dog" card when #1 changes.
- Board fixes (Greg, 2026-12-24): the channel's own spots (OurNightSkyUS, chat and phone) are left off the Sam Spotter board, `BOARD_OWNER` in worker.src.js; they are still stored. `BOARD_NAMES` gives a name to a phone spotter who never typed one ("Stargazer 93A" = scootamom).
- Cam bubble (chars/cam.svg, gen_cam.py): states wave, point, look, boop, sneeze, moon, yawn, spin, wiggle, samout, sleep (11:30 PM-5 AM ET), xmas (Dec 1-Jan 6 Santa hats). Talks every ~70 s from chars/lines.js (facts, jokes, gags, Sam-isms, sleep talk); decks are shuffled and remembered across reloads. Test: ?asleep=1 / ?awake=1.
- Sam gets wiggly and announces himself ~1 minute before each visit. A new coffee/supporter = Sam happy spin and "A treat for me?!".
- Thumbnails: make_thumb.py picks a random pose (cam-wave, cam-point, sampeek, duo, rocket), never the same twice in a row; Santa hats in season. Older videos: branch `thumbs` (redo/<id>.jpg, batches.tsv).
- Shorts are reaction videos: in mode=short the Greg & Sam cam sits top-left and reacts (shortCam(t) in index.src.html, called from renderAt, so poses and lines follow the video clock). render_short.py needs no change.
- Holiday hats for Sam (samHat in index.src.html, sam_hat in thumbs/make_thumb.py): New Year, Valentine's, St Patrick's, Easter week, July 1-4, fall Oct 20-31, Thanksgiving week, birthday (SAM_BDAY in chars/lines.js). Santa for both Dec 1-Jan 6 except Dec 31/Jan 1.
- **Sam-ta Tracker is OFF since 2026-12-25 (Greg).** Out of `SCN`, `canShow()` refuses it, `santaDue()` and its promos are switched off, Sam's lines about it are gone. The code stays: Sam's sleigh drawings use parts of it. To bring it back in 2027: put `['santamap',45]` back in `SCN` and undo those three switches.
- Sam-ta Tracker, on screen "Greg & Sam's Sam-ta Tracker". On 2026-12-15 Greg asked for the word "Santa" to be replaced with "Sam-ta" everywhere on screen (noradsanta.org stays as the official tracker's address). YouTube titles, descriptions and tags still keep the words "Santa Tracker" beside it for search (scene `santamap`, Christmas season only): preview flights + "takes off in" countdown until Dec 24 6:00 AM ET, then live until Christmas morning (the sleigh follows the midnight longitude along ST_ROUTE, 80 stops on all seven continents, each one further west than the last; just for fun, points to noradsanta.org). Sam rides in the sleigh; the cam announces stops ("SANTA'S AT OUR HOUSE!" at Middle Georgia). Promos: the corner pill alternates with the takeoff countdown, a card every 40 min, Sam lines. Test live: ?scene=santamap&stlive=1

## Cosmic Quiz Show (Saturday family trivia block, 2026-12-14)
- Runs inside the stream on Saturdays 8:00 to 8:50 PM ET, only on dates that have a question set in `SHOW_SETS` (games-data.js). No set for a date = no show, so old questions never repeat. Add next Saturday's set each week: title, questions, `sky` lines (what to look for that night) and `close` lines.
- 150 s slots: intro, one per question (open 105 s, then the answer and fact), live skywatch, winners. `showAt()` makes `roundAt()` return these rounds, so chat (A/B/C, or MYTH/FACT on two-option questions) and phones answer them like normal trivia and the same star scoring applies (5 first right, 3 right).
- Scene `quiz` (index.src.html, "Cosmic Quiz Show"): full-screen question panel + QR/timer panel; hides the game card, QR card, verse and play-along panel while it is up. A "starting soon" chat card runs every 10 minutes for two hours before.
- games-data.js changed, so the play Worker must be redeployed too (`python3 play-worker/build.py`, then `npx wrangler deploy` in play-worker/). Until then phones show the normal rounds during the show and only chat answers count.
- Test: `index.html?showdemo=1&showslot=40&gamedemo=1&showseg=6` (showseg = slot to jump to; showday=YYYY-MM-DD picks a set).

## Meet Greg & Sam and gallery time (2026-12-15)
- In `chars/gen_field.py` Greg gets a full body (legs, boots, second arm) added to the waist-up greg.svg; everywhere else he stays waist-up behind an edge or desk.
- Scene `meet` (50 s, once per cycle): the field animation `chars/field.svg` (made by `python3 chars/gen_field.py` from greg.svg and sam.svg; CSS transforms and opacity only, paused while the scene is off) in a framed window, with a short bio panel. live.ournightsky.us uses the same field.svg (its build syncs it). Test: `?scene=meet`.
- Gallery: four visits per cycle, 68 s each (four photos at 17 s). The place in both photo lists is kept in localStorage (`ons_gal`), so a page reload carries on with the next photo. All 42 Seestar captures and 35 gallery photos come round in about 1.5 hours.

## Driftwood promo (2026-12-15)
- **Twice a day since 2026-12-22 (Greg: lighter on the server):** the first turn after 12 PM and the first after 6 PM ET (`DW_AT` in index.src.html; last one played is in localStorage `ons_dw`).
- Scene `driftwood` (62 s): Greg's own sailing game, whose night sky is the real one. The 60 s gameplay trailer (driftwood/trailer.mp4, 1056x594, muted, made from website/video/trailer.mp4 in the game repo) plays from the start each time, over three still pictures (driftwood/1-3.jpg) that cross-fade if the video cannot play, beside a facts panel with three QR codes: App Store, Google Play, website (URLs in build.py `URLS`: dwios, dwand, dwweb). Facts on screen come from driftwood.nagohcreative.com. Two cam lines in chars/lines.js mention it. Test: `?scene=driftwood`.

## Astronomy Picture of the Day (2026-12-17)
- Scene `nasa` (45 s, once per cycle, and a chat vote option): one APOD picture per visit, newest first, then whichever was shown least recently. Source: `https://science.nasa.gov/wp-json/wp/v2/apod-basic?page=N` (25 a page, no key). The old `api.nasa.gov/planetary/apod` is gone (503).
- Most APODs belong to private photographers and must not go on the stream. The feed's `copyright` field is filled in on EVERY entry, NASA's own too, so `apodFree()` lets a picture through only when the whole credit line is NASA and partner institutions (`APOD_ORG`). 19 of 200 days passed on 2026-12-17. When in doubt it skips; add an institution to the list, never a person.
- If the feed cannot be reached it uses its saved list, then the NASA image library as before. Test: `?scene=nasa`.

## Space News with Greg & Sam (2026-12-15)
- Scene `news` (64 s, once per cycle, after `earth`): Greg and Sam at a news desk, three stories at 21 s each (picture, headline, 1-2 plain sentences, source and release date, "Sam's take"). One headline also joins the LIVE SKY strip. Do not call it "Sky News": that is a TV network's name.
- Stories: `news/today.json` -> `python3 news/make_news.py news/today.json` (needs pillow) -> `news/news.js` and three 1056x594 pictures. Commit and push `news/`. The page reloads news.js every 5 minutes, so never rebuild index.html or bump version.js for a news update.
- make_news.py refuses: anything but 3 stories, text over the limits, sources off its list, stories over 14 days old or on air for 3 days already, pictures not from nasa.gov. Pictures are never stretched. Fix the story, not the checks.
- Use the source's own release date. News sites repost NASA releases a week later as new.
- The scene hides itself when news.js is over 48 hours old. A scheduled task updates it every morning before 7 AM ET.
- Test: `?scene=news`.

## Greg & Sam cartoon Shorts (2026-12-15)
- `python3 shorts/cartoon.py joke.json out.mp4` draws a 17-21 s vertical cartoon: joke, confetti, TRUE SPACE FACT, then a plug for the live stream. Fast mode (Joke of the Day from Jan 5, 2027) draws 12-15 s with the fact in the middle. Voices, music and effects are generated, nothing to license. Takes about 1-2 minutes. Examples in `shorts/examples/`; `--still 0,6,12 x.jpg` saves test frames.
- Every joke used goes in `shorts/jokes.tsv`; never repeat one. Every fact is checked against NASA first.
- A scheduled task makes them; how many a day is set in "Shorts plan". Usual times besides the 3 PM Joke of the Day: the strongest about 15 minutes after upload, then 12:30 PM and 7:00 PM ET. It uses `shorts/queue/` first and keeps three in it. Upload settings: not made for kids, Related video = the channel trailer MP7SDSOf1oc (that is the link viewers can tap; see "RELATED VIDEO" in the Shorts plan), live link in the description.
- Greg's full body comes from `chars/field.svg`, so rerun `chars/gen_field.py` after changing greg.svg.
- Outfits (Greg, 2026-12-16: a different outfit each day): cartoon.py picks Greg's outfit from the publish date (`outfit_for`: everyday outfits in turn, the merch and planets tees twice as often, plus Christmas sweater, elf, red sleigh suit on Dec 24, pajamas on Dec 25, tuxedo and party hat for New Year). Put `"date": "YYYY-MM-DD"` in the joke file when the Short goes public on another day than it is rendered, so the outfit and the holiday hats match that day. `"outfit": "name"` overrides. The drawings are in `OUT` in cartoon.html; add new ones there and to `ROT` or `SPECIAL` in cartoon.py.
- `shorts/scheduled/` also holds the 18 Shorts scheduled for Jan 2 to 14, 2027 (7 jokes and 11 photo Shorts; see "SCHEDULED FRESH SHORTS" in the Shorts plan).
- `shorts/scheduled/` holds jokes that are already uploaded and scheduled (one a day at 3:00 PM ET through 2026-12-31, Dec 24 at 11 AM, Dec 25 at 9 AM). They are logged in jokes.tsv already, so the daily task must not reuse or re-upload them. They are not the queue.
- Every Short's description starts with the live link `https://www.youtube.com/@ournightskyus/live` (it always opens the current broadcast; the Related video points at one broadcast and goes stale when a new one starts). After the app and support lines, add the Discord invite and the 13+ note from `shorts/links.txt`.

## Settings: a different place in every Short (Greg, 2026-12-20: "so many of the same, it's getting redundant"; keep Greg & Sam, change the setting)
- Greg and Sam stay in every Short. What changes is WHERE they are. The old green hill with the aurora is now only one of 19 places: `hills, beach, mars, marssnow, lunar, cabin, desert, station, camp, dome, living, bedroom, city, saturn, mercury, belt, blackhole, northpole, yard`. Each has its own colors, ground, props and sky friend (Moon, Earth, Sun, Saturn, a star, a black hole, an asteroid), and Greg and Sam swap sides.
- **Every task that uses cartoon.py: put `"set"` in the joke file and pick the place that fits the joke** (a Mars joke on Mars, a camping joke at the campfire). Look at the last five Shorts in Studio first: never the same place as any of them, and never two Shorts in one place on the same day. If nothing fits, leave it out and the date picks one (never the green hill, which Greg is tired of; use `hills` at most once in two weeks). `"scene"` is something else (guest characters) and still works in every place.
- Drawn in `shorts/settings.js`, list in `SETS` in cartoon.py. When you have time, add a new place now and then (keep the area behind the speech bubbles calm, white closing text must stay readable). `northpole`, `living` and `cabin` are for winter and Christmas.
- Done 2026-12-20: every cartoon Short scheduled for Dec 21 to 31 was made again in a new place and uploaded with the same title, text and time (new ids in jokes.tsv), plus the Dec 25 Joke of the Day (v-7_4Mx8MUg, so that day is covered). The old copies are Private: **never schedule them again:** 5_XfVI9ADV4, gXuNAWXcauk, 82IPixiXwCQ, NoE8bNhSvdI, XHKJOD9wc38, cQMBjJ_DNrw, MrnigujEYk8, yrsxxcYmEd4, e0y1CxcDWko, DfHv2GGJ7rU, W6ZfDnVQ6B4, wv_IgrCzF7M, NSyEbRN2ABU, z_whmL3Zq9o. Only the sticker Short (PWD_prvQ708, Dec 29) still has the green hill.

## Fresh Shorts: music, Greg, variety and the like and subscribe line (Greg, 2026-12-30: "Let's mix up the music each time, let's get Greg involved sometimes. Let's keep each short new and fresh and yes keep using my pictures make them fun, educational. ... always link back to the channel / or live stream and encourage people to like and subscribe, it's like you're petting Sam when you do.")
Standing rules for every new Short from Dec 31, 2026, all kinds. Shorts already scheduled or published stay as they are unless Greg asks.
- **Music changes every time.** `shorts/music_pool.py` makes 14 original upbeat tracks from scratch (nothing to license): brightpop, chiptune, funk, surf, pizzicato, synthwave, ukulele, ska, disco, march, bossa, ragtime, calypso, electro. `shorts/photo_short.py` picks one that was not used within 6 days of the publish date, before or after, and so does `shorts/cartoon.py` in fast mode or when the joke file names `"music"`. Each render logs date, style, Short and look in `shorts/music_log.tsv`; commit that log with the Short's source. `"music": "name"` overrides. Use `--nolog` for tests and samples.
- **Greg joins sometimes.** Cartoon Greg in the blue planets tee (never the striped shirt) appears in about 1 photo Short in 3, as the straight man or the explainer, with one or two lines of his own (beat type `"g"`). `"greg": true` or `"greg": false` overrides. Sam is still in every Short.
- **Keep each Short new and fresh.** Photo Shorts have 6 looks (hook style: plain, banner or outline; hook and bubble colors; Sam's side and size; fact card colors). The look changes every Short and never repeats the previous photo Short. Vary the hook style too: a question, a dare, a joke setup, a surprising true claim, Sam's reaction. Vary the photo subject from the Short before. Greg's own pictures, fun and educational, with one checked fact.
- **Like and subscribe, tied to Sam.** Every end card carries a Sam line such as "Hit like and subscribe. It's like petting me!" (photo Shorts pick from 4 versions; cartoons say "Like and subscribe! It's like petting Sam!"). Descriptions repeat it. Never tie likes, subscriptions or follows to prizes, drawings, stickers or payments.
- **Always link back.** Every description starts with the live link `https://www.youtube.com/@ournightskyus/live`. The end card shows LIVE 24/7, the live link and "Keep looking up!". Instagram and TikTok captions point to the channel or live stream (link in bio) and ask for a like and follow with the same Sam line.
- No em dashes anywhere.

## Shorts safe area (Greg, 2026-12-31: "text is getting cut off, seems hard to read")
- YouTube covers parts of every Short. Measured on Greg's iPhone, in the 1080x1920 picture: the top 240 px (buttons), everything below about y=1320 (channel, title, links), the right side beyond x=900 from y=1030 down (like, comment, share), and about 50 px trimmed off each side.
- **All words, Sam, Greg and the thing to look at (the meteor!) stay between y=250 and y=1310, x=75 to 1005, and left of x=890 below y=1030.** The background may fill the rest. capture.py, capture_av1.py, photo_short.py and cartoon.html follow this since 2026-12-31. Any new layout or scene must too.
- Sky-camera clips: check where the meteor is. Low in the picture: `"pic_y": 130`. At the left or right edge: `"pic_scale": 0.92` or another `crop_x`.
- Headlines are light letters with a dark edge, never dark letters on a dark sky.
- Shorts uploaded before this fix keep the old layout: a video on YouTube cannot be changed, only replaced.
- **28 scheduled Shorts were replaced the same morning (Greg said yes):** the 10 Quadrantids ones from Dec 31 on and the 18 fresh ones of Jan 2 to 14, same titles, text, times and Related video. The ids in this file and jokes.tsv are the new ones. The old copies are Private, **never schedule them again:** 6wNvfmINCeM, 6uvtVPrJquY, Pfamo7zyYlM, CLFczWBaAIE, ywljWNEwHBE, cw1hN-Aaa7Y, v9H7RUc1UVI, f8cMePHc7QE, xDkSnLyM1Bc, ZmpEzm0fZhw, T0C0fyul83k, Ik5zXm1sOUg, xUZTh9171rQ, WgkvpxZIy-E, XlPExmb5kos, WIAHXwA-TWA, 9STebCjegNs, ezIV_JnOtJo, qqpNPlm2Qx0, Bcu9nLpqN0k, uimULfx_8Ac, PULaAXs90ok, B6YymycYSPQ, QSHMsNop2Bs, HFNn0pKxmx8, I141aQyICiU, CV_OVnSq9Tk, PUFrCdQchtA.
- **The other eleven scheduled Shorts were replaced the same day too (Greg said yes):** New Year joke and Moon spill (Dec 31), the six search Shorts, three dogs (Jan 2), "Planet or Not?" (Jan 4), "A Day Longer Than a Year" (Jan 10). Same titles, text, times and Related video; ids here and in jokes.tsv are the new ones. Old copies Private, **never schedule them again:** V1ZgHHI5HGI, OmxG7WDqkTk, cTAKsBaWgM8, yOVR_Zo8nkY, hblrt81uv80, rFuI2lgswsg, T8Lw1wEo0nA, zUVkQKdDvoA, aRcRL7nwTgM, asVny0CADRc, OzI4EdPkpuU. `shorts/casefiles/case.html` follows the safe area now.
- Jan 1, 2027, 3:00 PM ET has its Joke of the Day: "Do Astronauts Stay Up for New Year's?" (s_DR1nErTfc). Make no other for that day.

## Joke of the Day (Greg, 2026-12-19: at least one joke every day, as a named series)
- **From Jan 5, 2027 (Greg, 2026-12-30): 3 or 4 days a week only.** See "REAL FOOTAGE FIRST" in the Shorts plan.
- **Fast pacing from Jan 5, 2027 (Greg, 2026-12-30):** Joke of the Day cartoons use the same pace as the real-footage Shorts. `shorts/cartoon.py` turns it on automatically when `"pill"` contains `JOKE OF THE DAY` and the `date` is Jan 5, 2027 or later (`"fast": true` enables it for other cartoons). Hook on screen from the first frame, with a quick opening zoom. 12 to 15 s total, including a 2 s live end card. Use 3 or 4 short lines (at most 50 characters each), cut or change every 2.5 s or less, put one checked NASA fact (at most 70 characters) in the middle before the punchline, and keep the rimshot on Sam's punchline. Sam drives the joke. Shorten queued jokes to fit before rendering. Already scheduled Shorts stay as they are.
- One Greg & Sam joke goes public every day at 3:00 PM ET, titled "Joke of the Day: <hook> #Shorts", with `"pill": "JOKE OF THE DAY 🐶"` in the joke file. The daily joke task keeps today and tomorrow covered; extra jokes are only made when there is room.
- It goes out even on days marked full. **No task may move, rename or replace a scheduled Joke of the Day, even to make room for a viral Short:** move another undated Short instead, or use the next day.
- Dec 19 to 31, 2026 are the Shorts in `shorts/scheduled/`, renamed in Studio on 2026-12-19 (their videos still show the old labels). Dec 24's is at 11 AM. Dec 25's Christmas star Short was not renamed, because it is about the wise men's star; the daily task makes a separate joke for that day at 3 PM.

## Music (2026-12-15)
- On the server ffmpeg plays `ambient.mp3` itself, looped, straight from the file (`server/run-stream.sh`; loudness `MUSIC_VOL`, default 0.8). Do not move it back into the browser: with the CPU at about 95% the browser dropped bits of sound, about 8 clicks a minute on air. The page's own player (`?music=1`) is for other hosts only; run-stream.sh switches it off.
- So any new sound made by the page will NOT be heard on the stream.
- Greg (2026-12-15): keep the server inside Oracle's Always Free limits. Make the work lighter, never the server bigger.

## Day and night music (Greg, 2026-12-18: some viewers complained about the ambient sound; he likes it, so it stays at night)
- 7 AM to 8 PM Eastern: `lofi-day.mp3` (26:40 loop, eight original lo-fi songs made by `python3 music/make_lofi.py`, nothing to license). 8 PM to 7 AM: `ambient.mp3`. 20 s crossfade.
- `server/music_mix.py` writes the ffmpeg volume filter when the stream starts; both files loop all the time and only the volumes change, so a switch needs no restart. Daylight saving time is handled.
- Change the hours with `DAY_START` / `DAY_END` (24-hour clock) in `/etc/ons/stream.env`. Without `lofi-day.mp3` the stream plays ambient all day. A new file or new hours are only picked up when the stream restarts.

## Telescope evenings (Greg, 2026-12-18)
- Greg turns the Seestar on every clear evening and wants viewers to know, so they tune in. He now starts around 6:30 PM Eastern because it is dark early (Greg, 2026-12-22; it was 7:30). Always "around 6:30 PM Eastern", "clear evening", "weather permitting": never promise a night. It gets dark later from March on, so ask him for a later time by about early March.
- Where: first row of `events` (`seeRow()`), one LIVE SKY line, three Sam lines, and a chat-style card every 20 minutes from 10 AM to 10 PM ET (test: `?seecard=1`, shows it at once). While the scope is live the row says "Now" and the line is left out. To change the time, edit `seeRow()`, `ltFacts()` and the Sam lines.

- **No black bars beside the telescope picture (Greg, 2026-12-31).** The S50 sends a tall 9:16 picture. `scopeCrop()` takes the sky's own brightness off before it looks for the object (a blue morning sky used to count as the object, so nothing was cropped), and `scopeDraw()` carries the sky color on to both sides. Never enlarged past the frame's own pixels. The Moon guide still works in the dark only. Test: `?scene=scope&mw=day&scopedir=<folder with live.jpg, live.json>/`.

## Viewer count and YouTube quota (2026-12-15)
- **Greg, 2026-12-31: no on-screen 'watching now' viewer count, at any number. Do not bring it back.**
- The internal viewer count comes from the supporters relay (`/live`, reads YouTube's own page, no quota). The Data API is only the backup.
- 2026-12-16: the channel's /live page gave the relay nothing for a while (no id, no count), so the count on air came from the Data API every 5 minutes and showed 1 while YouTube showed 3. Now the page sends the video id it knows (`&v=`) and the relay then also reads that video's watch page (`via` in the answer says which page worked); the relay keeps an answer 60 s instead of 120 s; and while the relay has no count the page asks the Data API every 2 minutes (about 720 units a day at most). The Worker change needs a redeploy (`npx wrangler deploy` in supporters-worker/, or paste worker.js in the dashboard).
- The Data API key has 10,000 free units a day, reset at midnight Pacific (3 AM ET). The page uses about 4,000 to 4,500 on a normal day and at most about 7,600: chat costs 5 units a look (every minute while people chat, around the 9 PM prayer and during the quiz show; every 2 minutes when quiet; every 5 when ahead of budget), likes 1 unit every 5 minutes.
- Meter: localStorage `ons_q` = {d: Pacific date, u: units the page used today, over: when YouTube first refused}. Read it on the server with `python3 ~/ons-live/server/ons-quota.py`.
- On Dec 15 the quota ran out at about 5:30 PM ET when the page alone should have used about 5,300. Only one copy runs on the server and OBS on the Mac mini was closed, so either something else uses the same key or chat costs more than documented. Not confirmed; Google Cloud's usage page for the API would show it (needs Greg's sign-in).

## Classroom Sky Crew (2026-12-15)
- For teachers and homeschool families. Teacher page: https://live.ournightsky.us/classroom/ (repo ONSLIVE, `classroom/index.html`, hand-written). A teacher picks a grade from a fixed list, an optional class nickname (22 characters, filtered) and a town. No student names, no free text on screen.
- Worker: POST `/api/class` saves to D1 table `cls` (kept 400 days) and adds a `class` event to the feed; GET `/api/classes` = newest 60 plus totals. One check-in per network every 6 hours.
- Stream: scene `class` (52 s, once per cycle, after `meet`): today's sky question on the left (answer appears at 42% of the scene), roll call and a QR code to the teacher page on the right. A new class gets a welcome card, a cam line and a pin on the viewer map. Chat: `!class <class name>, <city>` does the same from chat (this stream only, not saved in the Worker).
- `classroom-data.js`: `CLASS_Q` (one science-only question a day by Eastern date, `classQ()`) and `CLASS_GRADES`. build.py injects it. After changing it, copy it to ONSLIVE `classroom/classroom-data.js` too. The grade list is repeated in `play-worker/worker.src.js` (`GRADES`).
- Printables: `python3 missions/build_classroom.py` (playwright + Chrome) makes the quick-start guide and the certificate from their `.src.html` files; copy the PDFs to ONSLIVE `missions/`.
- Classroom materials are science only. The teacher page says plainly that the stream itself carries a verse, prayer requests and the 9 PM ET prayer.
- Test: `?scene=class&class=20`.

## Live space station and satellite tracker (2026-12-16)
- Scene `iss` (64 s, once per cycle, after `driftwood`): 32 s of a globe seen from above the space station (trail, next half hour, height, speed, sunlight or shadow, what is below, next bright pass for the city on screen), then a world map with eight satellites (`SATS` in index.src.html). The numbers are calculated live on the page.
- Orbit data refreshes twice a day, 15 s between satellites: CelesTrak first, then wheretheiss.at (ISS) or tle.ivanstanojevic.me, then the starting set in `sats/tles.js`. CelesTrak blocks heavy users, so never ask more often. One failure there and the rest of that round uses the backups. Newest sets are kept in localStorage `ons_sats`.
- Orbit data over 14 days old, or a forecast for more than a day ahead, is refused: that satellite drops off, and without the space station the whole scene is skipped.
- `sats/places.js` (made by `python3 sats/make_places.py`, Natural Earth, public domain) names the country or sea below.
- Not included: Terra (NASA stopped new observations on Dec 1, 2026).
- Cost: 7 to 26 ms per globe frame in testing, 1 to 3 ms for the map, each once a second (keep it at that: the server CPU is nearly full). Test: `?scene=iss`.

## Shorts plan (Greg, 2026-12-16: push the likely winners out sooner, build on the Greg & Sam jokes)
- **Newest decision (Greg, 2026-12-30): from Jan 5, 2027 most Shorts use real footage and joke cartoons are fewer.** Every task reads "REAL FOOTAGE FIRST" at the end of this section; from that day it beats older mix rules.
- **RELATED VIDEO (Greg, 2026-12-26; beats every task's own wording and every "the live broadcast" further down): never pick a live broadcast.** Broadcasts now end three times a day, so that link dies the same day. Use the channel trailer **MP7SDSOf1oc** ("My Dog Runs a LIVE Space Show") for jokes, cartoon questions, news and announcements. Shorts with a matching long video still use that one. The first line of the description stays the live link.
- What the numbers said on Dec 16: the first three Greg & Sam jokes got 1,086, 835 and 806 views in 11 to 14 hours. The 18 other Shorts published since Nov 30 have a median of about 255. Best of those: sky cam cat (1.2K), "Why does the Moon seem to turn overnight?" (800). Weakest: "look here tonight" guides (47 to 234).
- Status: running. Greg approved it on 2026-12-16 and the four scheduled tasks (jokes x3, one sky Short, weekly video with A/B thumbnails, Monday report) have the new instructions; first runs Dec 17.
- **Sam is in every Short (Greg, 2026-12-19).** Real Sam (Greg's own photos and clips) or cartoon Sam. No new Short without him. The daily sky Short is now a cartoon Greg & Sam "why/how" question made with `shorts/cartoon.py` (template: `shorts/examples/sky-question.json`), not `render_short.py`.
- **One shared daily plan, so the tasks do not collide (Greg, 2026-12-19). These rules win over any task's own wording; the dated TEST below wins over these.**
  - Hard limit: 5 Shorts a day, published plus scheduled, all kinds together, 60 minutes apart, 9 AM to 9 PM ET. Count the day in Studio first.
  - Joke task (8:38 AM): fills the day only up to FOUR, so one place stays free for the daily sky Short. The Joke of the Day (3 PM) always comes first and may be scheduled a day ahead; extra jokes only if they fit. What does not fit stays in `shorts/queue/`; extra jokes never spill over to tomorrow.
  - Sky Short task (1:41 PM): takes the fifth place. If the day already has five, or already has its sky Short, it makes nothing that day and nothing spills over to tomorrow.
  - Trend radar (7:44 AM and 4:44 PM): at most one Short a run. On a full day it moves one undated cartoon joke (never a Joke of the Day) to the next day with room.
  - Never move, replace or pull forward: real-Sam Shorts, any Joke of the Day, the jokes in `shorts/scheduled/`, anything tied to a date. Only Shorts with Sam may be pulled forward.
  - Taken down on purpose because Sam is not in them, never schedule them again: vaXFFIO3WvE (Algol), 4xXFoAxLC04 (The Longest Night of the Year).
- **Dec 19, 20 and 21, 2026: the joke task uploads nothing (log the views and finish).** Dec 19 is full at five: 9 AM Roman, 11 AM real Sam UFO, 1 PM hidden planet, 3 PM, 4:30 PM. Dec 20 has four: 10 AM asteroid, 12:30 PM Voyager, 3 PM, 4:30 PM real Sam nap. Dec 21 has four: 9 AM, 10 AM, 3 PM, 5 PM real Sam-ta Tracker. The sky Short is the fifth on Dec 20 and 21. One exception: a `00-viral-*.json` file in the queue goes out the same day and an undated joke moves to make room.
- **Dec 21, 2026 is now full at five:** Greg asked for the Moon halo Short (HdZ4v2iC9H0, 12:30 PM ET, source `shorts/captures/2026-12-21-moon-halo.json`). It is that day's sky Short, so the sky Short task makes nothing on Dec 21. No task may move it.
- **TEST: two Shorts a day, Dec 22 to 28, 2026 (Greg, 2026-12-19). For these days this beats every number above.** Each day gets the Joke of the Day (3 PM) and ONE sky Short, nothing else. Why: the five Shorts of Dec 18 had only 12 to 31 views each the next morning, against 173 to 643 for Dec 17's, and we want to see whether fewer a day does better.
  - Joke task: keep the Joke of the Day covered, upload NO extra jokes, pull nothing forward, and still log the views.
  - Sky Short task: make one only if the day has no sky Short yet. Already there (make none): Dec 22 supermoon (FaBcFVkUVy0), Dec 23 Biggest Full Moon, Dec 25 Good News of Great Joy, Dec 27 The Moon Meets Jupiter and Mars, Dec 28 You Can't See a Black Hole (iA8fChuKJ2Q, moved from Dec 22 for this test). Dec 24 and Dec 26 are filled too since Dec 21 (Greg asked for the Moon halo videos in the rotation): Dec 24 Your Hand Fits the Moon's Ring (Z9MhCS_xIkg, 4:30 PM ET) and Dec 26 The Sky Drew a Circle Around the Moon, Psalm 19:1 (-RsZlyxMelU, 4:30 PM ET). So it makes none on any day of the test. No task may move these two.
  - Dec 25 has three on purpose: Good News of Great Joy, Sam's Christmas wish, and the Joke of the Day.
  - Trend radar: a story that truly qualifies may still go out (Greg, 2026-12-18); it is the only extra. Note it in the results, because it muddies the test.
  - **The Dec 22 to 28 result does not count (health check, 2026-12-27).** YouTube confirmed a fault that cut Shorts reach (posted Dec 20, marked fixed Dec 21), and other creators still reported it on Dec 27: https://support.google.com/youtube/thread/482113939 . Do not judge the jokes, a format or the number a day from those days, and do not send Greg the Dec 29 comparison. Keep logging the views.
- **QUADRANTIDS COUNTDOWN (Greg, 2026-12-28, 9:34 PM: "as many shorts as you can... pull out some scheduled shorts"; beats every number and the two-a-day test below, Dec 28 to Jan 3).** 16 Shorts from his own meteor clips, all uploaded and scheduled. **No task may move them or make another sky or meteor Short for Dec 29 to Jan 3.** The Joke of the Day still goes out at 3 PM every day; no extra jokes.
  - 12-28 now (10 PM): This Meteor Lit Up Our WHOLE Camera (8MYse6yTMUo)
  - 12-29 12:30 PM: This Meteor Left a Trail That Kept GLOWING (PkZp4pVLT_Q)
  - 12-29 7:00 PM: This Meteor Shower Has Only ONE Good Night (7WFohH2q8nE)
  - 12-30 9:30 AM: How Many Meteors Can You Count? (J9eSQbYP-T8)
  - 12-30 12:30 PM: A Meteor Lit Up the CLOUDS! (kSDOstx_nzA)
  - 12-30 8:00 PM: This Meteor Shower Is Named After a LOST Constellation (Y185-Mys5mY)
  - 12-31 9:30 AM: You Have ONE Second to Find the Meteor (in5kMXOg0Iw)
  - 12-31 12:30 PM: You're Watching Meteor Showers WRONG (C2nowJUlg0Y)
  - 12-31 7:00 PM: Meteor vs. Moon: Who Wins? (IO23MF0R0p4)
  - 01-01 9:30 AM: Meteor or Satellite? We Honestly Don't Know (--YOl2wMuEQ)
  - 01-01 12:30 PM: This Meteor Shower Comes From a Mystery Rock (8Wmln4FBBYU)
  - 01-02 9:30 AM: Did You Catch It? A Real Meteor on Our Sky Camera (kLPkzF1r9io)
  - 01-02 12:30 PM: Cloudy for the Meteor Shower? Don't Give Up Yet (_p4-ggoL4l8)
  - 01-03 9:30 AM: TONIGHT: The Quadrantid Meteor Shower (SQ4im0yauBQ)
  - 01-03 12:30 PM: Will You REALLY See 100 Meteors an Hour Tonight? (UlWvCspdyTw)
  - 01-03 7:00 PM: Watch the Meteor Shower With Us TONIGHT (3UTUjrZIRdI)
  - **Dec 29 has six on purpose (Greg asked, 2026-12-28, 10:15 PM):** "We May Have Found FOUR Comets!" (a4EbE-dQmuw, 9:30 AM ET, his four endorsed Sungrazer reports), plus a channel post at 10:00 AM. No task may move it or add more that day. Made with `shorts/comets/report.py` (source `shorts/comets/2026-12-29-four-comets.json`): reuse it for new reports, always "possible comet" until confirmed.
  - Dec 29, 30 and 31 are full at five. Jan 1 to 3 have room for the Joke of the Day only. A trend radar Short goes out only if it truly cannot wait.
  - Related video: all 16 point at the Quadrantids video AQLiuARGrPw since Dec 30, 4:30 PM ET (done, schedule unchanged). Views then: 8MYse6yTMUo 100, PkZp4pVLT_Q 48, 7WFohH2q8nE 48, kSDOstx_nzA 42, J9eSQbYP-T8 31.
  - **This ends the two-a-day test: do not send the Jan 5 comparison as a test of how many a day.** On Jan 5 compare the 16 with the jokes instead (median views and stayed to watch at the same age) and say which hooks held people. YouTube's Shorts fault may still be showing.
  - After Jan 3: do not reuse these videos; "tonight" ones are out of date on Jan 4.
  - Made with `shorts/captures/quadrantids-2027/make.py` (normal speed, then 0.35 speed, looped) and `shorts/capture_av1.py`: same as capture.py but AV1, which keeps the sky grain at the 3.8 MB upload limit. Use capture_av1.py for sky-camera clips from now on.
- **TEST AGAIN, one more week: two Shorts a day, Dec 29, 2026 to Jan 4, 2027 (Greg said yes, 2026-12-27). Same rules as the test above.** The Joke of the Day plus ONE sky Short, and the sky Short is a real camera clip or photo of Greg's where there is one, because those hold viewers best (28 days to Dec 26: sky camera cat 54%, 8 Real Meteors 53%, UFO 49% stayed to watch; all Shorts 39%).
  - **Swap (Greg, 2026-12-28):** "Planet or Not? 4 Mystery Stars" (5luuuRfwqxI, Dec 29, 4:30 PM ET, source `shorts/casefiles/`) took the place of "A Day Longer Than a Year" (f3C4BhViNxg), which moved to **Jan 2, 4:30 PM ET** and is that day's sky Short: make none for Jan 2, and move neither.
  - **Real Sam Shorts moved in (Greg, 2026-12-28, 9:32 PM: "replace something scheduled"; beats the swap above for Dec 29).** Dec 29, 4:30 PM ET "I Told My Dog Pluto Isn't a Planet" (eBLi7IUx8xg) and Dec 31, 4:30 PM ET "My Dog Spilled the MOON" (f9GOX9jAIUM) are uploaded and scheduled, and each IS that day's sky Short. "Planet or Not?" (5luuuRfwqxI) moved to **Jan 4, 4:30 PM ET** and is that day's sky Short. The Seven Sisters capture moved to Jan 14. "The 3-Body Problem, Explained by Dogs" (BIu_xjOwEeM; Greg's OK on the woman in the clip, 9:47 PM) is the sky Short for Jan 2, 4:30 PM ET, and "A Day Longer Than a Year" (f3C4BhViNxg) moved to **Jan 10, 4:30 PM ET** as that day's sky Short. The sky Short task makes none on Dec 29, Dec 31, Jan 2, Jan 4 and Jan 10; no task may move these five.
  - Already set, move nothing: Dec 29 three (sticker, joke, Pluto), Dec 30 comet naming, Dec 31 Moon spill, Jan 1 find Saturn, Jan 2 three dogs, Jan 4 "Planet or Not?".
  - (Done, see the Quadrantids countdown: Jan 3 is set.) Old note: make a capture with `shorts/capture.py` from `meteors/` or `gallery/seestar/`, not a cartoon question. For Jan 3 use one of Greg's meteor clips (Quadrantids night) with the clip's own date, never as if it were filmed that night. Pick a clip that has not been a Short of its own (check Studio and jokes.tsv). If none fits, a cartoon question is fine.
  - Jan 5: the joke task compares Dec 29 to Jan 4 with Dec 15 to 17, both kinds (joke, real capture), at about the same age: median views AND stayed to watch. If nearly every new Short is still under about 20 views, say that YouTube is not showing them and that the test cannot decide anything yet. Then ask Greg how many a day. Until he answers, stay at two.
- **Dec 30, 2026 has its sky Short (Greg, 2026-12-26):** "If I Discover a Comet, Do I Get to Name It?" (C7md0jSJYxw, 5:30 PM ET, source `shorts/search/2026-12-30-name-a-comet.json`), beside the 3 PM Joke of the Day. The sky Short task makes none that day and no task may move it. If his report is confirmed or withdrawn before then, check its wording (it says "may have spotted").
- **SEARCH SHORTS (Greg approved 2026-12-25): already uploaded and scheduled; each one IS that day's sky Short, so the sky Short task makes none on these dates and no task may move them.** Built from YouTube searches Greg saved. Jan 1 find Saturn (fo--C6auQ7Q), Jan 6 four planets (ajDIu8Karn8), Jan 8 constellations (f-w-Zw2gNFo), Jan 9 reasons to look up (k-j0_4Bc0Yk), Jan 11 see a galaxy (-xiLoMj_cyM), all 4:30 PM ET, and Jan 13 Saturn's rings (mkvGwnp4F4w, 5:30 PM ET). Sources in `shorts/search/` (not the queue). Related video = the channel trailer. Once the long video "How to Find Saturn in the Sky Tonight" is public (planned Jan 13, 4 PM ET), point fo--C6auQ7Q, ajDIu8Karn8 and mkvGwnp4F4w at it. Do not repeat these questions.
- **REAL CAPTURES on Tuesdays and Thursdays (Greg approved 2026-12-20; starts Thu Dec 31, 2026).** On those days the day's one sky Short is Greg's own photo or sky-camera clip, not a cartoon question. Same place in the plan, same limits (still two a day). Every other day keeps the cartoon question. This beats the sky task's wording "a cartoon ... NOT render_short.py".
  - Make it with `python3 shorts/capture.py shorts/captures/<date>-<name>.json out.mp4` (format at the top of capture.py). Ready and checked: Jan 7 Orion, Jan 12 Wizard, Jan 14 Seven Sisters. If a date has no file, write one in the same shape. The Jan 5 meteor was used early (Jan 2); Jan 5 needs a new one, not a meteor.
  - Dec 29, 2026 is already full (sticker Short, joke, Pluto): make nothing that day.
  - Only Greg's own pictures and clips: `gallery/seestar/`, `meteors/`, or new files he adds. Numbers (photos, minutes, dates) only from seestar.json or meteors.js. Skip a target whose name is unknown. Do not call a meteor a fireball unless it was reported as one.
  - Hook in the first half second: best frame plus at most 28 characters. Sam stays in the corner and gets one line, because Sam is in every Short.
  - Until Jan 9, 2027 never show a Mystery Object before its answer has been given on the stream (`mystery-data.js`).
  - Log it in jokes.tsv like the others, with "capture" at the start of the joke column.
- **RELATED VIDEO TEST (Greg approved 2026-12-20): Dec 31, 2026 to Jan 14, 2027.** Capture Shorts and any halo, Seestar or meteor Short point their Related video at the matching LONG video. Everything else (jokes, cartoon questions, news, announcements) uses the channel trailer (since 2026-12-26). This beats the tasks' wording for those Shorts only. The first line of the description stays the live link.
  - Moon halo: CyWZA5Tt1tg. Orion, Horsehead, Pleiades: Pan6NiFzE40 (How to Find Orion, with Job 38). Rosette: oc4o9Bo-qDs. Meteors: Greg's newest meteor guide if one is public (a Quadrantids guide only through Jan 4), otherwise woCSJHaObjE. Any other target: Pan6NiFzE40.
  - On Jan 15 the sky Short task compares them with the two weeks before: views of those long videos that came from Shorts (Studio > the long video > Reach > traffic sources), against what the live stream got. Tell Greg in plain words and ask whether to keep it. Until he answers, use the channel trailer.
- Viral-news jokes: sources in `shorts/viral/` (already uploaded, not the queue). cartoon.py has guest scenes for them (`roman`, `hidden`, `rock`, `voyager`) and an optional NASA `photo` with `credit` on the fact card.
- Mix: up to three Greg & Sam jokes a day plus one sky Short built on a "why" or "how" question, starring Sam. Sam-in-character lines lead (the best joke was one).
- Strongest first: the best new Short goes out right away, the rest the same day, at least 60 minutes apart, 9 AM to 9 PM ET, at most 5 a day. Only a Short tied to a date waits for its date. Nothing evergreen sits in the schedule.
- `shorts/queue/` holds checked, unused jokes, numbered best first. Use these before writing new ones; delete the file once uploaded and log it in jokes.tsv. Keep 3 or more in the queue.
- `python3 shorts/results.py` logs views once a day; `--report` compares Shorts at about 24 hours. Decide on at least 10 Shorts of a kind, not one hit.

- **REAL FOOTAGE FIRST (Greg, 2026-12-30: "Yes let's do that and you can use any image you want from my instagram feed it has a lot of images"). Starts Tue Jan 5, 2027. From that day this beats the mix lines above and below it.** Why: Studio, Dec 30. Shorts are 90% Shorts feed traffic. Stayed to watch: recent joke cartoons 30% (B1OFFVV2zYY, PBER6Pq6_j0), meteor clips 47 to 52% (8MYse6yTMUo, kSDOstx_nzA), the sky camera cat 54% (1oR91kyKZhw), mid-December jokes 41 to 42%. No restrictions or notices on the channel. Daily Shorts views fell from 2,000 to 5,000 (Dec 14 to 17) to 100 to 400 after Dec 23, mostly lost feed distribution. Shorts that people stop scrolling for get more feed, and Greg's real footage holds them best.
  - **Through Jan 4 nothing changes.** The Dec 29 to Jan 4 two-a-day week, the Quadrantids countdown, the scheduled Joke of the Day for Dec 31 and every Short already scheduled stay as they are. No task may move them.
  - **The mix from Jan 5:** most Shorts are real footage of Greg's: sky camera meteor clips, Seestar and telescope captures, and Greg's own astrophotos (his Seestar folder and his Instagram @ournightsky.us). Sam is still in every Short: on screen the whole time in the corner, with at least one line of his own.
  - **Joke of the Day: 3 or 4 days a week, not every day.** Normally Tuesday, Thursday and Saturday at 3 PM (Monday at 3 PM for a fourth in a week with an especially good joke or a sky event), titled "Joke of the Day: ..." as before. This changes "at least one joke every day" (Joke of the Day, 2026-12-19) from Jan 5. When the joke fits, tell it over real footage instead: Sam says the joke over a meteor clip or one of Greg's photos. Extra cartoon jokes beyond the Joke of the Day stop, unless Greg asks. Unused jokes stay in `shorts/queue/`.
  - **How many a day does not change here.** The Jan 5 check-in still asks Greg how many a day. Until he answers, stay at two a day: one real-footage Short, plus either the Joke of the Day (3 or 4 days a week) or a second real-footage Short of another kind on the other days. The hard limits stay: at most 5 a day, 60 minutes apart, 9 AM to 9 PM ET.
  - **Who makes what from Jan 5:** the sky Short task (1:41 PM) makes the day's main real-footage Short, unless the day already has a scheduled sky Short (leave those and make nothing extra for that place). The joke task (8:38 AM) makes the Joke of the Day on joke days and, on the other days, one real-footage Short of a different kind at 3 PM (or a joke told over real footage). Check Studio first so the two tasks never use the same clip or photo. No task pulls extra jokes forward.
  - Real-footage kinds, in order of preference: (1) a sky camera meteor clip not used as its own Short yet (check Studio and jokes.tsv), made with `shorts/capture_av1.py`; (2) a Seestar or telescope capture, with `shorts/capture.py`; (3) one of Greg's astrophotos with fast cuts, a joke from Sam and a checked fact, with `shorts/photo_short.py` (below). Vary them: not the same kind, target or photo two Shorts in a row.
  - Photo Shorts: pick from `shorts/photos/` (curated set, catalog in `shorts/photos/catalog.tsv`) or `gallery/seestar/`. Greg's own pictures only, including all of gallery/instagram/ (Greg approved his Instagram feed on 2026-12-30). Name the target only if the catalog or seestar.json names it; otherwise describe what is seen ("a glowing nebula"). Give the photo's own date in the credit line when known. Never present a comet as a new discovery. Every fact checked against NASA first. Any image that is not Greg's must be public-domain NASA or a licensed source, and is always credited. No striped shirt: Greg wears the blue planets tee, or the black OURNIGHTSKY.US tee at the Space News desk.
  - Descriptions start with the live link `https://www.youtube.com/@ournightskyus/live`. Related video: the channel trailer MP7SDSOf1oc, or the matching long video (the Related video test through Jan 14 still applies to capture, halo, Seestar and meteor Shorts, and to photo Shorts too). Never a live broadcast.
  - Titles lead with the subject, about 55 characters. Log every one in jokes.tsv, with "photo", "capture" or "meteor" at the start of the joke column.
  - No em dashes in copy. End with "Keep looking up!".
  - **Check-ins:** both the Jan 5 and the Jan 15 check-ins report stayed to watch by type (meteor clip, Seestar capture, photo Short, joke cartoon, joke over real footage). On Jan 5 the joke task still compares Dec 29 to Jan 4 as written above, and breaks those results down by type too. On Jan 15 the sky Short task compares Jan 5 to 14 by type, at about the same age, and tells Greg in plain words. Decide on at least 10 Shorts of a kind where there are that many.
  - **Fast, funny real-footage Shorts (Greg, 2026-12-30: "I need them to be more fast paced with a hook and funny").** For all new real-footage and photo Shorts: the first second decides whether the Shorts feed swipes.
    - **Hook in the first second:** big, bold curiosity or joke text fully on screen from frame 0 (no fade-in), with a quick zoom punch-in in the first 0.5 s. Keep hooks scientifically accurate.
    - **12 to 15 s total**, including a quick 2 s LIVE 24/7 end card with "Keep looking up!" and the live link.
    - **Beats of 2.5 s or less** (1.5 to 2.5 s): hard cuts between different crops and zooms, punch-ins on details and quick whip pans, never one slow pan. Short text (at most 40 characters) pops or bounces in on each beat.
    - **Funny, driven by Sam:** setup, Sam's reaction bubbles, and a **punchline with a sound** (rimshot, boing or bark), with Sam bouncing in. Check `shorts/jokes.tsv` so jokes do not repeat. Family-friendly.
    - **One checked science fact in the middle.** Upbeat, bright music, louder than the lo-fi.
  - **Photo Short renderer:** `python3 shorts/photo_short.py photo.json out.mp4 [--still 0.5,6,12 still.jpg]` (needs playwright + chromium, ffmpeg, Pillow and numpy). 1080x1920, 12 to 15 s, H.264 (x264 veryfast), under 3.7 MB. Portrait photos fill the frame; square and landscape photos, or any photo with `"fit": true`, sit on a blurred copy of themselves. The photo credit stays at the bottom. Format (`hook`, `beats` with type `t`, `s`, `f` or `p`, `sfx`) at the top of the script. Samples made Dec 30: Greg's Orion Nebula, `shorts/photos/mac-img-1054.jpg`, and the full Moon, `shorts/photos/mac-img-1394.jpg` (not uploaded).

- **SCHEDULED FRESH SHORTS, Jan 2 to 14, 2027 (Greg, 2026-12-30):** 18 Shorts are already uploaded and scheduled on YouTube (7 Joke of the Day at 3:00 PM ET, 11 photo Shorts at 12:30 PM ET). The Joke of the Day slots on **Jan 2, 3, 5, 7, 9, 12 and 14, 2027** are filled: make no other Joke of the Day for those days. **No task may move or replace any of these 18.** Count them toward each day's limit and use different times for any other Short. All 18 are logged in `shorts/jokes.tsv`, their sources are in `shorts/scheduled/` (not the queue), their music is in `shorts/music_log.tsv`, and the 11 photos are marked used in `shorts/photos/catalog.tsv`. Do not re-upload them or reuse their jokes or photos.
  - Jan 2 3:00 PM ET: Joke of the Day: Why Is Earth Closest to the Sun in Winter? (5XgrPImmr-4; Joke of the Day)
  - Jan 3 3:00 PM ET: Joke of the Day: Sam Wants to Catch a Shooting Star (0z9oWuL9Efg; Joke of the Day)
  - Jan 4 12:30 PM ET: Andromeda Galaxy: Sam Found a Space Egg? (shpSJZKTS2Q; photo Short, shorts/photos/mac-img-0133.jpg)
  - Jan 5 12:30 PM ET: Orion Nebula: Sam's First Day as Star Sitter (2MlG2MXduq8; photo Short, shorts/photos/mac-img-1054.jpg)
  - Jan 5 3:00 PM ET: Joke of the Day: Is the Sun a Puppy? (Y4L7cof0Ky0; Joke of the Day)
  - Jan 6 12:30 PM ET: Horsehead Nebula: There's a Horse in This Photo (gCccdy0L8AI; photo Short, shorts/photos/seestar-img-2039.jpg)
  - Jan 7 12:30 PM ET: Whirlpool Galaxy: Sam Wants to See It Spin (XmXyEwZuX4U; photo Short, shorts/photos/seestar-img-4743.jpg)
  - Jan 7 3:00 PM ET: Joke of the Day: Do Astronauts Drink Bathroom Water? (bhES0HXlgN0; Joke of the Day)
  - Jan 8 12:30 PM ET: California Nebula: Sam Looked for the Beach (TperzLkDcBY; photo Short, shorts/photos/seestar-ngc1499.jpg)
  - Jan 9 12:30 PM ET: Rosette Nebula: Is That a Giant Space Flower? (24UbYZxc4JQ; photo Short, shorts/photos/mac-img-1042.jpg)
  - Jan 9 3:00 PM ET: Joke of the Day: Sam's Zoomies to Mars (M_YtXeO3NYc; Joke of the Day)
  - Jan 10 12:30 PM ET: Comet Tsuchinshan-ATLAS: Sam Tried to Fetch It (IyseRyxz6fQ; photo Short, shorts/photos/mac-stacked-12.jpg)
  - Jan 11 12:30 PM ET: North America Nebula: Sam Found a Map in Space (4hlcY_jBAQ0; photo Short, shorts/photos/seestar-ngc7000.jpg)
  - Jan 12 12:30 PM ET: Wizard Nebula: Sam Asked for a Magic Trick (Wo5CUBEARMA; photo Short, shorts/photos/seestar-ngc7380.jpg)
  - Jan 12 3:00 PM ET: Joke of the Day: Why Is the Moon Following Sam? (j1GsMyQPciE; Joke of the Day)
  - Jan 13 12:30 PM ET: Ring Nebula: Who Dropped a Ring in Space? (imUA4JhEB3A; photo Short, shorts/photos/mac-img-1048.jpg)
  - Jan 14 12:30 PM ET: Full Moon Jan 22: Sam Starts Howl Practice (x_lLWCZBAc8; photo Short, shorts/photos/mac-img-1394.jpg)
  - Jan 14 3:00 PM ET: Joke of the Day: Sam Wants to Bury a Bone on Saturn (OC6kD8FPjoc; Joke of the Day)
  - The three files left in `shorts/queue/` on Dec 30, 2026 (`08-the-sun-has-spots.json`, `09-astronaut-water.json`, `10-zoomies-to-mars.json`) are the same jokes now scheduled for Jan 5, Jan 7 and Jan 9: **skip them**, do not upload them.
  - The prepared captures `shorts/captures/2027-01-07-orion-baby-stars.json` and `shorts/captures/2027-01-12-wizard.json` repeat subjects that now have photo Shorts (Orion on Jan 5, Wizard on Jan 12). Pick a different photo or subject instead.
  - Six extra rendered photo Shorts (Pleiades, Helix, Veil, aurora, Triangulum, Eagle) were held back and are not uploaded or scheduled.

## A/B tests (Greg, 2026-12-16: use YouTube's A/B testing from now on)
- Only long videos: YouTube does not allow it for Shorts, scheduled lives, private or made-for-kids videos (live replays are allowed). Computer only: video details > "A/B Testing" in the Title box or under Thumbnail, up to 3 versions, winner = most watch time, up to 2 weeks.
- Status: the first four thumbnail tests started 2026-12-16 (Star of Bethlehem, Moon halo, Orion, longest night). Do not change those videos' titles or thumbnails until each has a result in tests.tsv.
- Every new long video gets one, thumbnail only at first (change one thing at a time). Version A = the current thumbnail, B and C in `thumbs/ab/<video id>-b.jpg` and `-c.jpg`. Versions must differ in idea, not just color.
- Changing the title or thumbnail during a test stops it: check `thumbs/ab/tests.tsv` first. Log start, result and the lesson there.
- Shorts: compare by kind in results.tsv instead.

## Deep Sky Hunter (2026-12-16)
- Scene `deep` (75 s, once per cycle, after `voyager`): results from Greg's Deep-Sky Blink scanner (comets.ournightsky.us/deepsky.html, repo ONS_SOHOHUNTER `pipeline/deep_sky`), which searches old ZTF, Pan-STARRS1 and NEOWISE archive pictures for objects that moved or appeared.
- First 22 s: how Greg & Sam search (four steps, the "could it be a planet?" box). Then up to three leads share the rest: the two best uncataloged leads scoring 60 or more, plus one known object the software re-found by itself ("Test passed"). The left window flips through the real archive pictures with the dot circled; the small tile is the same picture with the stars subtracted.
- Data since 2026-12-28: the public summary, see "Public summary" below. New results reach the stream by themselves. Never rebuild the page for new results.
- Left out: artifact suspects, anything reviewed as an artifact, and leads whose dot falls outside its own cut-out (the strip of a fast mover can miss it).
- Wording rules: an uncataloged lead is an "unconfirmed lead", never a discovery; the Minor Planet Center confirms new objects. Two sightings are called two sightings (a line through two points proves nothing). Fast movers are "more likely a small asteroid"; a far-off planet would show in the scanner's slow lane, which is empty so far.
- One line also joins the LIVE SKY strip. Cost: one small picture drawn every 1.1 s. Test: `?scene=deep` (`&deep=40` changes the length).

## "Up next" line (Greg, 2026-12-16)
- A small pill at the top center (`#upN`) says what comes next for the last 10 seconds of each screen. No ticking countdown: Greg agreed it would pull eyes off the sky. Halfway through a screen it can also tease Space News, the space station or the meteor clips when they are about 4 to 6 minutes away (each at most once in 15 minutes).
- `nextUp()` makes the same choice as `scene()` for the moment the screen ends, without side effects (chat vote, prayer, quiz show, Sam-ta, aurora, skipped screens). Change one, change the other. Screens are timed only through `hold()`. Both share `canShow()`.
- A new scene needs a line in `NX`. Not shown during the prayer, the quiz show or a launch countdown.
- Experiment: compare average watch time on the stream for the weeks before and after Dec 16.

## Greg's T-shirts (Greg, 2026-12-16: no more striped shirt)
- `chars/greg.svg` now wears a blue planets tee with short sleeves (`g-tee-p`), so the cam, the field scene, thumbnails and new Shorts get it. `g-tee-m` is the black Our Night Sky merch tee ("Collage Edition" from ournightsky.printify.me): Greg wears it at the Space News desk (CSS on `#news .nwG`) and on some joke days. Keep the desk low enough that OURNIGHTSKY.US can be read.
- After changing greg.svg run `python3 gen_field.py` and `python3 gen_cam.py` in chars/, then build. In shorts/cartoon.html outfits with `tee:1` have bare arms; all others get long sleeves and a collar back.
- Videos that are already made or scheduled keep the old shirt. live.ournightsky.us has its own copies (synced 2026-12-16); after another change run `src/build.py --sync` there.

## Comets in the sky right now (2026-12-17)
- Scene `comets` (60 s, once per cycle, after `events`): three comets a visit, 20 s each, carrying on where the last visit stopped (`ons_cmi`). Left: a finder chart (north up, the comet's 3-week path in gold, a tail pointing away from the Sun). Right: name, brightness, distance, what you need to see it, where to look from the US, one fact, and a NASA picture when one exists. Not the same as `comet` (SOHO pictures) or `cand` (Greg's own comet-hunting leads).
- Data: `data/comets-now.json` in the ONSLIVE repo, rebuilt every day there (`scripts/update_comets.py`): positions from NASA/JPL Horizons, brightness from the hand-kept `data/comets-notes.json`. The page reads it at most once an hour. `comets/now.js` is only the starting set; a set over 4 days old is refused and the scene is skipped. Never rebuild the page for new comet data.
- **Refresh `data/comets-notes.json` in ONSLIVE at least once a month** (brightness dates run out 21 days after the last one, then the comet drops off). JPL's own brightness predictions were 2 to 4 magnitudes off for faint comets, and the COBS observers' database is non-commercial only, so neither is used.
- `comets/skychart.js`, `comets/stars.js` and `comets/img/` are copies from ONSLIVE `comets/`: change them there, then copy here. Pictures are NASA public-domain only, with the credit on screen and "from an earlier visit".
- One "Comet watch" line joins the LIVE SKY strip. Cost: one chart drawn every 20 s, nothing animated. Test: `?scene=comets` (`&comets=30` changes the length).

## Subscriber count on the stream (2026-12-18)
- YouTube's Data API rounds subscriberCount down to three significant figures, so the stream shows it as "1,920+ of 2,000 subscribers" (the + appears from 1,000 up). The exact count is only in YouTube Studio. A number that seems stuck is normally this rounding, not a fault.

## Space trend radar (2026-12-18)
- `trends/`: log and rules for the twice-a-day check for space stories that are about to take off. A scheduled task keeps `trends/radar.tsv`; nothing in this folder is shown on the stream.
- Greg (2026-12-18): when a story could go viral, make the Greg & Sam Short and publish it without waiting for him, then tell him. Limits: facts confirmed at the original source, one Short a run and two a day, still at most 5 Shorts a day (an undated joke moves to make room, never a Joke of the Day). Held back for Greg: unconfirmed claims, deaths or injuries, politics, real danger, a raised asteroid impact chance.
- If Chrome is not reachable in a run, the joke goes in `shorts/queue/` as `00-viral-*.json` and the morning joke task publishes it first.

## Viewer map city names (2026-12-19)
- Names on the viewer map (`mapLabels()` in index.src.html) never overlap: each of the 10 newest pins takes the nearest free spot around its dot, with a thin line when it has to move away. In a very crowded area the oldest names are left off (the dot stays). Worked out only when the pins change, so it adds almost no load. Test: `?scene=map` with `ons_pins` set in localStorage.

- "Watching with us" panel (Greg, 2026-12-29: the QR box covered the list): the place list takes only the room left above the phone totals and the QR box (`#map .ml` in tv.css), usually four places. Rows that do not fit are hidden whole. Never pin that QR box with `position:absolute` again.

## Like and subscribe (Greg, 2026-12-19)
- Stream: one "From Sam" card every 30 minutes (`SUB_L` in index.src.html, test `?subcard=1`), one LIVE SKY line, two Sam lines in chars/lines.js. Shorts: cartoon.html shows a small "Like & subscribe" badge on every closing card. Shorts already uploaded do not have it.
- Never offer a prize, stars or a drawing entry for a like or a subscription (YouTube's spam and contest rules). Asking is fine.
- Sticker art: `merch/greg-sam-sticker.png`, since 2027-01-01 the same badge as the shop's "Greg and Sam Sticker". See "Sticker drawing".
- News desk: Greg's waving arm is hidden in the `news` scene (CSS on `#news .nwG`).

## Mystery Object of the Day (Greg, 2026-12-19)
- Scene `myst` (50 s, twice per cycle): a close-up of one of Greg's photos that widens every hour from 9 AM to 8 PM ET, with clues at midnight, 1 PM and 5 PM. Answer at 8:45 PM ET (8:51 PM on quiz show Saturdays), shown for a minute even while the telescope is live. The enlarged close-up is on purpose: the one exception to "never blow up a picture".
- Chat: `!guess <name>`. The newest guess counts (so trying every name does not help) and nobody is told right or wrong early. Stars are paid with the answer: 10 first, 5 others. Saved in localStorage `ons_myst`. Phones cannot guess yet (needs a play Worker change).
- `mystery-data.js`: 20 objects in order from Dec 19, 2026 (Dec 25 = Christmas Tree Cluster), then they repeat from Jan 8, 2027. New ones go at the END, and adding any shifts later days. The gallery skips today's photo until the answer is out.
- Test: `?scene=myst&mysth=14&mystd=3` (hour, photo number; `mysth=21` = answer).

## Sticker drawing (starts 2027-01-01)
- Greg approved the rules 2026-12-19; published at live.ournightsky.us/stickers (repo ONSLIVE). Scene `stickers` (40 s, once per cycle) turns itself on Jan 1, 2027 (`stickersOn()`). Three winners a month, US only, chat spots only. Monthly steps: `merch/DRAWING.md`. Short PWD_prvQ708 is scheduled for Dec 29, 2026, 11:00 AM ET (source `shorts/announce/stickers.json`). It is tied to a date: no task may move it. With the 3 PM joke and "A Day Longer Than a Year", Dec 29 has three Shorts, so add none that day.
- Never tie an entry to a like, subscription or payment.

## Instagram photos in the gallery (Greg, 2026-12-19)
- 292 of Greg's own sky photos from @ournightsky.us (posts from 2013 to 2022), picked by hand from 758. Files: `gallery/instagram/<post code>.jpg` (at most 1040x600), list: `gallery/instagram.json` (`f` file, `t` title, `d` month shared, `x`:1 = December only). build.py puts the list in the page as `IGP`, so rebuild after a change.
- `gallery()` order: Seestar, Instagram, Seestar, Instagram, older GitHub photo. The place is kept in `ons_gal` (`ig`). A full round of the Instagram photos takes most of a day.
- Left out on purpose: people's faces, family and friends, children, screenshots, NASA or other people's pictures, Star Wars shots, food and travel, near-copies, and photos already in the gallery. Keep to this when adding more. Composites and double exposures say so in the title.

## Catching Sam (Greg, 2026-12-19: one catch per visit, name on screen right away, with a celebration)
- The first person to type SAM in chat or tap Spot Sam catches him for that visit (`samDecide()`); the same person may catch him on any number of visits a day, and the banner counts them ("Catch number 3 today!"). Banner + confetti 9 s (`samParty()`), small version during the quiz show, a plain chat card during the prayer. 5 stars for the catch, 3 for later spotters.
- **Later spots must stay recorded:** the published sticker rules give an entry to everyone who types SAM while he is visible, not only the catcher.
- Timing: phone taps arrive within about 5 s. Chat gets extra looks 16, 26, 37, 50 and 90 s into a visit until he is caught (`SAM_LOOKS`), so about 10 to 15 s, plus YouTube's own delay. Extra looks have their own quota allowance: `ons_q.s`, at most `SAMCAP` (2,800) units a day, none above 8,500 used. `chatLook()` never asks sooner than YouTube's `pollingIntervalMillis`.
- When a spot arrives the page checks the other source for up to 2.5 s, so the earlier of phone and chat wins. Winners are kept in localStorage `ons_samwin`, daily counts in `ons_samday`.

## Website map lights (2026-12-20)
- The stream page sends its map lights (city, region, place, time; no names) every 10 minutes to the play Worker, POST `/api/spinsave` with the `samkey`. The Worker keeps them in D1 table `spin` for 14 days and serves them at GET `/api/spins`, which live.ournightsky.us reads so its map matches the stream.

## Both apps on the stream (2026-12-20)
- **The app is how you PLAY ALONG with the stream (Greg, 2026-12-29).** On screen, in chat and in descriptions: "Your phone is the controller": catch Sam first, pick what plays next, sky trivia, light up the map, alerts. Never call it "the devotional app"; the devotional is one extra inside it. Scenes `app` (iPhone only) and `apps` (both stores) play twice per cycle, 45 s. Android viewers are sent to live.ournightsky.us/play until Google Play has the app.
- Scene `apps` (60 s, once per cycle, in place of the old `app` card): three store screenshots at a time from `apps/`, how it works, QR codes for the App Store and Google Play (build.py `URLS`: app, onsand). The rotating QR card's app entry then points at live.ournightsky.us/app/?s=qr, which sends each phone to its own store, and one LIVE SKY line joins.
- It turns on by itself: `appsOn()` reads ONSLIVE `data/apps.json` (raw.githubusercontent.com, every 30 min, kept in localStorage `ons_apps`); a GitHub Action there flips `android` once Google Play shows the app. Until then the old iPhone-only `app` scene plays.
- Test: `?scene=apps&appson=1`.

## Breaking Sky News (Greg, 2026-12-20: he attaches a photo in a Claude chat and it goes on the stream as soon as possible, fun, with Greg & Sam)
- When Greg sends a photo and says "breaking news" (or "put this on the stream now"), do it straight away, no approval step:
  1. Write `breaking/event.json` (format at the top of `breaking/make_breaking.py`; the last one is the example): headline, two plain sentences, 5 to 7 short lines of Greg & Sam banter with one real fact and one thing to try. Science checked, no long dashes, no town or address, say "tonight" and not "right now" (it repeats for hours).
  2. `python3 breaking/make_breaking.py breaking/event.json photo1.jpg photo2.jpg clip.mov` (the clip is optional, 3 to 20 s; at least one photo)
  3. Commit and push `breaking/` only. **No build and no version bump.** The server pulls every 2 minutes and the page looks every 20 s, so it cuts in within about 2 to 3 minutes.
- It interrupts any screen, the telescope too, except the 9 PM prayer and the quiz show (then it runs right after). After that it returns every `every` minutes (20 or more while the telescope is live) until `hours` is up, then disappears by itself. One LIVE SKY line joins.
- **Then it joins the regular rotation (Greg, 2026-12-20: about two hours as breaking news, then regular).** Use `hours` 2. When the time is up the page itself adds the photos to the gallery and the clip to "Caught on camera", from `breaking/archive.js` (written by make_breaking.py, titles from `after` and `after_video`). Nothing to do by hand. To take something out of the rotation, delete its entry in archive.js; keep the files of entries that are still listed.
- A flying light nobody has identified stays "we don't know for sure", with the ordinary explanations first.
- Take it off early: `python3 breaking/make_breaking.py --off`, commit, push. A new event replaces the old one.
- Only Greg's own photos. They are shown whole, never stretched; location data is removed. A photo with faces, a house number or a licence plate: ask him first.
- Scene `breaking` is not in `SCN`; `bkTick()` cuts in, `bkDue()` brings it back (in `scene()` and `nextUp()`). The page does not reload itself during the prayer or a breaking segment.

## Meteor Watch window (Greg, 2026-12-22)
- **Its own window all day and night since 2026-12-22 (Greg: "a dedicated tile"):** SKY CAMERA by day, METEOR WATCH after dark.
- Greg's Wyze sky camera in a small window (`#mwP`) on every screen, **bottom right, 341x192, since 2026-12-22 (Greg did not like it in the header)**. The bottom row is Greg & Sam, card, verse, sky camera, all ending 64px from the bottom: keep new screens clear of the strip below y=815. The Seestar corner window (`#scPip`) is the same size and takes the verse's place beside it. METEOR WATCH runs from dark (Sun 8 degrees down: about 6:15 PM ET in December, later in summer) to 5 AM ET (`MW_H`, `mwDark()`); the Mac's night mode follows the Sun the same way. Hidden when pictures stop and during breaking news.
- `skycam/skycam_setup.sh` (run on the Mac mini: `bash ~/Downloads/skycam_setup.sh CAMERA-IP`, camera 192.168.0.193) installs the relay. At night ffmpeg on the Mac uses every video frame: `lagfun` keeps a streak glowing about 8 s and `dilation` thickens it, one picture every 2 s, so a half-second meteor is not missed. By day one picture every 30 s. Written to `../skycam/live.jpg` and `live.json` ({t, f:1 at night}) on the server.
- ffmpeg 9 needs `-tls_verify 0`: the camera signs its own certificate. Password only in the Mac's Keychain. Status `skycam.status`, pause file `SKYCAM_PAUSE`, in ~/Movies/OurNightSkyStream.
- **With the telescope:** while the Seestar has the main screen, it is dark and the sky camera is sending, both show side by side at the same size (`body.duo`, `mwDuo()`); if the sky camera stops, the old single layout comes back.
- Not real video on purpose: the server CPU is nearly full. Aircraft, satellites and bugs streak too, so never call every streak a meteor.
- Test: `?mw=1&skydir=/path/to/folder/`.

## Vertical sky-camera stream for Shorts (opt-in)
A second YouTube live stream, 720x1280, so the sky camera can appear in the Shorts feed and send people to the main 24/7 show. Encoding stays on the Mac mini. The Oracle server only runs the existing `ons-live.py` timer (API calls). `server/run-stream.sh` is unchanged. OBS stays paused. The main stream stays on the server.

**Why the camera sits in the middle of a 9:16 frame:** the Wyze picture is 16:9. Cropping it to fill 9:16 would throw away most of the sky. The vertical frame keeps the whole camera picture, with the Our Night Sky name, LIVE, Greg and Sam, the mode (SKY CAMERA by day, METEOR WATCH after dark) and the upcoming event from `sched-data.js`.

**Mac mini (encode and upload)**
- Files: `vertical/overlay.py`, `vertical/vertical.sh`, `vertical/install-vertical.sh`, `vertical/copy-key.sh`. Launchd label `us.ournightsky.vertical`. Pause file `VERTICAL_PAUSE` and status `vertical.status` in `~/Movies/OurNightSkyStream`. This never touches `PAUSE` or OBS.
- Camera password: same Keychain item as the relay (`ons-skycam`). Read at runtime, never written to disk, logs or the repo. ffmpeg 9 needs `-tls_verify 0` for the camera certificate.
- The relay is left alone. The vertical encoder opens its own RTSP pull (`stream0`). If the camera allows only one client, the relay would suffer: stop the vertical stream (`VERTICAL_PAUSE`) and tell Greg. Do not change the relay to tee unless a later job is asked to.
- Audio: `lofi-day.mp3` from 7 AM to 8 PM Eastern, `ambient.mp3` overnight, same as the main stream (`server/music_mix.py`).
- Overlay PNG is drawn with Pillow, including mode, event and the main-show links. The Mac ffmpeg does not need `drawtext`. The PNG is refreshed about every 3 minutes, and the encoder restarts only when that picture changes.
- Output: 720x1280, 24 fps, about 3 Mbps, AAC 128k. VideoToolbox on the Mac (`h264_videotoolbox`).
- Install on the Mac, from a clone of this branch:
  1. `python3 -m pip install --user pillow` if Pillow is missing.
  2. `bash vertical/install-vertical.sh`
  3. After the server has created the key: `bash vertical/copy-key.sh` (SSH, never prints the key; Keychain service `ons-vertical`).
  4. `launchctl load ~/Library/LaunchAgents/us.ournightsky.vertical.plist`
- Pause: `touch ~/Movies/OurNightSkyStream/VERTICAL_PAUSE`. Resume: remove that file.
- Remove: `launchctl unload ~/Library/LaunchAgents/us.ournightsky.vertical.plist`, delete the plist, leave `VERTICAL_PAUSE` in place.

**Server (broadcasts only, opt-in)**
- Until `/etc/ons/vertical.enable` exists, `ons-live.py` behaves exactly as before. Deploying the script does not start a second stream.
- Enable: `sudo bash /home/ubuntu/ons-live/server/enable-vertical.sh`. Within a minute it creates one reusable liveStream titled `Our Night Sky Vertical` and writes the ingest URL and key to a mode-600 file (`/etc/ons/vertical-stream.env` if writable, otherwise `/home/ubuntu/.ons-vertical-stream`). The key is never printed or logged.
- If the fallback file was used: `sudo install -m 600 -o root -g root /home/ubuntu/.ons-vertical-stream /etc/ons/vertical-stream.env` then `sudo shred -u /home/ubuntu/.ons-vertical-stream`.
- Broadcasts are public, not made for kids, rotated before 12 hours so each becomes a replay. Switch times are 12:50 AM, 5:10 AM and 2:10 PM Eastern, thirty minutes before the main stream. Titles look like `Jupiter Tonight 🌠 Vertical Sky Cam | Our Night Sky` (60 characters at most). Descriptions start with the main broadcast watch URL `https://www.youtube.com/watch?v=<main id>`, then `https://www.youtube.com/@ournightskyus/live`, then app, support, shop and Discord (`discord_link()`). The watch URL is refreshed only when the main id changes.
- **`/live` belongs to the main show.** YouTube sends `youtube.com/@ournightskyus/live` to the live broadcast that started most recently. A vertical broadcast may start only in the handoff before a main switch (12:50, 5:10, 2:10), and only if that main switch has not happened yet. If a vertical broadcast is ever newer than the current main broadcast after that handoff, `ons-live.py` ends it and waits for the next handoff. A main restart is fine: the new main broadcast is newer, so `/live` stays on the main show. After a vertical outage, do not start a replacement until the next handoff.
- Main-stream logic ignores the vertical stream id, so a vertical broadcast cannot be treated as the 24/7 show. A vertical failure is caught and cannot crash the timer.
- Turn off: `sudo rm /etc/ons/vertical.enable`, then pause the Mac encoder.
- Tests: `python3 server/test_ons_live.py` and `python3 vertical/test_vertical.py`.
- **Paused & stuck-cleanup fix (2026-12-31):** On Dec 31 afternoon, new vertical broadcasts bound to the Mac mini's already-running RTMP stream stayed stuck in `ready` (`403 invalidTransition`, the same YouTube "Preparing stream" behavior `bounce()` clears on the main feed). `clear_stuck_vertical` deleted each stuck broadcast after 10 min, but `vertical_step` ran on the very next line in `main()` and immediately created another one in the same handoff window, breaking the iPhone app's channel-wide player (`embed/live_stream?channel=...`). Fixed in `server/ons-live.py`: `vertical_go_live` now deletes a failed Upcoming broadcast immediately (after 12 polls instead of 18 so it cannot push `ons-live.service` past systemd's 5-min timeout) and sets a 1-hour `backoff_until` checked by `vertical_may_start`; `clear_stuck_vertical` also sets `backoff_until`. Vertical feed paused (`VERTICAL_PAUSE` on Mac, `/etc/ons/vertical.enable` removed on server) until either the Mac encoder reconnects RTMP on switch or the iPhone app switches to `GET /api/live`.

## Cloudy nights: the normal rotation comes back (Greg, 2026-12-27: "go back to regular scheduled programming until stars are detected again")
- `mtOn()` now also needs `mtSky()`: stars recognised in the camera picture within the last 20 minutes. Without them `metcam` steps aside and the normal rotation plays. This replaces "clouds or not" below.
- The page keeps looking every 5 minutes whatever is on screen. Once stars are recognised, `metcam` returns when the screen that is on ends. At dusk it waits for the first recognised stars too.
- Recognised means matched with the star catalogue (at least 7, and half of the brightest that should be in view), so house lights or gaps in the clouds do not count. If it stays away on a clear night, look for "sky camera aim" in the console: `ok:false` with many `stars` means the view is partly blocked or the lens numbers are off.
- **2026-12-30:** at dusk the camera clock in the corner was brighter than the stars, so the matcher never saw them and `metcam` stayed off. Those digits are ignored now. Eight matched stars are enough to take a new aim at once; clouds, rain and hot pixels still fail.
- The small corner window stays on, clouds or not. Schedule wording: "whenever the stars are out" (`sched-data.js`).

## Meteor Watch full time after dark (Greg, 2026-12-26: "When it's dark I want the meteor cam up full time on the feed")
- From dark (Sun 8 degrees down) to 5 AM ET the full-size scene `metcam` is the main screen and the rotation waits (`mtOn()`, in `scene()` and `nextUp()`), **clouds or not**. This replaces "twice per cycle" and "skipped on clouds" below, and "cameras half of the time" at night.
- Only these come first: the 9 PM prayer, the quiz show, the Mystery Object answer, breaking news, the New Year fireworks and midnight sky, the first star countdown, and the live telescope (side by side with the sky camera, as before).
- No next-screen votes meanwhile (phones may still show them), and `!here` gives a welcome card and a map light instead of a sky screen. Night-only screens (`find`, `story`, `jup`) no longer get a turn while the camera is sending.
- Camera pictures missing for over 2 minutes: the normal rotation fills in until they are back.
- **The map stays on behind clouds (Greg, 2026-12-26: "add back stars overlay and constellations and plane and satellite tracking").** `ovAim()`: names, lines, satellites and planes are drawn from the aim of the last clear night (`ons_skyaim2`, 10 days at most) when no stars are recognised; the panel then says "Clouds? The map shows where they are". This replaces "never on clouds" below for `metcam`, the telescope side-by-side and the corner window. `find`, the station alert and clear-night counts still need real stars (`ovOn()`). **When Greg says he moved the camera, set `SKY_MOVED` in `fun/fun.js` to that time (UTC) and rebuild:** names, lines, satellites and planes then stay off until it has seen stars again, and the aim is found by itself. Without it they sit in the wrong places on cloudy nights. Last move: 2026-12-27, out of the rain.
- **Changed 2026-12-27 and 12-28 (Greg):** the camera has the main screen only while stars are recognised (`mtSky()`, last seen under 20 minutes ago); on clouds the normal rotation plays. Dec 28 it missed a hazy starry sky, because half of the 22 brightest stars had to be seen and haze left 9. Now 7 matched stars (and 30%) are enough with a known aim, a new weak aim needs a second look 4 minutes later (`maybe`, `some()` in `skycam/overlay.js`), and a second try looks for fainter points. Tested: clouds, rain dots and fixed bright dots never count as stars.
- **2026-12-30:** dusk frame 18:43 ET had real stars (Andromeda, Pegasus, Aries) but the burned-in clock filled the bright-blob list, so `solve()` never found the aim. `blobs()` now skips that corner. A new aim with 8 matches is kept at once (`sure()`); 7 still waits for the second look. The pending aim is kept in `ons_skyaim_maybe` across a reload.
- If the astronomy library fails to load, `mwSun()` goes by the clock (7 PM to 5 AM), so it can never run in the afternoon.

## Star names on the sky camera (Greg, 2026-12-25)
- `skycam/overlay.js` draws constellation lines and star, planet and Moon names over Greg's sky camera: scene `metcam` (full size, 60 s, twice per cycle, night only), the camera's turn in `windows`, the telescope side-by-side (names) and the small corner window (lines only).
- **Nobody sets the aim.** Every 5 minutes in the dark the page finds the stars in the picture, matches them with `comets/stars.js` and works out where the camera points (about 0.1 s of work). Kept in localStorage `ons_skyaim2`; a moved camera is found again by itself. Names show only if the stars were really recognised in the last 20 minutes (`ovOn()`), so never on clouds, and `metcam` is skipped then.
- The lens was measured from the Nov 14, 2026 meteor clip: 104 x 56 degrees, 123 corner to corner (not 180). A different camera or a cropped picture needs new numbers in `L0`.
- Tested on real frames from four nights (17 to 22 of 22 stars matched) and refused on two cloudy ones. The relay needs no change.
- Test: `?scene=metcam&mw=1&skydir=<folder with live.jpg, live.json f:1>/&mwt=<ms when it was taken>`. The console prints "sky camera aim".

## Satellites and planes on the sky camera, sharper picture (Greg, 2026-12-25)
- Scene `metcam`, and the sky camera beside the telescope (`body.duo`): on clear evenings the telescope has the screen, so `metcam` never plays then (`skDraw()` in fun/fun.js, redrawn every 2 s): blue rings = satellites from CelesTrak's `visual` list (about 150, one request twice a day, kept in `ons_vis`), only while sunlit and 17 degrees up; orange diamonds = planes. At most 5 and 4.
- Planes come from the Mac relay: `../skycam/planes.json` every 95 s at night from adsb.lol (open data, ODbL, credit in the footer; 500 requests a day, no CORS, so the page cannot ask itself). Never show flight numbers, and military and private-listed planes are left out: together with the picture they would help someone work out where the camera is.
- The camera's exact place stays in `skycam.conf` on the Mac. The server gets it rounded to 0.01 degree (`p` in live.json). Never put it in this public repo.
- The blur was the relay: `lagfun` plus two `dilation`s over the whole picture smeared the clock and turned grain to mush. Now: sky averaged over 1.5 s, glow only for streaks, clock straight from the video. Greg ran the new setup on the Mac mini Dec 25, about 9:30 PM ET; the sharp clock was seen on air at 9:39 PM. The star finder gave the same matches on both kinds of picture.
- Positions checked against Skyfield: within 0.004 degrees. Test: `?scene=metcam&mw=1&skydir=<folder with live.jpg, live.json, planes.json>/`.

## Time-lapses, daytime sky, Moon guide (Greg, 2026-12-25, evening)
- **Time-lapses are part of every day.** `lastnight` (45 s, twice per cycle, 5:12 AM to 10 PM ET): every second visit is another clear night of the past week. `today` (45 s): the day so far, once 40 pictures (2 hours) are in. Pictures live in the browser on the server, IndexedDB `ons_night`: store `p` = nights (8 kept), `q` = days (2 kept). `ons_nok` counts pictures with recognised stars, 60 = a clear night.
- **Daytime sky** (`daycam`, 72 s, twice per cycle, Sun up): the real camera with planes, then a dark layer fades in with the stars, planets and satellites that are really up there, from the aim found last night (`ons_skyaim2`, 10 days at most). If the camera is moved by day the stars are off until the next clear night. `!cloud <shape>`: what viewers see in the clouds, 2 stars a day, filtered.
- **Moon guide** (`moon/overlay.js`, `luTick()` in fun/fun.js) on the live telescope: 16 s of the plain Moon, then Apollo sites, craters or seas, 8 s each. Nobody sets the tilt: it fits a circle to the bright edge and turns NASA's Moon map (`moon/map.jpg`, LRO, public domain) until it matches. Shown only when the match is sure (`MINC`), never in the dark part. Tested on the live picture (0.79) and Greg's own photos from crescent to nearly full (0.75 to 0.90).
- Planes by day need `skycam_setup.sh` of this date on the Mac (every 2 minutes in the dark, 5 by day, under adsb.lol's 500 a day).
- Test: `?scene=daycam&mw=day&skydir=<folder, live.json f:0>/&funt=<ISO daytime>`, `?scene=scope&mw=1&skydir=..&scopedir=<folder with a Moon live.jpg>/`.

## New Year 2027 (Greg, 2026-12-25: Christmas down on the 26th, New Year hats, the best of 2026, fireworks for every timezone)
- **Christmas ends by itself at midnight ET on Dec 26:** garland, Santa hats (now Dec 1 to 25, not Jan 6) and every Christmas line. `camSay()` swaps any line that matches `XM_RE` outside the season. Party hats Dec 26 to Jan 1: Sam's cone, Greg's purple "2027" top hat (`shat-ny` in `chars/greg.svg`; **the year is drawn in it: change it each December**). Same dates in make_thumb.py and cartoon.py.
- Code: `fun/ny.js`, `ny.html`, `ny.css`, joined by build.py. All of it runs Dec 26 to Jan 1 (`nyOn()`).
- **Fireworks** (`fw`): 30 s before each of the 38 midnights on Earth until about a minute after, from Dec 31, 5:00 AM ET (Kiritimati) to Jan 1, 7:00 AM ET (Baker Island). New York gets 1 minute before and 3 after. It cuts in on any screen, the telescope too, but not on the prayer, quiz or breaking news; missed ones play right after, up to 10 minutes late. On Jan 1 it returns every 20 minutes until midnight ET, not while the telescope is live. List: `NZ` (minutes from UTC on Jan 1, checked against the time zone database).
- **Found on air 2026-12-31:** the fireworks cut in over the telescope but `scopePoll()` took the screen back within 15 s. Screens that come before the telescope in `scene()` must also be in the list in `scopePoll()`.
- **Small countdown in the header** (`#nyN`, Greg, 2026-12-31): next midnight on Earth, on every screen, the telescope too, for the last 24 hours before each one, until the last (Jan 1, 7 AM ET). It takes the event ribbon's place; under the clock while a dedication is up; hidden during `fw`, `cd27`, prayer, quiz and breaking news. Test: `?scene=scope&season=newyear&funt=<ISO time>&scopedir=...`.
- **Best of 2026** (`y26`, 60 s, twice per cycle, three facts a visit): `YR` in ny.js, pictures in `year2026/`. Facts were checked at the agencies. For 2027 write a new list and change the year in `yrOK()`.
- **Countdown and map of midnights** (`cd27`, 40 s, twice per cycle) replaces the old New Year screen. `!cheers <city>`: 2 stars a day, names on the countdown and the fireworks.
- **Greg's sky camera after midnight ET** (`nycam`, 90 s, every 5 minutes until 12:30 AM).
- **No fireworks cams from other people on the stream:** YouTube scans for other broadcasts. Times Square lets websites embed its webcast and offers media a pool feed by satellite and fiber; that is for the website, not here.
- Test: `?scene=y26|cd27`, `?season=newyear&funt=2026-12-31T14:59:30Z` (fireworks at the next screen change).

## Six more camera ideas (Greg, 2026-12-25, late: "Do them all")
- Code: `fun/fun2.js`, `fun2.html`, `fun2.css`, joined to fun.js by build.py. All names share one scope with the page: check that a new name is not taken.
- **First star countdown** (`dusk`, 60 s, every 7 minutes from 25 minutes before sunset until the Sun is 9 degrees down, `dkDue()` in `scene()` and `nextUp()`): `!first`, 5 stars for the first, 2 for the others. The times are estimates from the Sun's height.
- **Cloud Detective Sam** (`clouds`, 45 s, by day): cloud heights from the nearest airport (National Weather Service, no key). The cloud type is worked out from the height, not from the picture; airports only see up to 12,000 feet.
- **Moon, one day apart** (`moon2`, 45 s): the telescope saves a Moon picture every 10 minutes (IndexedDB `ons_night`, store `m`). A night without one uses NASA's Moon map with the right shadow. The label under each says which it is.
- **Jupiter's moons**: chart (`jup`, 40 s, when Jupiter is up in the dark) and name tags on the live telescope (`juTick()`), shown only when at least two moons are found where they should be. Positions checked within 1 arcsecond against a separate calculation. Tags tested on made-up pictures only: look at them the first time Greg points at Jupiter. A zoomed-in Seestar view would show no tags.
- **Sky camera visitors** (`visit`, 45 s, once something is caught): `vsLook()` keeps what is in one picture and gone from the next. Known planes and satellites are named, the rest is a question: `!what bug|bird|plane|meteor|bat|satellite|balloon|leaf`. Never say what it was for sure. Kept in store `v`.
- **Lightning**: the same detector keeps a flash that lights the whole picture, only while the airport reports thunder. Not yet seen in a real storm.
- Test: `?scene=dusk|clouds|moon2|jup|visit&mw=1&skydir=<folder>/&funt=<ISO time>`.

## Eight fun things (Greg, 2026-12-25: "I want to add all 8")
- Code in `fun/`: `fun.js`, `fun.html`, `fun.css`, `data.js` (86 star distances from the HYG catalog, 18 constellation figures from d3-celestial), `us-states.json` (us-atlas). build.py puts the first four in the page, inside the main script block. `canShow()` asks `funCan()`; `show()` calls `funShow()`; chat goes through `funChat()`.
- **Meteor counter:** chat `METEOR` (once per person in 3 minutes, 2 stars) and the phone button. A night runs noon to noon ET (`ons_mc`). Always "reported by viewers": nobody checks them.
- **Find it** (`find`, 120 s, clear nights only, `ovOn()`): `!find 1-6`. `FD_P` holds the exact spot each clue describes; the constellation's middle can be in another box, so do not go back to that. 5 stars first, 3 others.
- **Last night:** see "Time-lapses" above. Making a Short from it is not automated.
- **Space station alert** (`ipTick()`): only for a sunlit pass that crosses the camera's picture while the stars are recognised, before 5 AM ET. Countdown from 10 minutes, then it cuts to `metcam`. Not over the prayer, quiz, breaking news or telescope. Late December 2026 passes are in Earth's shadow; the first evening ones come about Jan 8, 2027.
- **Story time** (`story`, 60 s): `SY` in fun.js, 18 constellations, the highest one tonight that was not just told. Bible verses (ESV) only where Scripture names those stars; the old stories are told as "the Greeks said".
- **Birthday Stars** (`bday`, 36 s): `!star 8-125`. It asks for "a number of years", never an age, never shows the number beside a name, and shows no name under 18. Keep it that way: children watch.
- **You pick the target** (`aim`, 36 s, 7 AM to 10 PM ET): `!aim 1-3` until 6:15 PM ET (`AI_C`). One planet or the Moon when one is up, two deep-sky targets. Greg points the telescope himself. The 6:15 close goes with his 6:30 start: change both together.
- **Sam's sky forecast** (`wx`, 45 s, 10 AM to 10 PM ET): National Weather Service sky cover, 8 PM to midnight in each city, read every 3 hours, no key.
- Phones cannot use `!find`, `!star` or `!aim` yet (needs a play Worker change).
- Test: `?scene=find|lastnight|story|bday|aim|wx`, `&funt=<ISO time>` sets their clock, `&storyk=Ori` picks a story.

## Live Windows Around the World (Greg, 2026-12-22: "I want it all"; on air since that day, one-week trial: on Dec 29 compare average view time)
- **Greg loves these (2026-12-22): longer and more often, the other screens shorter.** **Half of the time since 2026-12-22 (Greg):** `lwDue()` puts it between the other screens whenever the cameras have had less time than everything else, so a full round of the others takes about 47 minutes. Scene `windows` (84 s): one large picture and up to six tiles, about 14 s each, plus the next rocket launch. Each visit shows Greg's camera and five others. Test: `?scene=windows`.
- **More diversity since 2026-12-27 (Greg asked): all seven continents.** Every visit is Greg's camera plus five from different groups (`g` in `LW`): `far` (cameras in New Zealand, Finland, Alaska, with the local time there), `day` (22 places from space, twice), `us` (US volcano and park cameras), `sky` (satellites, the Sun, NASA EPIC). Each group carries on where it stopped (`ons_lwg`); an empty slot goes to `day`.
- **Still pictures only, from sources that allow this use, always with the credit on screen:** US government (USGS, NOAA, NASA: public domain), GeoNet New Zealand (CC BY 3.0 NZ), Fintraffic Finland (CC BY 4.0), and Greg's own sky camera. **Never a frame or feed taken from anyone's YouTube stream:** YouTube scans live streams for other broadcasts, and its reused content rule applies even with permission. Checked and left out: Meteosat (EUMETSAT limits broadcasting), Hong Kong Observatory (terms not cleared for this).
- **Landscapes and skies, never roads (Greg, 2026-12-29: "some of them are just roads, and are boring").** The two Finnish cameras were road cameras and are gone; do not add road, parking lot or building cameras. New: US national parks (National Park Service, public domain), Colorado River canyons and beaches (USGS), Aleutian volcanoes and big skies (USGS Alaska Volcano Observatory). Groups now: `land`, `far`, `day`, `land`, `sky` per visit; `us` is folded into `land`.
- `lwDull()` skips a picture with nothing to see (fog, drops or ice on the lens, blank frame), tested on 55 real pictures; `lwStuck()` skips a park camera that sends the very same picture for 5 hours. `px` = the picture comes through the free resizer images.weserv.nl, because the owner's server does not let a page check it; if that service is down those cameras are simply skipped. `cy` = which part to keep when a tall picture is cropped (0 top, 1 bottom). Test: `?scene=windows&lwlog=1`.
- `day` places are NASA's daily picture (GIBS, NOAA-20), the clearest of the last five days, picked from tiny copies and remembered for the day (`lwClear`). They say "Windows from space" and "Taken ...", never live. A place that is dark all day is skipped (Iceland in winter).
- `nims` = USGS river and glacier cameras; the time comes from their API, and pictures taken in the dark are skipped. `img` = the browser may show the picture but not read it, so there is no age check ("Latest picture"). `up` = small pictures may be enlarged to fill the window.
- Only US cameras owned by USGS or NOAA (some in the USGS camera feed belong to ski resorts or schools: leave those out). Look at any new camera on several days first: two New Zealand ones showed only sky and were dropped.
- `day` = only in daylight there, `glow` = at night only if something shines, `max` = oldest allowed picture in minutes. SWPC re-saves old pictures, so its tiles say "Latest picture".
- The next set is read right after each visit, one picture at a time, then drawn once: no video and no motion, so little server work. No server change needed.
- Greg's sky camera appears first by itself when `../skycam/live.jpg` and `live.json` ({t: unix seconds}, under 5 minutes old) exist beside the page folder, like the Seestar. Relay: see "Meteor Watch window".

## Christmas Eve 2026 (Greg, 2026-12-24: special theme and message, Sam's sleigh for double stars, Moon backup for a cloudy night)
- Everything here ends by itself: `eveOn()` = 6 AM ET Dec 24 to 7 AM ET Dec 25.
- **Sam's sleigh:** act `sleigh` in games-data.js. About 7 of every 10 of Sam's normal visits from 11 AM ET Dec 24 to 7 AM ET Dec 25 (`SLEIGH_FROM`/`SLEIGH_TO`); only the act changes, never the time, so every phone and chat spot still counts. He crosses right to left, then back. `samMul()` doubles the stars: 10 for the catch, 6 for later spotters. The play Worker's leaderboard doubles the same visits (`DBL` in worker.src.js; deployed Dec 24, 10:32 AM ET). Test: `?scene=gallery&sam=2&samact=sleigh`.
- **Scene `eve`** (75 s, every 12 minutes, not in `SCN`; `evDue()`): message, Luke 2:10-11, the shepherds, and the candle row. Merry Christmas wording from midnight ET. Test: `?scene=eve`.
- **`!candle`** in chat: one candle per person with their name on the `eve` screen, 2 stars, kept in localStorage `ons_candle`. Bottom-right verses are Luke 2 and John 1:5, one card every 13 minutes.
- **`!cookie`** (Greg, 2026-12-24): one per person every 10 minutes; twelve fill the plate, Sam-ta eats it, a new one starts. Plate on `eve` and `home`; localStorage `ons_cookie`.
- **Scene `home`** (72 s): Sam-ta lands on Greg & Sam's roof at 12:34:48 AM ET Dec 25 (`HM_AT`, when the midnight line reaches 83.7 W, the tracker's own stop). It cuts in on time over everything except the prayer, quiz show and breaking news, the telescope too, then replays every 40 minutes until 7 AM (not while the telescope is live). "Almost home" cards about 35, 15 and 5 minutes before. Test: `?scene=home`.
- **Scene `gift`** (72 s): Sam opens his present, a tennis ball that looks like the Moon; Dec 25, 7 AM to 3 PM ET, every 15 minutes (`gfDue()`). Test: `?scene=gift`. Copies of a character need their own ids (see `gfStart()`): colors defined inside a hidden drawing vanish in a plain clone.
- To use again next year: new dates in `eveOn()`, `HM_AT`, `gfDue()`, `CKS()` (year), `SLEIGH_FROM`/`SLEIGH_TO`, `evXm()`, `CDL()` (year) and rebuild the page and the Worker.

## Christmas Eve Moon (Greg, 2026-12-23 and 24: clouds hid his Moon, he wanted it as the main screen)
- Scene `moon`: on by itself **6 PM ET Dec 24 to 5 AM ET Dec 25, 2026** (`MN` in index.src.html), then never again. It is the main screen; the Sam-ta Tracker (every 9 minutes) and `eve` (every 12) come in between. The Seestar, the 9 PM prayer, the quiz show and breaking news come first, so on a clear night the telescope takes over by itself. While it is on there are no next-screen votes on the stream, and `!here` gets a welcome card and a map light instead of a sky screen.
- The Moon was exactly full at 8:28 PM ET on Dec 23, so Dec 24 is worded as "the night after".
- Pictures: `moonnight/` holds NASA SVS hourly Moon pictures (public domain, svs.gsfc.nasa.gov/5587, follow the redirect; file number = hours since Jan 1 00:00 UTC + 1), beside Greg's own photo of Nov 4, 2025. **The NASA picture is computer made: never call it live.** No other channel's stream is used.
- To use it for another full Moon: new dates and file numbers in `MN`, new pictures, and check the lines in `MN_L`, `SUB.moon` and the panel heading. Test: `?scene=moon`.

## Greg's own comet reports on the Comet Hunter screen (Greg, 2026-12-26: his report was endorsed)
- Scene `cand` (90 s): his report for 30 s (`repShow()`), the evidence for 35 s (`repShow2()`: nine close-ups from `comets/report/`, then all nine added together, plus numbers), then one software lead, a different one each visit. After dark `metcam` has the screen, so LIVE SKY carries the story at night: the status line plus two details that change every 10 minutes. Per-report numbers, close-ups and details are in `RPD`; a report without an entry shows page one only. Two reports or more take turns, one per visit.
- Data: `comets.ournightsky.us/submitted/reports.json` (repo ONS_SOHOHUNTER, `web/submitted/`), the same file as "Submitted and watching" there, read every 15 to 30 minutes. The daily task "Sungrazer report check" updates it, so submitted / endorsed / confirmed changes the screen by itself: no build. An empty list brings the old screen back.
- Wording: "possible comet" until status is `confirmed`. An endorsement is another hunter's opinion, never a confirmation or a discovery.
- `RPX` holds his reported positions for the close-up of the track picture; without them only the whole picture shows. Test: `?scene=cand`.

## Earth Watch (Greg, 2026-12-27: public monitoring data for daytime viewers, "the more visual the better", light, educational, fun, as much of our own content as possible)
- The daytime show, in the light only (`ewOn()`: not `mwDark()`, 5 AM ET or later). Code: `fun/earth.js`, `earth.html`, `earth.css`, `earth-map.js` (plate edges, tsunami buoys), pictures in `fun/earth/`. build.py joins them.
- One Earth Watch screen after every two others (`ewDue()`, `ewPeek()`, `ewGo()`; `scene()` and `nextUp()` both ask them). Order: `EW_Q`. So in daylight cameras, Earth Watch and everything else each get about a third of the turns; this replaces "cameras half of the time" by day.
- Screens: `ewmap` world map, `ewquake` globe turned to each quake, `ewstorm` US radar and warnings then lightning from space or a tropical storm, `ewfire` satellite heat then a volcano camera, `ewocean` sea temperature and tsunami buoys then tide gauges, `ewair` water vapor and air masses, `ewschool` 13 animated lessons drawn by us (`EL`: three steps, a question, the answer, Sam's joke; five end with a Faith Moment, ESV).
- **Data is drawn by this page, never a copy of someone's stream or website.** USGS (quakes, volcano alerts), NWS alerts, NOAA radar (MRMS), GOES-19, tide gauges, NASA EONET and GIBS. No keys. Open-Meteo is not used here (its free plan is non-commercial). Lightning maps such as Blitzortung and most fire cameras have their own terms: ask first. Plate edges need their credit (in `FT_D`).
- A feed that fails keeps its last answer until it is too old, then that screen is skipped (`ewCan`). Never show old data as new.
- **Tone:** quakes of 6.9 or more, or a USGS orange or red alert, are told calmly: no jokes, `camSay()` is silent (`ewCalm()`), safety line instead. Never make a game of a disaster. Storm Watch always says "Not for emergencies". EONET's prescribed fires are left out; satellite dots are "heat", not "wildfires".
- **Big event** (`ewalert`, once per event, `ewTick()`): a quake of 6.5 or more (7 or more at night), or a US tsunami warning or advisory. Not over the prayer, quiz, breaking news, fireworks or the live telescope.
- Chat: `!quake`, `!storm`. Lines on LIVE SKY: `ewFacts()`.
- Load, measured in one test browser: gallery 94, space station 93, sky map 116, Earth Watch 99 to 107 (% of one core). Lessons draw 6 times a second, rings 4 times: keep it at that.
- Test: `?scene=ewmap&mw=day` (any screen), `&ewl=5` picks a lesson, `&ewtest=big|tsunami` makes a pretend event marked TEST, `&ew=0` switches it all off. Off for good: `ewOn=()=>false`.
- Thumbnail: `python3 thumbs/make_bold.py earth-watch`.

## What's on: one schedule everywhere (Greg, 2026-12-27: "make sure the website and stream schedule are all up to date and correct")
- `sched-data.js` holds the day's programs and one-time events; scene `sched` (45 s, once per cycle, before `events`) shows it. live.ournightsky.us shows the same (copied by `src/build.py --sync` there). The iPhone app reads `data/channel-schedule.json` in ONSLIVE. **Change a time in all three, plus the live description.**
- Quiz nights come from `SHOW_SETS`: no question set, no promise on screen. **Write next Saturday's set by Wednesday**, then rebuild (`build.py`, `play-worker/build.py`), sync the website and redeploy the `ons-play` Worker, or phones cannot answer.
- "Dark" is worked out for each day (Sun 8 degrees down, the same rule as Meteor Watch). Add new specials to `SCHED_SPECIAL` with UTC times; old ones drop off.
- Test: `?scene=sched`.

## Dedications (2026-12-27)
- "Dedicate tonight's sky" (Buy Me a Coffee shop, $15): once Greg approves one, `#ded` shows it in the header on EVERY screen for 24 hours, the night camera included. Before Dec 27 it showed only on the two sky map screens, which no longer run after dark. While one is up, the date line under the clock and the event ribbon step aside.
- Relay: `supporters-worker/` (needs the `ADMIN_KEY` secret for the approval page). Test: `?dedtest=For Mom, on her 70th birthday` with any scene.
- Card that offers it: at 10 and 40 past the hour, with its own QR code (`QR.ded`, link in build.py `URLS`), 22 s, never during the prayer, quiz, breaking news or a serious quake (`ewCalm`). Change the price on the card if Greg changes it in the shop. Test: `?dedcard=1` (shows after about 15 s).

## Planet Hunter (Greg, 2026-12-27: "build this also into the live feed with daily updates on what's been scanned or found and help explain how it works, in simple talk and diagrams")
- Scene `planets` (80 s, once per cycle, after `comets`): code in `fun/planets.js`, `.html`, `.css`, joined by build.py. Four parts: how it works (planet crosses star, graph draws itself), the day's report (a dot for every few stars), one real planet the search re-found (its real TESS light), and one of three impostors. Which planet and impostor comes next is kept in `ons_phi` and `ons_phf`.
- Data: `https://comets.ournightsky.us/data/public/planets.json`, read every 20 minutes. It is the only file there that needs no sign-in, made for this screen by ONS_SOHOHUNTER `pipeline/planets` four times a day. Never rebuild the page for new results.
- Feed missing or over 3 days old: only the two explaining parts play. One or two LIVE SKY lines join (`phFacts()`).
- Wording: a new find is a "lead", never a discovery; astronomers confirm planets. The feed leaves out a lead's star name on purpose; do not add it. "Already known" planets show that the search works, they are not Greg's finds.
- Cost: one canvas drawn 10 times a second in parts 1 and 4, still pictures otherwise. Test: `?scene=planets&phpart=0..3&phfeed=<url>`.

## Public summary for the comet and Deep Sky screens (Greg said yes, 2026-12-28)
- The comet site needs a sign-in since 2026-12-27, which had left `cand` and `deep` without data. Both now read `https://comets.ournightsky.us/data/public/stream.json` (`psFeed()`, at most every 15 minutes) and its pictures in `public/img/`. Made on every scan by ONS_SOHOHUNTER `scripts/public_summary.py`. Every other file there stays locked.
- **An unconfirmed lead never shows its time, position, direction, id or star field.** Do not add them. A deep-sky lead shows "Picture kept private"; known asteroids and stars show everything.
- `cand` shows only comet leads that survived the follow-up scans. Usually there are none: then it says so, with how many were checked and why the others were ruled out. Before, it could call a ruled-out streak a "strong comet candidate".
- The picture window on `cand` plays the newest public frames of one camera with nothing marked.
- Greg's own reports (`submitted/reports.json`) are unchanged.
- Test: `?scene=cand` or `?scene=deep` with `&psfeed=<url of a stream.json, pictures in img/ beside it>`.

## Caught on camera: Greg's original meteor recordings (Greg, 2026-12-28)
- He found the processed clips (meteor-01 to meteor-11: stacked, darkened, re-encoded at about 0.1 Mbps) terrible: "trim these ones but keep the quality the same". So `meteors/meteor-<date>-<time>.mp4` are his Drive originals cut with `ffmpeg -t N -c copy`; every frame was checked identical (framemd5). They start at 0 and stop before the "Captured by Wyze Cam v3" end card (13.8 s). The camera's own grain and clock stay.
- The slow-motion replay is `playbackRate` 0.35 on the same file over `slow` in meteors.js, never a second encoded copy. The place in the list is remembered across reloads (`ons_mi`).
- 26 clips from Dec 29, 2026 (`from`). Left out, not meteors: insects or birds (Jun 10, Jun 21 and Jun 22, 2026, Oct 8, 2023; Jun 22 used to be meteor-03), lightning May 17, 2026, clouds Feb 23, 2023, animal Dec 16, 2022. Also left out: Nov 13, 2024 (cut off in the corner). `meteor-color-trail.mp4` (e8a06e19..., undated, green detection box) is Greg's too (he confirmed Dec 28): no date on screen. It was HEVC, which the stream browser cannot play, so it is the one clip that was re-encoded (H.264, crf 14).
- Do not use meteor-01 to meteor-11 for anything new; use the originals. Do not call one a fireball unless it was reported as one.

## Meteor cam extras (Greg, 2026-12-28: "build them all, and they can be in rotation, I'll let you decide the best")
- Code: `fun/mx.js`, `fun/mx.css` (joined by build.py), streak spotter `skycam/streak.js`. One layer (`#mxL`) over the sky camera, on `metcam` and beside the telescope (`body.duo`). Only while stars are recognised (`ovOn()`).
- **One extra at a time**, 40 to 80 s, then about 45 s of plain sky (`MXR` is the order). Viewers' requests go first, a real streak interrupts anything. New extras: add to `MXK` and `MXR`, never a timer of their own. Each must also be fun with nobody typing (usually 1 to 4 people watch).
- **Streaks:** every night picture is compared with the two before it. A thin new line that does not go on growing for two more pictures is a streak; one that grows is a plane or satellite. Bright ones without a clear line are a "flash" (at most one in 10 minutes). Known planes and satellites nearby are left out. Tested on Greg's 26 recordings put through the relay's own filter: 25 found, no false ones on the quiet parts; 1,200 pretend planes and satellites: about 3% slipped through.
- **Wording: "maybe a meteor", "lines up with", never "is".** Traceback only when the line is long and thin enough (`sure`). Showers: `MX_SH`, from the International Meteor Organization's 2027 list; a shower counts only when active and its radiant is above the horizon (Quadrantids: from about 11 PM ET). The camera's own count (`ons_mxn`) is separate from the viewers' METEOR count.
- **Only one Sam on screen (Greg, 2026-12-29: "confusing, now there's two Sams").** While the extras layer is on, `body.samsky` takes Sam out of the round cam: Greg alone, in the middle, label "Greg". He is back in it by himself on every other screen, clouds included. Set in `mxSam()`, CSS in `chars/gen_cam.py`.
- Sam sleeps bottom left, wakes for extras, barks at tracked planes, leaps beside a streak. He is hidden during his Spot Sam visits so nobody mixes them up.
- Chat: `!peek orion`, `!light sirius`, `!exit left|right|top|bottom` (satellite countdown), `!b2` or `!square b2` (kept until the next streak: 10 stars in the square, 5 for the nearest), `!draw 2 5 8 dragon` (numbers stay valid about 4 minutes; names go through `isBad`). Phones can use all of these since the same night, see the next line.
- Call the square only shows on the night around a big shower's peak or when five or more are watching. Satellite countdown needs sunlit satellites, so evenings and before dawn.
- Deep Sky Peek uses only Greg's own Seestar photos, shown whole (`MX_P`, exact places). Add new ones there.
- Prayer: at 9 PM, when stars are seen, `#mxPr` shows the real sky with one glowing star per request, words on the right. Clouds: the old layout. After the prayer the same stars glow once per round (`pray`), no names or words.
- Load, one test browser: no more than before (streak check 2 ms per picture, satellite search about 30 ms once in 6 minutes).
- Off: `mxOn=()=>false`, or `?mx=0`. Test: `?scene=metcam&mw=1&skydir=<folder>/&mwt=<ms>&mxfast=1&mxk=peek|light|sats|verse|draw|square|pray`. The console prints "sky camera streak".
- **On phones (Greg said yes, 2026-12-28):** card "Play with the live sky" on live.ournightsky.us/play. The stream page tells the play Worker what is open (`mxState()`, POST `/api/skystate` with the `samkey`, when something changed or once a minute); phones read `/api/sky` every 12 s and only show what is open; taps go to `/api/skyact` and come back in `/api/feed?as=` within about 5 s (`mxPhone()`). No state for 3 minutes = closed. One request a minute for each phone, ten for each network. The only free text is the constellation name (letters, 18 long, filtered in the Worker and again by `isBad`). Phones draw on their own set of star dots (`mxPd`, new every 10 minutes, the last two sets are kept).
- The phone card is in `play-worker/worker.src.js` (PAGE) AND, by hand, in ONSLIVE `play/index.html`: change both. Local test: any Node 22 server that gives the Worker a SQLite `DB`.

## Greg & Sam Explain: daily lessons for a general audience (Greg, 2026-12-29)
- One new acted-out lesson a day, built overnight by a scheduled task, public at 7 AM Eastern. Everything is in `lessons/README.md`.
- Stream scene `lesson` (`fun/lessons.js`, `.html`, `.css`): once an hour from 7 AM until dark, big picture layout, before Earth Watch in `scene()` and `nextUp()`. It reads `lessons/feed.js` every 10 minutes, so a new lesson needs no page build. A clip that fails is skipped for 30 minutes. Clips are silent: the stream's sound comes from the server.
- Test: `?scene=lesson&mw=day` (needs a browser that plays H.264, such as Google Chrome).

## Comet Time-lapse (Greg, 2026-12-30: "submitted comets by me, get a real timelapse visual showing and explaining what was found with as much detail, it needs to be in regular rotation")
- Scene `lapse` (84 s, twice per cycle): `fun/lapse.js`, `.html`, `.css`, joined by build.py. One of Greg's reports each visit, all take turns (`ons_lpi`), one with news first. Five steps: the whole SOHO view, close up, the Sun's glow removed, following the dot while the pictures add up (with a signal chart), what it is.
- Every frame is a real SOHO picture. The sheets (`-wide`, `-raw`, `-clean`, `-add`) and numbers come from the comet site: `lapse` in each report of `stream.json`, made by ONS_SOHOHUNTER `scripts/report_media.py`. **New report: run that script there. Nothing to rebuild here.** A report without `lapse` is skipped.
- The picture ends at y=540; the clock strip is below it, because some comets come in at the very bottom. Speeds and distances are "at least": a picture shows only the sideways part.
- Wording: "possible comet" until confirmed. Test: `?scene=lapse&mw=day`, `&lppart=0..4` holds a step, `&lpi=0..` picks the comet.

## Comet Case Files (Greg, 2026-12-29: put comets.ournightsky.us/detections.html#filed and #watch on the live feed daily, "as much visual and animation as possible", so people come back to check on the status)
- Scene `cases` (78 s): `fun/cases.js`, `.html`, `.css`, joined by build.py. Three parts: the board (each report is a comet flying from Spotted to Confirmed), one case up close (real SOHO picture, zoom to the path, frames added together; a different case each visit), and the spots still being watched (radar and counts).
- On air: **noon Eastern every day**, 7:30 PM Eastern unless the telescope is live (it may break into the meteor camera), once per cycle, and as soon as a report's status changes (`csLook`, `csDue`): then with a card, a NEW mark for a day, and that case first. Chat: `!cases`. LIVE SKY lines: `csFacts()`.
- Data comes by itself from the public summary `stream.json` (`reports`, `next`, `comets`); endorsements are refreshed every hour by ONS_SOHOHUNTER `report_status.yml` (since 2026-12-31), confirmations and new reports by the daily task "Sungrazer report check", 9:39 PM ET. Nothing to rebuild for a new report: `csXY()` takes the positions from its `lapse` data; `CS_XY` is only the older hand-kept list.
- **Colors (Greg, 2026-12-31: the same as on the comet site):** violet = reported, teal = endorsed by another hunter, gold = confirmed (`CS_CO`). Used on `cases`, `lapse` and `cand`.
- The board shows four cases at a time and turns its pages (up to three, so 12 cases) within its 27 seconds; a case with news comes first (2026-12-30, Greg had eight reports and only the newest four showed). With more than 12, each visit carries on where the last one stopped (`ons_csb`).
- **Found the same day: since the comet site moved (Dec 28) its `submitted/reports.json` cannot be read from another page, so the stream kept an old saved list.** `repFeed()` now reads the list from `stream.json`; the pictures are shown with `loadPic` (drawn, never read).
- Wording: "possible comet" until confirmed; an endorsement is another hunter's opinion; the radar dots never show real places. "Day N" counts from the day Greg sent the report.
- Test: `?scene=cases&mw=day`, `&cspart=0..2` holds one part, `&csi=0..3` picks the case, `&csfake=confirmed|new` pretends a change.

## Greg & Sam's shop (Greg, 2026-12-30: "showcased in the live stream, maybe once an hour")
- Scene `shop` (48 s, about once an hour, `ons_shop`): shirts, hats, stickers, 16 s each, three products at a time, a different set each visit; one code to live.ournightsky.us/shop. Files `fun/shop.js`, `.html`, `.css`, joined by build.py. It runs in the normal rotation only.
- **When the sky camera or the telescope has the screen after dark, the shop never interrupts it:** a small card with the code goes up once an hour instead. Never during prayer, quiz, breaking news or a serious earthquake. The bottom card shows no second code while the scene is up, and the sponsor and dedication cards wait.
- Products: `shop/shop.js` and `shop/<id>.jpg`, made by ONSLIVE `scripts/update_shop.py --stream <this checkout>` from the Printify store. Commit and push: the page reads the list again every hour, no build needed. Without at least three shirts, hats and stickers the scene is skipped.
- Test: `?scene=shop&mw=day`, the card: `?shopcard=1`.

## Consistency fixes and replay chapters (Greg approved, 2026-12-30: "FIX all this")
- **Shop link in descriptions:** `https://live.ournightsky.us/shop/`, never `ournightsky.printify.me`. `server/yt_upload.py` (weekly video) uses it, and `ons-live.py` swaps the old Printify address for it in the description each new broadcast copies (`shop_link()`), and in evening replay descriptions.
- **This Week's Night Sky is on SUNDAYS at 4:30 PM ET.** The server builds it Sundays 10:15 AM, `yt_upload.py` schedules it for the Sunday after its Saturday end day, and the videos of Dec 20 and Dec 27, 2026 went public Sundays at 4:30 PM ET. `sched-data.js` (Sunday) and ONSLIVE `data/channel-schedule.json` (`weekday: 1`, and 1 = Sunday in the app) already agree. A note calling it Monday is out of date.
- **Replay chapters:** `replays()` in `server/ons-live.py` adds chapters to finished EVENING replays (Dec 30, 2026 evening onward), in the same `videos.update` call that gives the replay its title, so no extra quota. Worked out from the Eastern schedule and the real start and end: 0:00 Earth Watch and Greg & Sam Explain, Meteor Watch from dark, telescope around 6:30 PM (weather permitting), Comet Case Files 7:30 PM, Cosmic Quiz Show 8 PM on a Saturday with a set in SHOW_SETS, Mystery Object answer 8:45 PM (8:51 on quiz nights), evening prayer 9 PM. First chapter at 0:00, at least 10 s apart, at least 3, otherwise no chapters. Older replays, daytime and overnight replays keep their descriptions, apart from the shop link. Chapters follow the schedule, not a log, so the telescope line says weather permitting. Dry run, no YouTube calls: `python3 server/ons-live.py --chapters-dry '2026-12-30 14:40' '2026-12-31 01:20' [description.txt]`.
- **Night highlights (build only, never uploads):** `python3 highlights/make_highlight.py --date YYYY-MM-DD [--clips DIR ...] [--narration greg.wav] [--event Leonids] [--collection]`. Makes a dated 5 to 15 minute video from that night's meteor clips (a clip after midnight counts for the evening before) and telescope pictures, with slow-motion replays, chapters, `title.txt` (60 characters at most), `description.txt` (live link first, app, play page, support, shop, Discord with the 13+ note), `thumbnail-concept.txt`, a draft thumbnail and `narration-slot.txt` for Greg's voice. A quiet night with one or two clips shows them again, slower, to reach 5 minutes. `--collection` uses every meteor clip from many nights. Output goes to `highlights/out/` (not committed). Run it on the Mac, not the stream server.
- **Replay playlist (Greg approved, 2026-12-30):** after a finished broadcast gets its replay title and picture, `replays()` in `server/ons-live.py` adds it, only if it is public, to the public playlist "Live Stream Replays" (`REPLAY_PLAYLIST` at the top of ons-live.py, overridable with the `ONS_REPLAY_PLAYLIST` environment variable). One playlistItems.list (1 unit) checks that it is not already there, then one playlistItems.insert (50 units). Added videos are recorded in `~/.ons-live.json` (`playlist_added`). Failures are retried up to 4 times in all, 30 minutes apart (`playlist_pending`), and never stop the broadcast logic. Dry run: `python3 server/ons-live.py --playlist-dry VIDEO_ID`.
- **Quadrantids 2027 peak (2026-12-30):** `SH` in `index.src.html` uses the IMO 2027 meteor calendar: January 4, 03:25 UT = January 3, 10:25 PM ET.

## Automatic watch-along cards (2026-12-31)
Greg asked for growth features that run with nobody hosting, using his own pictures, Greg & Sam, and public-domain NASA images only. No new server process, no canvas loop, no poll faster than 5 minutes. Code: `fun/grow.js`, `grow.html`, `grow.css`, joined by build.py.
- **Watch along** (`watch`, 40 s): data-driven sky events for the next 8 weeks. A countdown card in the days before each event, a Tonight card on the day. No ticking clock. Southern-hemisphere note on every card. Seeded only with dates checked on 2026-12-31: Quadrantids peak Jan 4 03:25 UT = Jan 3 10:25 PM ET (IMO; poorly seen from the south); Discord watch party the same evening, ages 13+; Venus greatest western elongation Jan 3 (NAOJ / IAA RAS); full Moon Jan 22 12:17 UT (USNO); Moon-Jupiter Jan 24 00:24 UT (IAA RAS); annular solar eclipse Feb 6 16:00 UT = 11:00 AM ET, not visible from the US (NASA GSFC); Jupiter opposition Feb 11 00:29 UT = Feb 10 7:29 PM ET (NAOJ / JPL; the brief's 7:27 PM was 2 minutes off); Mars opposition Feb 19 15:51 UT = 10:51 AM ET (NAOJ; the brief's 10:52 AM was 1 minute off); full Moon Feb 20 23:23 UT plus NASA penumbral eclipse greatest 23:13 UT; Moon-Jupiter Feb 20 05:42 UT. ISS bright passes join the list only when the page already has a pass. Dropped: γ-Ursae Minorids (IMO gives the date, not a verified hour, ZHR 3, bright Moon) and loose conjunctions whose minutes disagreed between catalogs. Test: `?scene=watch`.
- **Sun Today** (`sdo`, 40 s, daytime only): latest NASA SDO HMI continuum, public domain, credit NASA/SDO. The picture is fetched at most every 20 minutes and shown as a still. Caption uses the NOAA SWPC X-ray and Kp numbers the page already reads. Never tell anyone to look at the Sun. Test: `?scene=sdo&mw=day`.
- **Classroom question** (`ask`, 36 s, Monday to Friday 9 AM to 3 PM ET): one science question for teachers, tied to that day's Greg & Sam Explain lesson in `lessons/feed.json` (read at most every 10 minutes). Addresses teachers, never students, and shows no student names. Test: `?scene=ask&mw=day`.
- **Sky Bingo** (`bingo`, 40 s, daytime): a static 9-square card on air. Chat `!bingo plane` (also bird, satellite, moon, cloud, contrail, bug, kite). 2 stars once per square per person per day. Never tied to likes, subscriptions or payments. Phones need the play Worker and ONSLIVE `play/index.html`. Test: `?scene=bingo&mw=day`.
- **Meteor count**: inside the existing Meteor Watch panel, no new scene. Viewer reports stay labeled "reported by viewers". Camera streaks stay "possible". Best catch is the longest possible streak or a bright flash that night. Test: `?scene=metcam&mw=1`.
- **Sky reports** (`skies`, 32 s, at most every 10 minutes): static summary from the existing play `/api/feed` events and totals. No new Worker endpoint. Test: `?scene=skies`.
- Footer credits now take a turn with `NASA/SDO · IMO · USNO · NASA GSFC`.
- **Lightened, so the new cards are not extra load:** SOHO comet time-lapse redraw slowed from every 140 ms to every 500 ms; viewer map redraw slowed from every 120 ms to every 400 ms. Local Chrome renderer samples, one test browser, percent of one core: gallery 70, watch 81, Sun Today 73, classroom 69, bingo 71, skies 72, comet 69, map 77. The new cards sit in the same band as the gallery.
- Schedule: `sched-data.js` gained the verified one-time events. The same times still need to be copied to ONSLIVE `data/channel-schedule.json` and the website schedule. Phone bingo needs `python3 play-worker/build.py` and a Worker deploy, plus the bingo card copied into ONSLIVE `play/index.html`. This run had no Wrangler login, so the Worker was not deployed.

## Our Night Sky Discord (2026-12-30)
- Permanent invite: `https://discord.gg/MkpgCucFbf` (never expires). Name: Our Night Sky. Family-friendly community, ages 13+. New members agree to our house rules and tap verify to join the chat. That age note goes wherever we invite people.
- On air: the Discord card is in the rotating QR card (`QC` in `index.src.html`). Short text `discord.gg/MkpgCucFbf`, QR from the static file `brand/discord-qr.png` (made once, never drawn in the browser). Until midnight Eastern on Jan 4, 2027 the card and one LIVE SKY line mention the Quadrantids watch party (Sun Jan 3, about 10:25 PM ET, Watch Party Stage). Test: `?discordcard=1&calmcard=one-q`.
- Descriptions: `discord_link()` in `server/ons-live.py` adds the invite and the 13+ note to each new live broadcast and to replay descriptions if they are missing. Also in `server/yt_upload.py` (weekly video), `highlights/make_highlight.py`, and `shorts/links.txt` (live link stays first on Shorts).

## First meteors of 2027 (Greg, 2027-01-01, 7:23 AM: "Let's get them on the live stream today and also make them shorts with Sam")
- Two new sky camera clips from Greg's Drive meteor folder, uploaded Jan 1, 7:21 AM ET. Both are his originals, trimmed only (`ffmpeg -t 11.99 -map 0:v -c copy`, stops before the "Captured by Wyze Cam v3" end card at 12.0 s; framemd5 identical). Do not re-encode them.
- `meteors/meteor-2027-01-01-0646.mp4`: 6:46 AM ET, a short streak low on the right that flares. Jupiter is above it (about 20 degrees), Regulus close to Jupiter. This is the one framed with Jupiter. `capTop`.
- `meteors/meteor-2027-01-01-0403.mp4`: 4:03 AM ET, a bright flash on the left. Jupiter and Regulus are in the same picture, about 30 degrees to the right of the flash.
- Both are first in `meteors/meteors.js`, the Jupiter one first, labeled "First meteors of 2027". Neither track is long enough to trace back to a radiant, so they are just "meteors", not Quadrantids.

The Shorts are built from a normal-speed pass plus a 0.35x slow-motion pass of the same clip (as the Quadrantids countdown), rendered with shorts/capture_av1.py, then the audio is replaced with a music_pool track. Sources: shorts/captures/meteors-2027-01/. Rendered, not uploaded yet: Jan 1, 7:00 PM ET "First Meteor of 2027, Framed with Jupiter" (calypso) and Jan 2, 7:00 PM ET "First Meteor Flash of 2027, with Jupiter Nearby" (ragtime). Greg asked for these on Jan 1, which beats the older "no other meteor Short Dec 29 to Jan 3" note.

## The name on shirts and stickers (Greg, 2027-01-01: "make sure the tshirts and stickers use the correct font like the logos")
- "OUR NIGHT SKY" on any shirt, hat, sticker or cartoon shirt is always the brush lettering from `brand/name.png`, never Outfit or another font. Cartoon Greg's news desk tee has it as shapes (`g-teename` in `chars/greg.svg`, `cam.svg`, `field.svg`), not as text.

## Quadrantids hype (Greg, 2027-01-01)
- Static banner #quadHype in index.src.html counts down to Jan 3, 10:25 PM ET (IMO calendar), shows "Peaking now" until Jan 4, 1:25 AM ET, then invites viewers to keep watching until it hides at 7 AM ET on Jan 4. It updates every 30 seconds and gives way to prayer, quiz, breaking news, other alerts and dedications.
- IMO's newer Dec 31, 2026 article gives peak predictions from Jan 3, 10:30 PM ET to Jan 4, 12:45 AM ET. Best viewing: after midnight until dawn, weather permitting.
- scheduled_live_title() in server/ons-live.py sets "Quadrantid Meteor Shower Tonight ☄️ Night Sky Live Cam 24/7" for new broadcasts starting Jan 3 at 2:40 PM ET and before Jan 4 at 5:40 AM ET. The next broadcast changes the copied event title back to the standard title. No broadcast IDs and no extra API calls.
- Until Jan 4, 7 AM ET, every other Caught on camera turn highlights one of eight best meteor recordings as a Quadrantids warm-up. These are the existing original files and playback settings, alternating with the usual rotation; no additional video processing or timer.

## 2,000 subscriber celebration (Greg, 2027-01-01: "When I reach 2000 subscribers let's celebrate them on the live feed")
- ons-supporters Worker checks the public YouTube channel page every 10 minutes (cron, no Data API quota). As a fallback, the live stream page reports the result of its existing subscriber reading, authenticated with the server-only stream key. The first reading at or above 2,000 sets a permanent flag in SUP KV. Public endpoint: https://ons-supporters.round-surf-f7de.workers.dev/api/milestone returns `{"subs2k":true,"at":"<ISO time>"}`.
- index.src.html shows a celebration banner with happy Sam and a short CSS star burst for 30 seconds every 10 minutes during the first 48 hours, with a small badge in between. It gives way to prayer, quiz, breaking news, alerts and dedications, then ends automatically. Preview locally with `?milestone=2k`; preview never sets the real flag. No viewer count.
- The next new main broadcast within those 48 hours gets "2,000 Subscribers Tonight 🎉 Night Sky Live Cam 24/7", once. The Quadrantids title rule is unchanged and takes priority. The following broadcast returns to the standard title.

## Coming Up in the Sky: weekly and 60-day calendar (Greg, 2027-01-02)
- Scene `skycal` takes the old `events` screen's place in `SCN`, after `sched` and before `watch`. It runs once per normal rotation cycle for **56 seconds**: THIS WEEK (today and the next six Eastern days) for 28 seconds, then NEXT 60 DAYS for 28 seconds. The 60-day view has every Moon phase across the top and two chronological columns for other events.
- To avoid lengthening the rotation, `sched` went from 45 to 35 seconds and `watch` from 40 to 30 seconds. The former `events` screen (45 seconds) remains available only with `?scene=events`; live launch information also remains in the existing launch feed and cards. Normal daytime rotation shows the new screen; clear-night Meteor Watch, the telescope, prayer and the quiz keep their existing priority.
- Data: **`sky-events.js`**, checked events through **March 31, 2027**. Rendering: `sky-events-view.js` and `sky-events-view.css`, all joined by `build.py`. Static HTML, SVG and CSS; no polling, canvas or animation.
- Events drop off automatically at midnight Eastern after their `date` (or inclusive `end` for multi-day events). Timed events use `utc`, which the page converts to America/New_York, including daylight saving time. Highest `priority` wins when a view cannot fit everything. `night: true` makes an event eligible for TONIGHT. Launches always show NET. Month-only launches use `monthOnly: true`. Supported types and fields are listed at the top of `sky-events.js`, including `spacewalk`; no upcoming spacewalk had been announced when this data was checked.
- **Refresh the monthly data weekly.** Check the sources in `sources` (USNO for the Moon and seasons, IMO or AMS for meteors, NASA for eclipses and missions, In-The-Sky.org or Sky & Telescope and NAOJ for planets, NASA, SpaceX or NextSpaceflight for launches). Correct delayed launches, add newly announced spacewalks and astronomy events, remove old entries if desired, and extend the list to at least 60 days ahead. Keep titles and details short so they fit one line. Update `updated` and `through`, then run `python3 build.py index.html`, rename `index.new.html` to `index.html`, and commit all changed files with `version.js`.
- If the data runs short, the footer says which date the calendar was checked through. If no future events remain, the screen is skipped.
- Preview: `?scene=skycal&skyview=week` or `?scene=skycal&skyview=month`.
