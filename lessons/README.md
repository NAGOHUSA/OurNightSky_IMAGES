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
5. Tick it off in `ideas.md`, commit only `lessons/`, push to live-stream. Never commit an mp4.

**Where lessons go now:** Google Drive only. YouTube, the live stream, the classroom page and Substack are NOT switched on. Greg decides; change this line when he does.
