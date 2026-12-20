// Our Night Sky play-along relay (Cloudflare Worker + D1, free plan).
// Phones (via the QR code on the stream) light up the viewer map, report their sky, and vote / answer trivia.
// The stream page polls /api/feed every 5 s. Only city-level places are kept; IPs are never stored (only a daily salted hash for rate limits).
/*__GAMES__*/

const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'content-type' };
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', ...CORS } });
const KINDS = ['pin', 'clear', 'cloudy', 'meteor', 'iss'];
const clip = (s, n) => String(s || '').replace(/[^\p{L}\p{N} .,'-]/gu, '').trim().slice(0, n);
const BAD = /(fuck|shit|bitch|cunt|dick|cock|pussy|nigg|fag|slut|whore|porn|sex|rape|nazi|hitler|kill|http|www|\.com)/i;
// Classroom Sky Crew: a teacher adds the class to the map from live.ournightsky.us/classroom. Grade comes from a fixed list and the
// nickname is short and filtered, so no free text reaches the stream. No student names, city-level place only.
const GRADES = ['Pre-K', 'Kindergarten', '1st grade', '2nd grade', '3rd grade', '4th grade', '5th grade', '6th grade', '7th grade', '8th grade', '9th grade', '10th grade', '11th grade', '12th grade', 'Mixed grades', 'Homeschool', 'Club or group'];
const clsLabel = s => { const n = String(s || '').replace(/[^\p{L}\p{N} .'-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 22); return n.length > 1 && !BAD.test(n) ? n : ''; };
const cleanName = s => { const n = clip(s, 16).split(' ')[0]; return n.length > 1 && !BAD.test(n) ? n : ''; };

// The stream page posts chat spotters with a key that only the stream server has (local.js, not in git); only its hash lives here.
const SAMKEY_HASH = '8387ca9dc41060e689570c7769c1a6fc843c8aab3f6ea4b62feebb47d2b8744d';
const ytName = s => { const n = String(s || '').replace(/[^\p{L}\p{N} ._'@-]/gu, '').trim().slice(0, 24); return n.length > 1 && !BAD.test(n) ? n : ''; };
async function sha(s) { const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)); return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join(''); }
// Sunday 00:00 Eastern (UTC-5), the same week the stream page uses
function weekStart(now) { const d = new Date(now - 5 * 36e5); d.setUTCHours(0, 0, 0, 0); d.setUTCDate(d.getUTCDate() - d.getUTCDay()); return d.getTime() + 5 * 36e5; }
async function samBoard(db, since, lim) {
  const r = await db.prepare("SELECT voter, MAX(name) name, SUM(CASE WHEN rk=1 THEN 5 ELSE 3 END) pts, COUNT(*) c, SUM(CASE WHEN rk=1 THEN 1 ELSE 0 END) f FROM (SELECT voter,name,n,ROW_NUMBER() OVER (PARTITION BY n ORDER BY t) rk FROM sam WHERE t>?) GROUP BY voter ORDER BY pts DESC, c DESC LIMIT ?").bind(since, lim).all();
  return r.results.map(x => ({ name: x.name || ('Stargazer ' + String(x.voter).slice(-3).toUpperCase()), pts: x.pts, spots: x.c, firsts: x.f, yt: String(x.voter).startsWith('yt:') }));
}

// ---- iPhone app: "Greg's telescope just went live" push (Apple Push Notification service) ----
// The stream page reports once a minute while Seestar frames arrive (same key as chat spotters). The first report after
// SCOPE_QUIET starts one push; the cron trigger then sends it in small batches (free plan: 50 outside requests a run).
// Secrets Greg adds in the dashboard: APNS_KEY (the whole .p8 file) and APNS_KEY_ID. Without them nothing is sent.
const APP_TOPIC = 'NagohCreative.OurNightSky', APNS_TEAM = '5UMX8P46PH', SCOPE_FRESH = 18e4, SCOPE_QUIET = 4 * 36e5, PUSH_LIFE = 45 * 6e4, PUSH_BATCH = 40;
const getKv = async (db, k) => { const r = await db.prepare('SELECT v FROM kv WHERE k=?').bind(k).first(); return r ? JSON.parse(r.v) : null; };
const putKv = (db, k, v) => db.prepare('INSERT OR REPLACE INTO kv(k,v) VALUES(?,?)').bind(k, JSON.stringify(v)).run();
const b64u = x => btoa(typeof x === 'string' ? x : String.fromCharCode(...new Uint8Array(x))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
async function apnsJwt(env, db, now) {
  // Apple wants the same sign-in token reused for 20 to 60 minutes
  const old = await getKv(db, 'jwt'); if (old && now - old.t < 40 * 6e4) return old.j;
  const der = Uint8Array.from(atob(env.APNS_KEY.replace(/-----[^-]+-----|\s/g, '')), c => c.charCodeAt(0));
  const key = await crypto.subtle.importKey('pkcs8', der, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
  const body = b64u(JSON.stringify({ alg: 'ES256', kid: env.APNS_KEY_ID })) + '.' + b64u(JSON.stringify({ iss: APNS_TEAM, iat: Math.floor(now / 1000) }));
  const j = body + '.' + b64u(await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, new TextEncoder().encode(body)));
  await putKv(db, 'jwt', { t: now, j }); return j;
}
async function sendPushes(env, now) {
  const db = env.DB; await init(db);
  const job = await getKv(db, 'push'); if (!job || !env.APNS_KEY || !env.APNS_KEY_ID) return 0;
  const done = () => db.prepare('DELETE FROM kv WHERE k=?').bind('push').run();
  if (now - job.t > PUSH_LIFE) { await done(); return 0; }
  const L = (await db.prepare('SELECT token,sb FROM dev WHERE scope=1 AND token>? ORDER BY token LIMIT ?').bind(job.after, PUSH_BATCH).all()).results;
  // move on before sending: if a run is cut short, a few people miss one alert, and nobody gets it twice
  if (L.length < PUSH_BATCH) await done(); else await putKv(db, 'push', { ...job, after: L[L.length - 1].token });
  if (!L.length) return 0;
  const jwt = await apnsJwt(env, db, now), gone = [];
  const body = JSON.stringify({ aps: { alert: { title: "🔭 Greg's telescope is live!", body: job.target ? `Now showing: ${job.target}. Come look with us.` : 'See the real sky through his Seestar, right now.' }, sound: 'default' }, tab: 'live' });
  await Promise.all(L.map(async d => { try {
    const r = await fetch(`https://api.${d.sb ? 'sandbox.' : ''}push.apple.com/3/device/${d.token}`, { method: 'POST', body, headers: { authorization: 'bearer ' + jwt, 'apns-topic': APP_TOPIC, 'apns-push-type': 'alert', 'apns-priority': '10', 'apns-collapse-id': 'scope', 'apns-expiration': String(Math.floor(now / 1000) + 2700) } });
    if (r.status === 410 || (r.status === 400 && /BadDeviceToken|DeviceTokenNotForTopic/.test(await r.text()))) gone.push(d.token);
  } catch (e) {} }));
  if (gone.length) await db.batch(gone.map(t => db.prepare('DELETE FROM dev WHERE token=?').bind(t)));
  return L.length;
}

let ready = false;
async function init(db) {
  if (ready) return; ready = true;
  await db.batch([
    db.prepare('CREATE TABLE IF NOT EXISTS ev(id INTEGER PRIMARY KEY AUTOINCREMENT,t INTEGER,k TEXT,city TEXT,region TEXT,cc TEXT,lat REAL,lon REAL,name TEXT,h TEXT)'),
    db.prepare('CREATE INDEX IF NOT EXISTS ev_t ON ev(t)'),
    db.prepare('CREATE INDEX IF NOT EXISTS ev_h ON ev(h,k,t)'),
    db.prepare('CREATE TABLE IF NOT EXISTS sam(n INTEGER,voter TEXT,name TEXT,t INTEGER,PRIMARY KEY(n,voter))'),
    db.prepare('CREATE TABLE IF NOT EXISTS samx(voter TEXT,t INTEGER)'),
    db.prepare('CREATE TABLE IF NOT EXISTS cls(id INTEGER PRIMARY KEY AUTOINCREMENT,t INTEGER,grade TEXT,label TEXT,city TEXT,region TEXT,cc TEXT,lat REAL,lon REAL,h TEXT)'),
    db.prepare('CREATE TABLE IF NOT EXISTS dev(token TEXT PRIMARY KEY,scope INTEGER,sb INTEGER,t INTEGER,h TEXT)'),
    db.prepare('CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY,v TEXT)'),
    db.prepare('CREATE TABLE IF NOT EXISTS ans(n INTEGER,voter TEXT,choice INTEGER,name TEXT,t INTEGER,PRIMARY KEY(n,voter))'),
  ]);
}
async function ipHash(req) {
  const ip = req.headers.get('cf-connecting-ip') || '', d = new Date().toISOString().slice(0, 10);
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('ons-play|' + d + '|' + ip));
  return [...new Uint8Array(b)].slice(0, 8).map(x => x.toString(16).padStart(2, '0')).join('');
}
function here(req) {
  const c = req.cf || {};
  return { city: c.city || '', region: c.country === 'US' ? (c.region || '') : (c.country || ''), cc: c.country || '', lat: c.latitude ? Math.round(+c.latitude * 10) / 10 : null, lon: c.longitude ? Math.round(+c.longitude * 10) / 10 : null };
}
function pubRound(now) {
  const r = roundAt(now), o = { n: r.n, k: r.k, close: r.close, end: r.end, now };
  if (r.opts) o.opts = r.k === 'vote' ? r.opts.map(x => x[1]) : r.opts;
  if (r.q) o.q = r.q;
  if (r.k === 'trivia' && now > r.close) { o.a = r.a; o.fact = r.fact; }
  return o;
}

export default {
  async scheduled(ev, env, ctx) { ctx.waitUntil(sendPushes(env, Date.now())); },
  async fetch(req, env) {
    const url = new URL(req.url), p = url.pathname, now = Date.now();
    if (req.method === 'OPTIONS') return new Response(null, { headers: CORS });
    // the phone page lives at live.ournightsky.us/play (built from PAGE by make_site_page.js); old links and printed QR codes forward there
    if (p === '/' || p === '/play' || p === '/play/') return Response.redirect('https://live.ournightsky.us/play/' + url.search, 302);
    if (p === '/api/round') return json(pubRound(now));
    if (p === '/api/hello') return json({ ...here(req), round: pubRound(now) });
    const db = env.DB; await init(db);

    if (p === '/api/feed') {
      const since = Math.max(+url.searchParams.get('since') || 0, now - 36e5 * 24), n = +url.searchParams.get('n');
      const ev = (await db.prepare('SELECT id,t,k,city,region,cc,lat,lon,name FROM ev WHERE t>? ORDER BY t LIMIT 60').bind(since).all()).results;
      const ans = Number.isFinite(n) ? (await db.prepare('SELECT voter,choice,name,t FROM ans WHERE n=? LIMIT 500').bind(n).all()).results : [];
      const ss = Math.max(+url.searchParams.get('ss') || 0, now - 36e5);
      const sam = (await db.prepare('SELECT n,voter,name,t FROM sam WHERE t>? ORDER BY t LIMIT 100').bind(ss).all()).results;
      const o = { now, n, ev, ans, sam };
      if (url.searchParams.get('tot')) {
        const rows = (await db.prepare('SELECT k,COUNT(*) c,COUNT(DISTINCT region) r FROM ev WHERE t>? GROUP BY k').bind(now - 12 * 36e5).all()).results;
        const tot = { pin: 0, places: 0, clear: 0, cloudy: 0, meteor: 0, iss: 0 };
        rows.forEach(x => { tot[x.k] = x.c; if (x.k === 'pin') tot.places = x.r; });
        tot.sam = ((await db.prepare('SELECT COUNT(*) c FROM sam WHERE t>?').bind(now - 12 * 36e5).first()) || {}).c || 0;
        o.tot = tot;
        if (Math.random() < 0.05) await db.batch([db.prepare('DELETE FROM ev WHERE t<?').bind(now - 15 * 864e5), db.prepare('DELETE FROM ans WHERE t<?').bind(now - 2 * 864e5), db.prepare('DELETE FROM sam WHERE t<?').bind(now - 400 * 864e5), db.prepare('DELETE FROM samx WHERE t<?').bind(now - 864e5), db.prepare('DELETE FROM cls WHERE t<?').bind(now - 400 * 864e5)]);
      }
      return json(o);
    }

    if (p === '/api/classes') {
      // roll call for the stream's classroom scene and the teacher page: newest first, plus totals for the last 400 days
      const since = now - 400 * 864e5;
      const list = (await db.prepare('SELECT t,grade,label,city,region,cc,lat,lon FROM cls WHERE t>? ORDER BY t DESC LIMIT 60').bind(since).all()).results;
      const tot = await db.prepare("SELECT COUNT(*) c, COUNT(DISTINCT cc) n, COUNT(DISTINCT city||'|'||region) p FROM cls WHERE t>?").bind(since).first();
      return json({ now, list, tot: { classes: tot ? tot.c : 0, countries: tot ? tot.n : 0, places: tot ? tot.p : 0 } });
    }

    if (p === '/api/samboard') {
      const wk = weekStart(now);
      const [week, all, today] = await Promise.all([samBoard(db, wk, 10), samBoard(db, 0, 5), db.prepare('SELECT COUNT(*) c, COUNT(DISTINCT n) v FROM sam WHERE t>?').bind(now - 864e5).first()]);
      return json({ now, wk, week, all, today: today || { c: 0, v: 0 } });
    }

    if (p === '/api/scope' && req.method === 'GET') {
      const s = await getKv(db, 'scope'), live = !!s && now - s.t < SCOPE_FRESH;
      return json({ live, target: live && s.target ? s.target : null, push: !!(env.APNS_KEY && env.APNS_KEY_ID) });
    }

    if (req.method !== 'POST') return json({ error: 'not found' }, 404);
    let b = {}; try { b = await req.json(); } catch (e) { return json({ error: 'bad request' }, 400); }
    const h = await ipHash(req);

    if (p === '/api/pin' || p === '/api/report') {
      const k = p === '/api/pin' ? 'pin' : String(b.k || '');
      if (!KINDS.includes(k) || k === 'pin' && p !== '/api/pin') return json({ error: 'bad kind' }, 400);
      const wait = k === 'pin' ? 6 * 36e5 : 3 * 6e4;
      const dup = await db.prepare('SELECT t FROM ev WHERE h=? AND k=? AND t>? LIMIT 1').bind(h, k, now - wait).first();
      if (dup) return json({ ok: true, dup: true });
      const hr = here(req);
      let loc = hr;
      if (k === 'pin' && b.city && Number.isFinite(+b.lat) && Number.isFinite(+b.lon)) loc = { city: clip(b.city, 40), region: clip(b.region, 40), cc: clip(b.cc, 2), lat: Math.round(+b.lat * 10) / 10, lon: Math.round(+b.lon * 10) / 10 };
      if (!loc.city || !Number.isFinite(+loc.lat)) { if (k === 'pin') return json({ error: 'no place' }, 400); loc = { city: '', region: '', cc: '', lat: null, lon: null }; }
      if (BAD.test(loc.city + ' ' + loc.region)) return json({ error: 'bad place' }, 400);
      await db.prepare('INSERT INTO ev(t,k,city,region,cc,lat,lon,name,h) VALUES(?,?,?,?,?,?,?,?,?)').bind(now, k, loc.city, loc.region, loc.cc, loc.lat, loc.lon, cleanName(b.name), h).run();
      return json({ ok: true, city: loc.city, region: loc.region });
    }

    if (p === '/api/class') {
      const g = GRADES[+b.grade], lab = clsLabel(b.label);
      if (!g) return json({ error: 'bad grade' }, 400);
      if (String(b.label || '').trim() && !lab) return json({ error: 'bad label' }, 400);
      if (!b.city || !Number.isFinite(+b.lat) || !Number.isFinite(+b.lon) || Math.abs(+b.lat) > 90 || Math.abs(+b.lon) > 180) return json({ error: 'no place' }, 400);
      const loc = { city: clip(b.city, 40), region: clip(b.region, 40), cc: clip(b.cc, 2).toUpperCase(), lat: Math.round(+b.lat * 10) / 10, lon: Math.round(+b.lon * 10) / 10 };
      if (!loc.city || BAD.test(loc.city + ' ' + loc.region)) return json({ error: 'bad place' }, 400);
      // one check-in per network every 6 hours, and the same class in the same place is counted once a day
      const dup = await db.prepare('SELECT t FROM cls WHERE (h=? AND t>?) OR (grade=? AND label=? AND city=? AND region=? AND t>?) LIMIT 1').bind(h, now - 6 * 36e5, g, lab, loc.city, loc.region, now - 864e5).first();
      if (dup) return json({ ok: true, dup: true, city: loc.city, region: loc.region });
      const name = lab ? g + ' · ' + lab : g;
      await db.batch([
        db.prepare('INSERT INTO cls(t,grade,label,city,region,cc,lat,lon,h) VALUES(?,?,?,?,?,?,?,?,?)').bind(now, g, lab, loc.city, loc.region, loc.cc, loc.lat, loc.lon, h),
        db.prepare('INSERT INTO ev(t,k,city,region,cc,lat,lon,name,h) VALUES(?,?,?,?,?,?,?,?,?)').bind(now, 'class', loc.city, loc.region, loc.cc, loc.lat, loc.lon, name, h),
      ]);
      return json({ ok: true, city: loc.city, region: loc.region, name });
    }

    if (p === '/api/scope') {
      if (await sha(String(b.key || '')) !== SAMKEY_HASH) return json({ error: 'forbidden' }, 403);
      const s = await getKv(db, 'scope'), raw = clip(b.target, 40), target = BAD.test(raw) ? '' : raw;
      // clouds and restarts make the feed come and go: one push, then quiet until it has been off for hours
      if (!s || now - s.t > SCOPE_QUIET) await putKv(db, 'push', { t: now, after: '', target });
      await putKv(db, 'scope', { t: now, target });
      return json({ ok: true });
    }

    if (p === '/api/device') {
      // an iPhone that wants (or no longer wants) the telescope alert; only Apple's push token is kept
      const tok = String(b.token || '').toLowerCase();
      if (!/^[0-9a-f]{64,200}$/.test(tok)) return json({ error: 'bad token' }, 400);
      if (!(Array.isArray(b.topics) && b.topics.includes('scope'))) { await db.prepare('DELETE FROM dev WHERE token=?').bind(tok).run(); return json({ ok: true }); }
      const many = await db.prepare('SELECT COUNT(*) c FROM dev WHERE h=? AND token<>?').bind(h, tok).first();
      if (many && many.c >= 20) return json({ error: 'too many' }, 429);
      await db.prepare('INSERT OR REPLACE INTO dev(token,scope,sb,t,h) VALUES(?,1,?,?,?)').bind(tok, b.sandbox ? 1 : 0, now, h).run();
      return json({ ok: true });
    }

    if (p === '/api/samchat') {
      // chat spotters (YouTube channel id + display name) relayed by the stream page
      if (await sha(String(b.key || '')) !== SAMKEY_HASH) return json({ error: 'forbidden' }, 403);
      const st = [];
      for (const x of (Array.isArray(b.spots) ? b.spots.slice(0, 60) : [])) {
        const a = samAt(+x.n), t = +x.t, id = clip(x.id, 40).replace(/\s/g, '');
        if (!a || !id || !(t >= a.start - 3000 && t <= a.end + 12e4)) continue;
        st.push(db.prepare('INSERT OR IGNORE INTO sam(n,voter,name,t) VALUES(?,?,?,?)').bind(a.n, 'yt:' + id, ytName(x.name), t));
      }
      if (st.length) await db.batch(st);
      return json({ ok: true, n: st.length });
    }

    if (p === '/api/sam') {
      // a tap counts if Sam was on screen within the last ~90 s (the stream runs a little behind real time)
      const voter = clip(b.voter, 24).replace(/\s/g, '');
      if (voter.length < 8) return json({ error: 'bad voter' }, 400);
      const miss = await db.prepare('SELECT COUNT(*) c FROM samx WHERE voter=? AND t>?').bind(voter, now - 6e5).first();
      if (miss && miss.c >= 4) return json({ ok: true, hit: false, wait: true });
      const a = samNear(now, 9e4);
      if (!a) { await db.prepare('INSERT INTO samx(voter,t) VALUES(?,?)').bind(voter, now).run(); return json({ ok: true, hit: false }); }
      await db.prepare('INSERT OR IGNORE INTO sam(n,voter,name,t) VALUES(?,?,?,?)').bind(a.n, voter, ytName(b.name), now).run();
      const r = await db.prepare('SELECT COUNT(*) c FROM sam WHERE n=? AND t<=(SELECT t FROM sam WHERE n=? AND voter=?)').bind(a.n, a.n, voter).first();
      return json({ ok: true, hit: true, rank: r ? r.c : 1 });
    }

    if (p === '/api/answer') {
      const r = roundAt(now), c = +b.choice, voter = clip(b.voter, 24).replace(/\s/g, '');
      if (+b.n !== r.n || now > r.close || !(r.k === 'vote' || r.k === 'trivia')) return json({ error: 'closed' }, 409);
      if (!(c >= 0 && c <= 2) || voter.length < 8) return json({ error: 'bad answer' }, 400);
      const sql = r.k === 'vote' ? 'INSERT OR REPLACE INTO ans(n,voter,choice,name,t) VALUES(?,?,?,?,?)' : 'INSERT OR IGNORE INTO ans(n,voter,choice,name,t) VALUES(?,?,?,?,?)';
      await db.prepare(sql).bind(r.n, voter, c, cleanName(b.name), now).run();
      return json({ ok: true });
    }
    return json({ error: 'not found' }, 404);
  },
};

const PAGE = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Play along · Our Night Sky</title><meta name="theme-color" content="#060a16">
<meta name="description" content="Play along with the Our Night Sky 24/7 live stream: light up the viewer map, report your sky, vote and answer sky trivia.">
<style>
:root{--bg:#060a16;--card:#0d1630;--ink:#e8eef8;--dim:#8a97ad;--acc:#7fe3d0;--warm:#ffd27f;--line:rgba(159,195,255,.18)}
*{box-sizing:border-box}html{background:#060a16}body{margin:0;background:radial-gradient(ellipse at 50% 0,#13224a,#060a16 70%) fixed;color:var(--ink);font:16px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;padding:18px 16px 40px;max-width:520px;margin:auto}
h1{font-size:24px;margin:4px 0 2px}h1 span{color:#ff6b6b;font-size:13px;vertical-align:middle;margin-left:6px}.sub{color:var(--dim);margin:0 0 16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:16px;margin-bottom:14px}
.card h2{font-size:18px;margin:0 0 4px}.card p{color:var(--dim);margin:0 0 12px;font-size:14px}
button{font:600 17px system-ui,sans-serif;color:var(--ink);background:#1a2a55;border:1px solid var(--line);border-radius:14px;padding:14px;width:100%;cursor:pointer;text-align:left}
button:active{transform:scale(.98)}button.big{background:linear-gradient(90deg,#1f6f63,#2a5aa8);text-align:center;border:0}
button.done{background:#173a35;border-color:var(--acc);color:var(--acc)}button:disabled{opacity:.55}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}.grid button{text-align:center;padding:16px 8px}
.opts{display:grid;gap:10px}.where{font-size:17px;margin-bottom:10px}.where b{color:var(--warm)}
a{color:var(--acc)}.link{background:none;border:0;color:var(--acc);padding:6px 0;width:auto;font-size:14px;text-decoration:underline}
input{font:16px system-ui;width:100%;padding:12px;border-radius:12px;border:1px solid var(--line);background:#091124;color:var(--ink);margin-bottom:10px}
.ok{color:var(--acc);font-weight:600;margin-top:10px;min-height:1.2em}.tim{color:var(--warm);font-size:14px;margin-bottom:8px}
.q{font-size:18px;font-weight:600;margin-bottom:10px}.foot{color:var(--dim);font-size:12px;text-align:center;margin-top:18px}
.hl{border-color:var(--acc)!important;background:#173a35!important}
.samrow{display:flex;gap:12px;align-items:center;margin-bottom:10px}.samimg{flex:0 0 74px;height:88px}.samimg svg{width:100%;height:100%}.samrow p{margin:0}
.bd{margin:0;padding-left:26px;font-size:16px}.bd li{padding:5px 0;border-bottom:1px solid var(--line)}.bd li b{color:var(--warm);float:right}.bd li:first-child{font-weight:700}
.nrow{display:flex;gap:10px}.nrow input{flex:1;min-width:0;margin:0}.nrow button{flex:0 0 auto;width:auto;padding:0 22px;text-align:center}
</style></head><body>
<h1>Our Night Sky <span>● LIVE</span></h1><p class="sub">Play along with the 24/7 live sky. What you tap shows up on the stream in seconds.</p>

<div class="card"><h2>⭐ Your YouTube name (optional)</h2><p>Use the name you have on YouTube. It shows on screen with your light, your sky reports, your trivia wins and the Sam Spotter leaderboard.</p><div class="nrow"><input id="nm" maxlength="24" placeholder="Your YouTube name" autocomplete="nickname" enterkeyhint="done"><button id="nmBtn" type="button">Save</button></div><div class="ok" id="nmOk"></div></div>

<div class="card" id="cMap"><h2>📍 Light up the map</h2><p>Add a glowing light where you're watching from.</p>
<div class="where" id="where">Finding your city…</div>
<div id="chg" hidden><input id="cityIn" placeholder="Type your city, e.g. Macon" autocomplete="off"><div class="opts" id="cityRes"></div></div>
<button class="big" id="pinBtn" disabled>✨ Light my spot</button><button class="link" id="chgBtn">Not right? Change city</button><div class="ok" id="pinOk"></div></div>

<div class="card" id="cGame"><h2 id="gT">🎮 Live game</h2><div class="tim" id="gTim"></div><div class="q" id="gQ"></div><div class="opts" id="gOpts"></div><div class="ok" id="gOk"></div></div>

<div class="card" id="cSam"><div class="samrow"><div class="samimg">__SAM_MINI__</div><div><h2>🐾 Spot Sam!</h2><p>Sam, Greg's puppy, sneaks onto the stream at random. Tap the moment you see him for stars ⭐ (first spotter gets 5).</p></div></div>
<button class="big" id="samBtn">🐶 I spotted Sam!</button><div class="ok" id="samOk"></div></div>

<div class="card" id="cBoard"><h2>🏆 Top Sam Spotters this week</h2><p id="bdSub">Resets every Sunday. First to spot Sam gets 5 stars, everyone after gets 3.</p><ol class="bd" id="bd"><li>No spotters yet this week. Be the first!</li></ol></div>

<div class="card"><h2>🔭 Your sky right now</h2><p>Tell everyone watching what you can see.</p>
<div class="grid"><button data-k="clear">✨ Clear</button><button data-k="cloudy">☁️ Cloudy</button><button data-k="meteor">☄️ I saw a meteor!</button><button data-k="iss">🛰️ I saw the space station</button></div><div class="ok" id="repOk"></div></div>


<p class="foot"><a href="https://www.youtube.com/@ournightskyus/live">Watch the live stream</a> · We only keep your city, never your exact location.<br>Our Night Sky · Keep looking up!</p>
<script>
const $=id=>document.getElementById(id),ls={g(k){try{return localStorage.getItem(k)}catch(e){return null}},s(k,v){try{localStorage.setItem(k,v)}catch(e){}}};
let voter=ls.g('ons_voter');if(!voter){voter=Math.random().toString(36).slice(2)+Math.random().toString(36).slice(2);ls.s('ons_voter',voter)}
$('nm').value=ls.g('ons_name')||'';if($('nm').value)$('nmBtn').textContent='✓ Saved';
const saveName=()=>{const n=$('nm').value.trim();ls.s('ons_name',n);$('nmBtn').textContent='✓ Saved';$('nmOk').textContent=n?'Saved! Hi '+n+' 👋 Your name now goes with everything you tap.':'Saved. You will show as a stargazer.';$('nm').blur()};
$('nmBtn').onclick=saveName;$('nm').onkeydown=e=>{if(e.key==='Enter')saveName()};$('nm').oninput=()=>{$('nmBtn').textContent='Save';$('nmOk').textContent=''};
const post=(p,b)=>fetch(p,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({...b,name:$('nm').value.trim()})}).then(r=>r.json());
let loc=null,skew=0,round=null,picked={};
const loadBoard=()=>fetch('/api/samboard').then(r=>r.json()).then(d=>{if(!d.week||!d.week.length)return;const T=['🏆','🥈','🥉'];$('bd').innerHTML='';d.week.forEach((x,i)=>{const li=document.createElement('li');li.textContent=(T[i]||'')+' '+x.name+(x.firsts?' · '+x.firsts+' first':'');const b=document.createElement('b');b.textContent=x.pts+' ⭐';li.prepend(b);$('bd').appendChild(li)})}).catch(()=>{});loadBoard();setInterval(loadBoard,6e4);
let samWait=0;$('samBtn').onclick=async()=>{if(Date.now()<samWait)return;const B=$('samBtn');B.disabled=true;$('samOk').textContent='';
  try{const r=await post('/api/sam',{voter});
    if(r.hit){$('samOk').textContent=r.rank===1?'🎉 You got him FIRST! +5 stars. Watch for your name on the stream!':'🎉 You spotted Sam! You were #'+r.rank+'. +3 stars ⭐';setTimeout(loadBoard,1500);samWait=Date.now()+30e3;B.textContent='🐾 Got him! Watch for the next one';setTimeout(()=>{B.textContent='🐶 I spotted Sam!';B.disabled=false},30e3);return}
    $('samOk').textContent=r.wait?'Too many guesses! Take a breather and watch for him. 👀':'Not yet! Sam is hiding. Keep watching 👀';samWait=Date.now()+(r.wait?6e4:15e3)}
  catch(e){$('samOk').textContent='Could not reach the stream. Try again.';samWait=Date.now()+5e3}
  setTimeout(()=>{B.disabled=false},Math.max(0,samWait-Date.now()))};
const label=l=>l.city+(l.region?', '+l.region:'');
fetch('/api/hello').then(r=>r.json()).then(h=>{skew=h.round.now-Date.now();if(h.city){loc=h;$('where').innerHTML='Watching from <b></b>?';$('where').querySelector('b').textContent=label(h);$('pinBtn').disabled=false}else{$('where').textContent='Type your city below.';$('chg').hidden=false}showRound(h.round)});
$('chgBtn').onclick=()=>{$('chg').hidden=false;$('cityIn').focus()};
let ct;$('cityIn').oninput=()=>{clearTimeout(ct);ct=setTimeout(async()=>{const q=$('cityIn').value.trim();if(q.length<2)return;
  const r=await fetch('https://geocoding-api.open-meteo.com/v1/search?count=5&language=en&format=json&name='+encodeURIComponent(q)).then(r=>r.json()).catch(()=>({}));
  $('cityRes').innerHTML='';(r.results||[]).forEach(g=>{const b=document.createElement('button');const l={city:g.name,region:g.country_code==='US'?(g.admin1||''):(g.country||''),cc:g.country_code||'',lat:g.latitude,lon:g.longitude};b.textContent=label(l)+(g.country_code==='US'?'':'');b.onclick=()=>{loc=l;loc.chosen=1;$('where').innerHTML='Watching from <b></b>';$('where').querySelector('b').textContent=label(l);$('chg').hidden=true;$('pinBtn').disabled=false};$('cityRes').appendChild(b)})},350)};
$('pinBtn').onclick=async()=>{$('pinBtn').disabled=true;const r=await post('/api/pin',loc&&loc.chosen?loc:{}).catch(()=>({}));
  if(r.ok){$('pinBtn').textContent='🌟 You\\'re on the map!';$('pinBtn').classList.add('done');$('pinOk').textContent=r.dup?'Your light is already glowing tonight. Look for it on the viewer map!':'Look for your light on the viewer map. It shows up within a few seconds.'}else{$('pinBtn').disabled=false;$('pinOk').textContent='Hmm, that didn\\'t work. Try again or change your city.'}};
document.querySelectorAll('[data-k]').forEach(b=>b.onclick=async()=>{b.disabled=true;const r=await post('/api/report',{k:b.dataset.k}).catch(()=>({}));b.classList.add('done');
  $('repOk').textContent=r.ok?(b.dataset.k==='meteor'?'☄️ Wow! Counted. Keep watching!':b.dataset.k==='iss'?'🛰️ Awesome! Wave at the crew!':'Thanks! Shared with everyone watching.'):'Try again in a moment.';setTimeout(()=>{b.disabled=false;b.classList.remove('done')},180000)});
function showRound(r){round=r;const g=$('gOpts');g.innerHTML='';$('gOk').textContent='';const open=r.k!=='board'&&Date.now()+skew<r.close;
  if(r.k==='vote'){$('gT').textContent='🔭 You pick what\\'s next';$('gQ').textContent=open?'What should the stream show next?':'Votes are in! Watch the stream.'}
  else if(r.k==='trivia'){$('gT').textContent='✨ Sky trivia';$('gQ').textContent=r.q}
  else{$('gT').textContent='🎮 Live game';$('gQ').textContent='Next game starts soon. Leaderboard is on screen now!'}
  (r.opts||[]).forEach((o,i)=>{const b=document.createElement('button');b.textContent=(r.k==='vote'?(i+1):'ABC'[i])+'   '+o;if(picked[r.n]===i)b.classList.add('hl');if(r.a!=null&&i===r.a)b.classList.add('hl');b.disabled=!open||picked[r.n]!=null&&r.k==='trivia';
    b.onclick=async()=>{const x=await post('/api/answer',{n:r.n,choice:i,voter}).catch(()=>({}));if(x.ok){picked[r.n]=i;showRound(r);$('gOk').textContent=r.k==='vote'?'Vote counted! You can change it until the round closes.':'Locked in! Watch the stream for the answer.'}else $('gOk').textContent='This round just closed. A new one starts soon!'};g.appendChild(b)});
  if(r.k==='trivia'&&r.a!=null)$('gOk').textContent=(picked[r.n]===r.a?'⭐ You got it! ':picked[r.n]!=null?'Not this time. ':'')+'Answer: '+r.opts[r.a]+'. '+r.fact}
setInterval(async()=>{const now=Date.now()+skew;if(round){const left=Math.max(0,Math.round((round.close-now)/1000));$('gTim').textContent=round.k!=='board'&&left>0?'Closes in '+Math.floor(left/60)+':'+String(left%60).padStart(2,'0'):''}
  if(!round||now>round.end||(round.k==='trivia'&&now>round.close&&round.a==null)){const r=await fetch('/api/round').then(r=>r.json()).catch(()=>null);if(r){skew=r.now-Date.now();showRound(r)}}},1000);
</script></body></html>`;
