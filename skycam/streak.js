/* Streak spotter for Greg's sky camera (Greg, 2026-12-28). Night pictures arrive about every 2 s; the Mac relay keeps a streak glowing for about 8 s.
   A meteor is there all at once and then stops. A plane or satellite adds a new piece in every picture. So: look for a thin new line, wait two more pictures, and
   keep it only if the line did not go on growing. No page code in here, so it can be tested on real recordings (see "Meteor cam extras" in CLAUDE.md). */
(function (root) {
  const W = 528, H = 297, N = W * H;
  function make() { return { B: [], C: [], P: [] } }
  // new line-shaped patches in p (grey, W x H) that were in neither of the two pictures before it
  function lines(p, a, b) {
    const d = new Float32Array(N), m = new Uint8Array(N); let s = 0, c = 0;
    for (let i = 0; i < N; i += 7) { const v = p[i] - Math.max(a[i], b[i]); if (v < 20 && v > -20) { s += v * v; c++ } }
    const T = Math.max(9, 5 * Math.sqrt(s / Math.max(1, c))); let k = 0;
    for (let y = 2; y < H - 2; y++) for (let x = 2; x < W - 2; x++) { if (x > W * .68 && y > H * .91) continue; const i = y * W + x, v = p[i] - Math.max(a[i], b[i]); if (v > T) { d[i] = v; m[i] = 1; k++ } }
    if (k > N * .13) return null;                      // lightning, clouds, the camera's own light changing: the whole picture
    const out = [];
    const patches = (T, I) => { const st = [], R = [], u = new Uint8Array(N); for (const i of I) { if (u[i] || d[i] < T) continue; u[i] = 1; st.push(i); const P = [];
      while (st.length) { const j = st.pop(); P.push(j); const x = j % W; for (let q = -3; q <= 3; q++) for (let r = -3; r <= 3; r++) { const h = j + q * W + r; if (x + r >= 0 && x + r < W && h >= 0 && h < N && !u[h] && d[h] >= T) { u[h] = 1; st.push(h) } } }
      R.push(P) } return R };
    const fit = P => { let w = 0, sx = 0, sy = 0, pk = 0; for (const j of P) { const v = d[j], x = j % W; w += v; sx += v * x; sy += v * ((j - x) / W); if (v > pk) pk = v } const cx = sx / w, cy = sy / w; let xx = 0, yy = 0, xy = 0;
      for (const j of P) { const v = d[j], x = j % W - cx, y = (j - j % W) / W - cy; xx += v * x * x; yy += v * y * y; xy += v * x * y }
      const t = Math.atan2(2 * xy, xx - yy) / 2, ux = Math.cos(t), uy = Math.sin(t), big = (xx + yy) / 2 + Math.hypot((xx - yy) / 2, xy), sd = Math.sqrt(Math.max(0, (xx + yy - big) / w)); let lo = 1e9, hi = -1e9;
      for (const j of P) { const e = (j % W - cx) * ux + ((j - j % W) / W - cy) * uy; if (e < lo) lo = e; if (e > hi) hi = e }
      return { x: cx, y: cy, ux, uy, a: [cx + ux * lo, cy + uy * lo], b: [cx + ux * hi, cy + uy * hi], len: hi - lo, sd, n: P.length, f: w, pk } };
    const all = []; for (let i = 0; i < N; i++) if (m[i]) all.push(i);
    for (const P of patches(T, all)) { if (P.length < 5) continue; const c = fit(P); c.line = lineOf(c);
      // a bright one blooms into a glow: look for the line inside it, where it is brightest
      if (!c.line && c.pk > 45) for (const z of [.3, .45, .6, .75, .88]) { const q = patches(c.pk * z, P).sort((x, y) => y.length - x.length)[0], e = q && q.length > 7 && fit(q); if (e && lineOf(e)) { Object.assign(c, { ...e, f: c.f, n: c.n, line: true }); break } }
      out.push(c) }
    // a picture full of patches is cloud or a bumped camera, not one meteor
    const B = out.filter(c => c.n > 24).sort((x, y) => y.f - x.f); if (B.length > 3 && B[3].f > B[0].f * .12) return null;
    return out }
  const lineOf = c => c.len >= 11 && c.sd < 6 && c.len > c.sd * 7;
  // does patch q carry on the line c (within a narrow lane, near one of its ends)?
  function goesOn(c, q) { const e = (q.x - c.x) * c.ux + (q.y - c.y) * c.uy, o = Math.abs((q.x - c.x) * c.uy - (q.y - c.y) * c.ux), h = c.len / 2; return o < 5 + Math.abs(e) * .07 && Math.abs(e) < h + Math.max(26, c.len * 1.6) }
  // the same for an older patch: a blinking plane leaves gaps, so the lane may be longer
  const lane = (c, q, gap) => { const e = Math.abs((q.x - c.x) * c.ux + (q.y - c.y) * c.uy), o = Math.abs((q.x - c.x) * c.uy - (q.y - c.y) * c.ux); return e > c.len / 2 && o < 4 + e * .09 && e < c.len / 2 + gap * 22 + 14 };
  const edge = c => [c.a, c.b].some(p => p[0] < 12 || p[1] < 12 || p[0] > W - 12 || p[1] > H - 12);
  const join = (c, q) => { let u = c.a, v = c.b, m = 0; const L = [c.a, c.b, q.a, q.b]; for (const s of L) for (const t of L) { const d = Math.hypot(s[0] - t[0], s[1] - t[1]); if (d > m) { m = d; u = s; v = t } } return { ...c, a: u, b: v, len: m, x: (u[0] + v[0]) / 2, y: (u[1] + v[1]) / 2, ux: (v[0] - u[0]) / m, uy: (v[1] - u[1]) / m, f: c.f + q.f } };
  /* one more picture (grey, W x H) at time t (ms). Returns null or {kind: 'streak' | 'flash' (bright, but no clear direction) | 'mover', a, b (ends, 0 to 1), len, t} for something decided now. */
  function add(S, p, t) {
    const l = S.B[S.B.length - 1]; if (l) { let same = 1; for (let i = 0; i < N; i += 97) if (l.p[i] !== p[i]) { same = 0; break } if (same) return null }
    if (l && t - l.t > 15000) { S.B = []; S.C = []; S.P = [] }
    const b = S.B, L = b.length > 1 ? lines(p, b[b.length - 1].p, b[b.length - 2].p) : []; b.push({ p, t }); if (b.length > 3) b.shift(); let out = null;
    S.L = L || [];
    for (const c of S.C) { c.k++; const q = L && c.s.line && L.find(q => goesOn(c.s, q)); if (q) { c.on++; c.s = join(c.s, q) } }
    // a moving light was already moving in the picture before: its trail then starts where an older patch ended
    if (L) for (const s of L) if ((s.line || s.f > 9000 && s.pk > 40) && !S.C.some(c => goesOn(c.s, s))) S.C.push({ s, t, k: 0, on: 0, was: S.P.some(q => lane(s, q, (t - q.t) / 2000)) });
    if (L) for (const q of L) if (q.f > 500 && q.len > 3 || q.f > 1500) S.P.push({ x: q.x, y: q.y, t }); S.P = S.P.filter(q => t - q.t < 14000).slice(-80);
    S.C = S.C.filter(c => { if (c.on > 1 || c.on && (c.was || edge(c.s))) { if (!out) out = { ...fin(c), kind: 'mover' }; return false } if (c.k < 2) return true; if (!c.was && (!c.s.line || c.s.len >= 13 && c.s.f > 900) && (!out || c.s.f > out.f)) out = { ...fin(c), kind: c.s.line ? 'streak' : 'flash' }; return false });
    return out }
  const fin = c => ({ a: [c.s.a[0] / W, c.s.a[1] / H], b: [c.s.b[0] / W, c.s.b[1] / H], len: c.s.len, sd: c.s.sd, sure: !!c.s.line && c.s.len >= 22 && c.s.len > c.s.sd * 9, f: Math.round(c.s.f), t: c.t });
  const api = { W, H, make, add, lines }; root.ONS_STREAK = api; if (typeof module !== 'undefined') module.exports = api;
})(typeof window === 'undefined' ? globalThis : window);
