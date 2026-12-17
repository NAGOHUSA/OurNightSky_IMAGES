// Our Night Sky supporters relay (Cloudflare Worker, free plan)
// Buy Me a Coffee webhook -> KV -> the 24/7 stream reads /feed every 30 s.
//
//  POST /bmc            Buy Me a Coffee webhook (signature checked with BMC_SECRET)
//  GET  /feed           public JSON for the stream: recent thank-yous, approved dedications, all-time sponsors (no emails, no amounts)
//  GET  /admin?key=…    Greg's approval page for dedications (ADMIN_KEY)
//  POST /admin          approve / reject (form post from that page)
//  GET  /live?ch=UC…[&v=…] id and viewer count of the channel's current live video (for the stream's viewer count and chat)
//
// Secrets (wrangler secret put …): BMC_SECRET, ADMIN_KEY.  KV binding: SUP.
// Vars (wrangler.toml): DEDICATE_WORD (word in the Extra's title that marks a dedication), DEDICATE_HOURS.
// Created by Nagoh Creative for Our Night Sky.

const J = (o, s = 200, h = {}) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json', 'access-control-allow-origin': '*', 'cache-control': 'no-store', ...h } });
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

async function hmacHex(secret, body) {
  const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', k, new TextEncoder().encode(body));
  return [...new Uint8Array(sig)].map(b => b.toString(16).padStart(2, '0')).join('');
}
function safeEq(a, b) { if (!a || !b || a.length !== b.length) return false; let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i); return r === 0; }

const getList = async (env, k) => JSON.parse((await env.SUP.get(k)) || '[]');
const putList = (env, k, v) => env.SUP.put(k, JSON.stringify(v));

// First name only on screen, unless the supporter chose to stay anonymous
function displayName(d) {
  const t = String(d.supporter_name_type || '').toLowerCase(), n = String(d.supporter_name || '').trim();
  if (!n || t.includes('anon') || /^someone$/i.test(n)) return 'a friend';
  if (n.startsWith('@')) return n.replace(/[^\p{L}\p{N}@._'-]/gu, '').slice(0, 22) || 'a friend';
  const w = n.split(/\s+/).map(x => x.replace(/[^\p{L}\p{N}'-]/gu, '')).filter(Boolean);
  if (!w.length) return 'a friend';
  // first name plus last initial, e.g. "Brian H."
  return (w.length > 1 ? w[0] + ' ' + w[w.length - 1][0].toUpperCase() + '.' : w[0]).slice(0, 22);
}

async function onWebhook(req, env) {
  const body = await req.text();
  const sig = (req.headers.get('x-signature-sha256') || '').toLowerCase();
  if (!env.BMC_SECRET || !safeEq(sig, await hmacHex(env.BMC_SECRET, body))) return J({ ok: false, error: 'bad signature' }, 401);
  let ev; try { ev = JSON.parse(body); } catch { return J({ ok: false }, 400); }
  const type = ev.type || '', d = ev.data || {}, id = String(ev.event_id || d.id || Date.now());
  // ignore repeats (BMC retries)
  if (await env.SUP.get('seen:' + id)) return J({ ok: true, dup: true });
  await env.SUP.put('seen:' + id, '1', { expirationTtl: 7 * 86400 });
  if (/refund|cancel|paused|updated/.test(type)) return J({ ok: true, ignored: type });
  if (ev.live_mode === false) return J({ ok: true, test: true }); // Buy Me a Coffee test events: signature checked, nothing shown

  const name = displayName(d), now = Date.now();
  let kind = 'coffee', count = d.coffee_count || 1;
  if (type.startsWith('membership') || type.startsWith('recurring')) kind = 'member';
  else if (type.startsWith('extra_purchase')) kind = 'extra';
  else if (!type.startsWith('donation')) kind = 'other';

  const thanks = await getList(env, 'thanks');
  thanks.unshift({ id, ts: now, name, kind, count, level: d.membership_level_name || null, item: kind === 'extra' ? ((d.extras || [])[0] || {}).title || null : null });
  await putList(env, 'thanks', thanks.slice(0, 30));

  // permanent sponsors list: everyone who has ever supported ("This page sponsored by" on the stream)
  if (name !== 'a friend' && kind !== 'other') {
    const sp = await getList(env, 'sponsors'), k = name.toLowerCase(), ex = sp.find(x => x.name.toLowerCase() === k);
    if (ex) { if (kind === 'member') { ex.kind = 'member'; ex.level = d.membership_level_name || ex.level || null; } }
    else sp.push({ id, ts: now, name, kind, level: d.membership_level_name || null });
    await putList(env, 'sponsors', sp.slice(-1000));
  }

  // "Dedicate tonight's sky" Extra -> waits for Greg's approval
  const word = (env.DEDICATE_WORD || 'dedicat').toLowerCase();
  for (const x of d.extras || []) {
    if (!String(x.title || '').toLowerCase().includes(word)) continue;
    const text = String((x.question_answers || [])[0] || '').replace(/\s+/g, ' ').trim().slice(0, 120);
    if (!text) continue;
    const pend = await getList(env, 'pending');
    pend.unshift({ id: id + ':' + (x.id || 0), ts: now, from: name, text });
    await putList(env, 'pending', pend.slice(0, 50));
  }
  return J({ ok: true });
}

async function feed(env) {
  const now = Date.now(), hrs = +(env.DEDICATE_HOURS || 24);
  const thanks = (await getList(env, 'thanks')).filter(t => now - t.ts < 14 * 86400).slice(0, 20);
  const ded = (await getList(env, 'approved')).filter(x => now - x.approved < hrs * 36e5).map(({ id, text, from, approved }) => ({ id, text, from, until: approved + hrs * 36e5 }));
  const sponsors = (await getList(env, 'sponsors')).map(({ id, name, kind, level }) => ({ id, name, kind, level }));
  return J({ thanks, dedications: ded, sponsors, at: now }, 200, { 'cache-control': 'public, max-age=20' });
}

// GET /live?ch=CHANNEL_ID[&v=VIDEO_ID] -> {id, watching} of the channel's current live video
// Reads YouTube's own pages (no Data API quota). The channel's /live page is flaky from Cloudflare, so when it
// gives nothing and the stream page already knows the video (v=), the video's own watch page is tried as well.
const YT_H = { 'accept-language': 'en-US,en', 'cookie': 'CONSENT=YES+cb; SOCS=CAI', 'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36' };
function readLive(h, want) {
  const m = h.match(/<link rel="canonical" href="https:\/\/www\.youtube\.com\/watch\?v=([\w-]{11})"/);
  let id = null, watching = null;
  if (m && (!want || m[1] === want) && /"isLiveNow":true|"isLive":true/.test(h)) id = m[1];
  const w = h.match(/"text":"([\d,]+)"\},\{"text":" watching now"/) || h.match(/"originalViewCount":"(\d+)"/);
  if (id && w) watching = +String(w[1]).replace(/,/g, '');
  return { id, watching };
}
async function liveId(url) {
  const ch = url.searchParams.get('ch') || '', v = url.searchParams.get('v') || '';
  if (!/^UC[\w-]{22}$/.test(ch) || (v && !/^[\w-]{11}$/.test(v))) return J({ ok: false }, 400);
  const cache = caches.default, key = new Request('https://cache.local/live/' + ch + '/' + v);
  const hit = await cache.match(key); if (hit) return hit;
  let r = { id: null, watching: null }, via = null;
  try { r = readLive(await (await fetch(`https://www.youtube.com/channel/${ch}/live`, { headers: YT_H })).text()); if (r.id) via = 'live'; } catch (e) {}
  if (v && (!r.id || r.watching == null)) {
    try { const w = readLive(await (await fetch(`https://www.youtube.com/watch?v=${v}`, { headers: YT_H })).text(), v); if (w.id && w.watching != null) { r = w; via = 'watch'; } } catch (e) {}
  }
  // 60 s while live: the stream page asks once a minute, so the count on air is at most about 2 minutes old
  const res = J({ id: r.id, watching: r.watching, via, at: Date.now() }, 200, { 'cache-control': 'public, max-age=' + (r.id ? 60 : 20) });
  await cache.put(key, res.clone());
  return res;
}

async function admin(req, env, url) {
  const key = url.searchParams.get('key') || '';
  if (req.method === 'POST') {
    const f = await req.formData();
    if (!env.ADMIN_KEY || !safeEq(String(f.get('key') || ''), env.ADMIN_KEY)) return new Response('Not allowed', { status: 403 });
    const id = String(f.get('id')), act = String(f.get('act'));
    let pend = await getList(env, 'pending'); const item = pend.find(p => p.id === id); pend = pend.filter(p => p.id !== id);
    await putList(env, 'pending', pend);
    if (item && act === 'approve') {
      if (f.get('text')) item.text = String(f.get('text')).replace(/\s+/g, ' ').trim().slice(0, 120);
      const ap = await getList(env, 'approved'); ap.unshift({ ...item, approved: Date.now() }); await putList(env, 'approved', ap.slice(0, 50));
    }
    if (act === 'remove') { const ap = (await getList(env, 'approved')).filter(p => p.id !== id); await putList(env, 'approved', ap); }
    return Response.redirect(url.origin + '/admin?key=' + encodeURIComponent(String(f.get('key'))), 303);
  }
  if (!env.ADMIN_KEY || !safeEq(key, env.ADMIN_KEY)) return new Response('Not allowed', { status: 403 });
  const pend = await getList(env, 'pending'), ap = await getList(env, 'approved'), th = await getList(env, 'thanks');
  const hrs = +(env.DEDICATE_HOURS || 24), now = Date.now();
  const form = (p, acts) => `<form method="post"><input type="hidden" name="key" value="${esc(key)}"><input type="hidden" name="id" value="${esc(p.id)}">${acts}</form>`;
  const page = `<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>Our Night Sky supporters</title>
<style>body{font:16px system-ui;background:#070b16;color:#e8eef8;margin:0;padding:18px;max-width:640px}h1{font-size:22px}h2{font-size:17px;color:#7fe3d0;margin-top:26px}
.c{background:#101a33;border:1px solid #24324f;border-radius:12px;padding:12px;margin:10px 0}textarea{width:100%;box-sizing:border-box;background:#070b16;color:#fff;border:1px solid #33456b;border-radius:8px;padding:8px;font:16px system-ui}
button{font:600 15px system-ui;border:0;border-radius:8px;padding:9px 14px;margin:8px 8px 0 0}.ok{background:#7fe3d0;color:#04060c}.no{background:#33456b;color:#fff}small{color:#8a97ad}</style></head><body>
<h1>Our Night Sky supporters</h1><p><small>Dedications show on the stream's sky screens for ${hrs} hours after you approve them. Edit the wording before approving if needed.</small></p>
<h2>Waiting for approval (${pend.length})</h2>${pend.map(p => `<div class="c"><small>From ${esc(p.from)} · ${new Date(p.ts).toLocaleString('en-US', { timeZone: 'America/New_York' })}</small>
${form(p, `<textarea name="text" rows="2">${esc(p.text)}</textarea><button class="ok" name="act" value="approve">Approve</button><button class="no" name="act" value="reject">Reject</button>`)}</div>`).join('') || '<p><small>Nothing waiting.</small></p>'}
<h2>On screen now</h2>${ap.filter(x => now - x.approved < hrs * 36e5).map(p => `<div class="c">“${esc(p.text)}” <small>from ${esc(p.from)}</small>${form(p, '<button class="no" name="act" value="remove">Take down</button>')}</div>`).join('') || '<p><small>None.</small></p>'}
<h2>Recent thank-yous</h2>${th.slice(0, 15).map(t => `<div class="c">${esc(t.name)} <small>· ${esc(t.kind)}${t.count > 1 ? ' ×' + t.count : ''}${t.level ? ' · ' + esc(t.level) : ''} · ${new Date(t.ts).toLocaleString('en-US', { timeZone: 'America/New_York' })}</small></div>`).join('') || '<p><small>None yet.</small></p>'}
<p><small>Design and support by Nagoh Creative</small></p></body></html>`;
  return new Response(page, { headers: { 'content-type': 'text/html;charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' } });
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method === 'OPTIONS') return new Response(null, { headers: { 'access-control-allow-origin': '*', 'access-control-allow-methods': 'GET', 'access-control-max-age': '86400' } });
    if (url.pathname === '/bmc' && req.method === 'POST') return onWebhook(req, env);
    if (url.pathname === '/feed') return feed(env);
    if (url.pathname === '/live') return liveId(url);
    if (url.pathname === '/admin') return admin(req, env, url);
    return new Response('Our Night Sky supporters relay', { headers: { 'content-type': 'text/plain' } });
  }
};
