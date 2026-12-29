# Greg & Sam Explain (Greg, 2026-12-29: a new lesson every day, built at night; the same day: "not focus on kids but general audience", educational)
One lesson = one file `lessons/<date>-<slug>.js`, drawn into a 60 to 95 second 1920x1080 video by `lesson.py`. Greg and Sam ACT OUT the idea; they never just stand beside it.

**Order of every lesson:** Sam's silly question, Greg and Sam act it out, the real thing in space, a question with three choices (9 s to think), the answer, one thing to try at home, "Keep looking up!"

**Rules**
- Science only in the video and on the lesson page, so anyone can use it. No Bible verse here; the stream carries the Faith Moment.
- **Audience: curious people of any age, adults first.** Never address children ("kids", "boys and girls", "class", "ask a grown-up"), no baby talk. It stays clean, so families and classrooms can use it too.
- Settled science. One idea a lesson, plain words, dry and kind humor from Sam. **Every lesson has one real thing an adult would not know:** a real object, a real number or how astronomers actually found it out. No em dashes, nothing local to one state.
- Greg said no formal fact check is needed. Still read the finished script once against what is well established: people will repeat it. If a claim is shaky, change the line or the topic. Label drawings "Not to scale" when sizes or distances are wrong on purpose.
- Safety: never look at the Sun; nothing with fire, height, water depth or traffic in "try it".
- No repeats: check `ideas.md` and the files here.

**Make one**
1. Copy the shape of `2026-12-30-two-stars-peekaboo.js`. Helpers for drawing are in `K` in lesson.html; add new ones when useful.
2. `python3 lessons/lesson.py <file> --plan` (times), then `--still 1.5,8,... x.jpg` (at least 10 frames: every line and every moment something important happens). Look at them: nothing overlapping, cut off, or covering a face. The picture must match the words at that moment.
3. `python3 lessons/lesson.py <file> "<Title>.mp4"` (about 3 minutes). Under 6.5 MB.
4. Save to Google Drive (support@nagoh.us), folder "LESSONS - Greg and Sam", id 1qBTT-HBjgX-bkL8vjoPqlxKvd1drCDad: the mp4 and a one-page lesson page as a Google Doc. Names start with the date.
5. Lesson fields the website and YouTube use (in the lesson file): `about` (one line), `idea` (3 to 5 sentences with the real example), `tryit`, `thumb` (t = the second to picture, words = two short lines, `down`/`size`/`y` to keep the words off both faces, `sky` = the scene's top color). Make it with `--thumb thumb.jpg` and look at it. Never the same words or scene as an earlier thumbnail.
6. `python3 lessons/publish.py <lesson file> <mp4>` puts it on the list (`feed.json` for the website, `feed.js` for the stream) and makes the silent stream clip in `lessons/video/` (newest 8 stay). It shows by itself at 7 AM Eastern on its date.
7. Tick it off in `ideas.md`, commit only `lessons/`, push to live-stream. No page build is needed. Never commit the full mp4.
8. YouTube: `python3 lessons/publish.py <mp4> --upload yt.mp4` makes the copy under Chrome's limit; after scheduling, `python3 lessons/publish.py <lesson file> --yt <id>` and push. The website shows a lesson only once it has its YouTube id.

**Where lessons go now (Greg, 2026-12-29: "Yes to all and update the website too"):**
- Google Drive: video and lesson page.
- YouTube: a normal widescreen video, public 7:00 AM Eastern on its date, playlist "Greg & Sam Explain", NOT made for kids (true only while lessons are for a general audience). Uploaded the afternoon before by its own task.
- Live stream: once an hour from 7 AM Eastern until dark (`fun/lessons.js`), the newest and an older one in turn.
- Website: https://live.ournightsky.us/lessons/ (ONSLIVE `lessons/`) and the card on the home page; both read `feed.json` here.
- Not Substack, no emails.

**YouTube titles and thumbnails (Greg, 2026-12-29; this wins over the wording in the scheduled tasks):**
- Title about 55 characters at most, subject first, one emoji (example: "One Star or Two? Eclipsing Binaries Explained 🏮").
- Thumbnail: 0 to 3 words that do not repeat the title; one real object or striking scene from the lesson fills over half the frame; Greg and Sam small or left out; never a reused background, and a different layout from the last few lessons. A NASA public-domain picture of the real object is welcome, with its credit in the description.
