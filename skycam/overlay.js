/* Star names and constellation lines over Greg's sky camera (Greg, 2026-12-25).
   Nobody measures where the camera points. The page finds the stars in the night picture, matches their pattern with the star catalogue
   (comets/stars.js) and so works out the exact aim. The camera stands still, so the aim is kept and the names follow the turning sky by calculation.
   Every check also asks "are the stars where I expect them?": names are only drawn when that was yes lately, so never on clouds, and a bumped camera is found again by itself.
   Lens measured 2026-12-25 from a real frame (67 stars, 0.9 px): 104 x 56 degrees. */
(function () {
  const L0 = { w: 1920, f: 1128.9, k: -0.0786, cx: 947.1, cy: 542.7 }, R = Math.PI / 180, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = a => { const n = Math.hypot(...a) || 1; return a.map(v => v / n) };
  const vec = (ra, de) => [Math.cos(de * R) * Math.cos(ra * R), Math.cos(de * R) * Math.sin(ra * R), Math.sin(de * R)];
  const mul = (M, v) => M.map(r => dot(r, v));   // M = rows
  // camera frame: x right, y up, z backwards
  function toPix(v, w) { const s = w / L0.w, t = Math.acos(Math.max(-1, Math.min(1, -v[2]))); if (t > 1.2) return null; const r = L0.f * (t + L0.k * t * t * t) * s, q = Math.hypot(v[0], v[1]) || 1; return [L0.cx * s + r * v[0] / q, L0.cy * s - r * v[1] / q] }
  function toVec(x, y, w) { const s = L0.w / w, a = x * s - L0.cx, b = L0.cy - y * s, r = Math.hypot(a, b) / L0.f; let t = r; for (let i = 0; i < 8; i++) t = r / (1 + L0.k * t * t); const q = Math.hypot(a, b) || 1; return [Math.sin(t) * a / q, Math.sin(t) * b / q, -Math.cos(t)] }

  // bright points: brighter than their surroundings, small and round
  function blobs(img, W, H, low = 16) {
    const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0, W, H);
    const d = g.getImageData(0, 0, W, H).data, n = W * H, p = new Float32Array(n), I = new Float64Array((W + 1) * (H + 1));
    for (let i = 0; i < n; i++) p[i] = (d[i * 4] + d[i * 4 + 1] + d[i * 4 + 2]) / 3;
    for (let y = 0; y < H; y++) { let s = 0; for (let x = 0; x < W; x++) { s += p[y * W + x]; I[(y + 1) * (W + 1) + x + 1] = I[y * (W + 1) + x + 1] + s } }
    const q = new Float32Array(n), B = 13; let v2 = 0, vn = 0;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const x0 = Math.max(0, x - B), x1 = Math.min(W, x + B + 1), y0 = Math.max(0, y - B), y1 = Math.min(H, y + B + 1);
      const m = (I[y1 * (W + 1) + x1] - I[y0 * (W + 1) + x1] - I[y1 * (W + 1) + x0] + I[y0 * (W + 1) + x0]) / ((x1 - x0) * (y1 - y0)), v = p[y * W + x] - m; q[y * W + x] = v; if (v < 12) { v2 += v * v; vn++ } }
    const th = Math.max(low, 5 * Math.sqrt(v2 / Math.max(1, vn))), seen = new Uint8Array(n), out = [], st = [];
    for (let i = 0; i < n; i++) { if (seen[i] || q[i] < th) continue; st.length = 0; st.push(i); seen[i] = 1; let a = 0, f = 0, sx = 0, sy = 0, x0 = W, x1 = 0, y0 = H, y1 = 0;
      while (st.length) { const j = st.pop(), x = j % W, y = (j - x) / W, v = q[j]; a++; f += v; sx += v * x; sy += v * y; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
        for (const k of [x > 0 && j - 1, x < W - 1 && j + 1, y > 0 && j - W, y < H - 1 && j + W]) if (k !== false && !seen[k] && q[k] >= th) { seen[k] = 1; st.push(k) } }
      const bw = x1 - x0 + 1, bh = y1 - y0 + 1, cx = sx / f, cy = sy / f; if (a < 3 || a > 320 || Math.max(bw, bh) > 2.6 * Math.min(bw, bh) + 2 || a < bw * bh * .35 || x0 < 2 || y0 < 2 || x1 > W - 3 || y1 > H - 3) continue;
      // the camera burns the date and clock into the bottom-right corner; those digits are brighter than the stars and used to fill the seed list
      if (cx > W * 0.70 && cy > H - 50) continue; out.push([cx, cy, f]) }
    return out.sort((a, b) => b[2] - a[2]).slice(0, 60) }

  // stars and planets above the horizon right now, as directions in the ground frame (north, west, up)
  function sky(t, at, mag) {
    const A = window.Astronomy, S = window.ONS_SKY.s, o = new A.Observer(at[0], at[1], 90), d = new Date(t), rot = A.Rotation_EQJ_HOR(d, o).rot, M = [0, 1, 2].map(j => [rot[0][j], rot[1][j], rot[2][j]]), out = [];
    for (let i = 0; i < S.length; i += 3) { const m = S[i + 2] / 10; if (m > mag) continue; const v = mul(M, vec(S[i] / 100, S[i + 1] / 100)); if (v[2] > .05) out.push({ v, m }) }
    const pl = []; for (const n of ['Venus', 'Jupiter', 'Mars', 'Saturn', 'Mercury']) { const e = A.Equator(n, d, o, false, true), v = mul(M, vec(e.ra * 15, e.dec)), m = A.Illumination(n, d).mag; if (v[2] > .03) { pl.push({ n, v, m }); out.push({ v, m }) } }
    const mo = A.Equator('Moon', d, o, false, true); return { M, L: out.sort((a, b) => a.m - b.m), pl, moon: mul(M, vec(mo.ra * 15, mo.dec)) } }

  // a rotation (ground to camera) from two matched pairs
  function triad(g1, g2, c1, c2) { const f = (a, b) => { const x = unit(a), z = unit(cross(a, b)); return [x, cross(z, x), z] }, G = f(g1, g2), C = f(c1, c2); return [0, 1, 2].map(i => [0, 1, 2].map(j => C[0][i] * G[0][j] + C[1][i] * G[1][j] + C[2][i] * G[2][j])) }
  function matches(Q, L, B, tol) { const ct = Math.cos(tol * R), out = [], used = new Set(); for (const s of L) { const v = mul(Q, s.v); if (v[2] > -.5) continue; let b = -1, m = ct; for (let i = 0; i < B.length; i++) { const c = dot(v, B[i].v); if (c > m && !used.has(i)) { m = c; b = i } } if (b >= 0) { used.add(b); out.push([s, B[b]]) } } return out }
  function inView(Q, L, W, H) { return L.filter(s => { const p = toPix(mul(Q, s.v), W); return p && p[0] > 12 && p[1] > 12 && p[0] < W - 12 && p[1] < H - 12 }) }
  // small turns until the matched stars sit on their points
  function refine(Q, P) { for (let it = 0; it < 12; it++) { const w = [0, 0, 0]; for (const [s, b] of P) { const c = cross(mul(Q, s.v), b.v); w[0] += c[0]; w[1] += c[1]; w[2] += c[2] } w.forEach((v, i) => w[i] = v / P.length * 1.4);
      const col = [0, 1, 2].map(j => { const v = [Q[0][j], Q[1][j], Q[2][j]], c = cross(w, v); return [v[0] + c[0], v[1] + c[1], v[2] + c[2]] }), a = unit(col[0]), b = unit(cross(cross(a, col[1]), a)), c = cross(a, b); Q = [0, 1, 2].map(i => [a[i], b[i], c[i]]) } return Q }
  // judge a rotation: how many of the brightest stars that should be in the picture are really there
  function judge(Q, S, B, W, H, tol) { const vis = inView(Q, S.L, W, H).slice(0, 22), m = matches(Q, vis, B, tol); return { n: m.length, of: vis.length, m } }
  const good = j => j.n >= 7 && j.n >= j.of * .5;
  // Haze hides the fainter half (Greg, 2026-12-28: 9 of 22 stars seen, names and Meteor Watch stayed off). With an aim that is already known, 7 stars in the right places
  // cannot be chance. A new aim found with this few stars is only trusted when the next look, 4 minutes or more later, finds the stars there again.
  // Twilight can leave about 8 of 22 (Greg, 2026-12-30). Eight catalogue matches are enough to take a new aim at once; 7 still waits for the second look.
  const some = j => j.n >= 7 && j.n >= j.of * .3;
  const sure = j => some(j) && j.n >= 8;

  function solve(B, S, W, H) {
    const top = B.slice(0, 11), cat = S.L.filter(s => s.m < 2.6).slice(0, 70); let best = null;
    for (let i = 0; i < top.length; i++) for (let j = i + 1; j < top.length; j++) { const sep = Math.acos(Math.min(1, dot(top[i].v, top[j].v))) / R; if (sep < 8) continue;
      for (let a = 0; a < cat.length; a++) for (let b = 0; b < cat.length; b++) { if (a === b || Math.abs(Math.acos(Math.max(-1, Math.min(1, dot(cat[a].v, cat[b].v)))) / R - sep) > .7) continue;
        const Q = triad(cat[a].v, cat[b].v, top[i].v, top[j].v), q = matches(Q, cat, B, .8); if (q.length < 4 || (best && q.length < best.q - 2)) continue;
        let Q2 = refine(Q, q); const J = judge(Q2, S, B, W, H, .7); if (J.n < 6) continue; Q2 = refine(Q2, J.m); const K = judge(Q2, S, B, W, H, .6), sc = K.n - (K.of - K.n) * .5; if (!best || sc > best.sc) best = { sc, q: q.length, Q: Q2, J: K } } }
    return best }

  const key = 'ons_skyaim2', mkey = 'ons_skyaim_maybe', load = () => { try { return JSON.parse(localStorage.getItem(key)) } catch (e) { return null } };
  const loadMaybe = () => { try { return JSON.parse(localStorage.getItem(mkey)) } catch (e) { return null } };
  const saveMaybe = m => { try { localStorage.setItem(mkey, JSON.stringify({ t: m.t, Q: m.Q })) } catch (e) { } };
  const O = window.ONS_OVL = { Q: null, ok: 0, last: null, blobs, toPix, fresh: (t = Date.now()) => !!O.Q && t - O.ok < 20 * 6e4 };
  const face = () => { const z = [-O.Q[2][0], -O.Q[2][1], -O.Q[2][2]]; O.az = (Math.atan2(-z[1], z[0]) / R + 360) % 360; O.alt = Math.asin(z[2]) / R };
  { const s = load(); if (s && s.Q) { O.Q = s.Q; face() } }
  // possible aim, waiting for a second look. Starts with the one worked out from the broadcast of 2026-12-28 (due south, 77 degrees up); harmless once the camera is moved
  let maybe = loadMaybe() || { t: 0, Q: [[-0.00122, 0.99997, 0.00802], [0.97588, -0.00056, 0.21832], [0.21832, 0.00809, -0.97584]] };
  if (maybe && maybe.Q && maybe.t) saveMaybe(maybe);
  // one look at a night picture (about a tenth of a second); every few minutes is plenty
  O.check = function (img, t, at) {
    const W = 1056, H = 594, S = sky(t, at, 4.3); let r;
    // second try with a lower bar for faint stars in a bright, hazy sky
    for (const low of [16, 8]) { r = look(img, t, S, W, H, low); if (r.ok) break }
    return O.last = r };
  function look(img, t, S, W, H, low) {
    const B = blobs(img, W, H, low).map(b => ({ x: b[0], y: b[1], f: b[2], v: toVec(b[0], b[1], W) })); if (B.length < 7) return { stars: B.length, ok: false };
    let J = O.Q && judge(O.Q, S, B, W, H, 1.2), how = 'kept';
    if (J && some(J)) O.Q = refine(O.Q, J.m);
    else if (maybe && t - maybe.t >= 24e4 && some(J = judge(maybe.Q, S, B, W, H, .9))) { O.Q = refine(maybe.Q, J.m); how = 'seen twice' }
    else { const b = solve(B, S, W, H); if (b && (good(b.J) || sure(b.J))) { O.Q = b.Q; J = b.J; how = 'found' } else { if (b && some(b.J) && (!maybe || t - maybe.t >= 24e4)) { maybe = { t, Q: b.Q }; saveMaybe(maybe) } return { stars: B.length, ok: false, n: b ? b.J.n : 0, of: b ? b.J.of : 0 } } }
    O.ok = t; try { localStorage.setItem(key, JSON.stringify({ Q: O.Q, at: t })) } catch (e) { }
    face();
    return { stars: B.length, ok: true, how, n: J.n, of: J.of, az: Math.round(O.az), alt: Math.round(O.alt) } }

  // where a direction (north, west, up) lands in the picture, or null; and which of the places in L ([name, ra, dec], default the constellations) are in it
  O.pix = (v, W, H) => { if (!O.Q) return null; const p = toPix(mul(O.Q, v), W); return p && p[0] > 4 && p[1] > 4 && p[0] < W - 4 && p[1] < H - 4 ? p : null };
  // for the meteor cam extras (fun/mx.js): picture place (1056 wide) to direction, sky place (ra, dec in degrees) to direction, direction to picture place even just outside the frame
  O.vec = (x, y) => { const v = toVec(x, y, 1056), Q = O.Q; return [0, 1, 2].map(j => Q[0][j] * v[0] + Q[1][j] * v[1] + Q[2][j] * v[2]) };
  O.hor = (t, at) => { const S = sky(t, at, -9); return (ra, de) => mul(S.M, vec(ra, de)) };
  O.raw = v => toPix(mul(O.Q, v), 1056);
  O.where = (W, H, t, at, L) => { const S = sky(t, at, 0); return (L || window.ONS_SKY.c).map(([n, ra, de]) => { const p = O.pix(mul(S.M, vec(ra, de)), W, H); return p && { n, x: p[0], y: p[1] } }).filter(Boolean) };

  // lines and names on a canvas the size of the picture. o.names: false = lines only. Returns what is in view, for the panel beside it.
  O.draw = function (g, W, H, t, at, o = {}) {
    const K = window.ONS_SKY, S = sky(t, at, 0), Q = O.Q, T = v => mul(Q, mul(S.M, v)), px = (ra, de) => { const h = mul(S.M, vec(ra, de)); return h[2] < 0 ? null : toPix(mul(Q, h), W) }, inn = (p, m = 0) => p && p[0] > m && p[1] > m && p[0] < W - m && p[1] < H - m, u = W / 1056;
    g.save(); g.lineCap = 'round'; g.strokeStyle = o.names === false ? 'rgba(127,227,208,.42)' : 'rgba(127,227,208,.62)'; g.lineWidth = Math.max(1.6, 2 * u); g.beginPath();
    for (const l of K.l) { let a = null; for (let i = 0; i < l.length; i += 2) { const b = px((l[i] / 100 + 360) % 360, l[i + 1] / 100); if (a && b && (inn(a) || inn(b))) { const d = Math.hypot(b[0] - a[0], b[1] - a[1]), c = 9 * u; if (d > c * 2.4 && d < W * .6) { const x = (b[0] - a[0]) / d * c, y = (b[1] - a[1]) / d * c; g.moveTo(a[0] + x, a[1] + y); g.lineTo(b[0] - x, b[1] - y) } } a = b } }
    g.stroke(); if (o.dots) { g.fillStyle = '#fff'; for (const s of sky(t, at, o.dots).L) { const p = toPix(mul(Q, s.v), W); if (inn(p, 2)) { g.beginPath(); g.arc(p[0], p[1], Math.max(1.3, (5.4 - s.m) * .95) * u, 0, 7); g.fill() } } }
    const see = { con: [], stars: [], pl: [] }; if (o.names === false) { g.restore(); return see }
    const box = (o.keep || []).slice(), size = o.size || 24; g.textBaseline = 'middle'; g.shadowColor = '#000'; g.shadowBlur = 7;
    const label = (n, p, f, c, off, must) => { g.font = f; const w = g.measureText(n).width, h = size * 1.15; for (const [x, y] of off ? [[p[0] + off, p[1]], [p[0] - off - w, p[1]], [p[0] - w / 2, p[1] + h], [p[0] - w / 2, p[1] - h]] : [[p[0] - w / 2, p[1]], [p[0] - w / 2, p[1] + h * 1.3], [p[0] - w / 2, p[1] - h * 1.3]]) {
        if (x < 8 || x + w > W - 8 || y < h / 2 + 4 || y > H - h / 2 - 4 || box.some(b => x < b[0] + b[2] && x + w > b[0] && y - h / 2 < b[1] + b[3] && y + h / 2 > b[1])) continue; box.push([x - 6, y - h / 2, w + 12, h]); g.fillStyle = c; g.fillText(n, x, y); return true } return false };
    const mo = toPix(mul(Q, S.moon), W); if (S.moon[2] > 0 && inn(mo, 4)) { see.pl.push('the Moon'); label('Moon', mo, `700 ${size}px Outfit`, '#fff4c2', 30 * u) }
    for (const p of S.pl) { const q = toPix(mul(Q, p.v), W); if (inn(q, 4)) { see.pl.push(p.n); g.strokeStyle = '#ffd27f'; g.lineWidth = 2; g.beginPath(); g.arc(q[0], q[1], 11 * u, 0, 7); g.stroke(); label(p.n, q, `700 ${size}px Outfit`, '#ffd27f', 18 * u) } }
    // the named stars, brightest first (the catalogue knows their brightness)
    const N = K.n.map(([n, ra, de]) => { let m = 9; for (let i = 0; i < K.s.length; i += 3) if (Math.abs(K.s[i + 1] / 100 - de) < .06 && Math.abs(K.s[i] / 100 - ra) < .1) { m = Math.min(m, K.s[i + 2] / 10) } return { n, m, p: px(ra, de) } }).filter(s => s.m < (o.mag || 2.3) && inn(s.p, 6)).sort((a, b) => a.m - b.m);
    N.slice(0, 7).forEach(s => { if (label(s.n, s.p, `600 ${size}px Outfit`, '#fff', 13 * u)) see.stars.push(s.n) });
    K.c.map(([n, ra, de]) => ({ n, p: px(ra, de) })).filter(c => inn(c.p, 20)).forEach(c => { if (label(c.n.toUpperCase(), c.p, `700 ${Math.round(size * .92)}px Outfit`, 'rgba(127,227,208,.95)', 0)) see.con.push(c.n) });
    g.restore(); return see };
})();
