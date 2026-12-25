/* Our Night Sky comet finder chart. One drawing per comet, no animation.
   Needs stars.js (window.ONS_SKY). Used by live.ournightsky.us/comets/, the 24/7 stream's `comets` screen and comets.ournightsky.us.
   ONS_CHART.draw(canvas, comet, {fov: degrees across, now: Date}) : north is up, east is left, like the real sky.
   ONS_CHART.today(comet, now) -> [date, ra, dec, mag] from the comet's daily path.
   ONS_CHART.load(maxAgeDays) -> Promise of the newest data/comets-now.json (null when missing or too old). */
(function () {
  const R = Math.PI / 180, MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const FEEDS = ['https://raw.githubusercontent.com/NAGOHUSA/ONSLIVE/main/data/comets-now.json', 'https://live.ournightsky.us/data/comets-now.json'];

  function today(c, now) {
    const d = (now || new Date()).toISOString().slice(0, 10), p = c.path || [];
    let i = p.findIndex(r => r[0] >= d);
    if (i < 0) i = p.length - 1;
    return p[i] || [d, c.ra, c.dec, c.mag];
  }

  function sunRaDec(now) {
    const n = now / 864e5 + 2440587.5 - 2451545, g = (357.528 + 0.9856003 * n) * R,
      l = (280.46 + 0.9856474 * n + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * R, e = 23.439 * R;
    return [Math.atan2(Math.cos(e) * Math.sin(l), Math.cos(l)) / R, Math.asin(Math.sin(e) * Math.sin(l)) / R];
  }

  function draw(cv, c, o) {
    o = o || {};
    const SKY = window.ONS_SKY, now = o.now || new Date(), fov = o.fov || 50, dpr = o.dpr || Math.min(2, window.devicePixelRatio || 1);
    const W = o.w || cv.clientWidth || 600, H = o.h || cv.clientHeight || W;
    if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
    const g = cv.getContext('2d'), u = Math.min(W, H) / 600;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    const t = today(c, now), a0 = t[1] * R, d0 = t[2] * R, sc = (Math.min(W, H) / 2) / (2 * Math.tan(fov * R / 4));
    const pr = (ra, de) => {
      const a = ra * R - a0, d = de * R, cc = Math.sin(d0) * Math.sin(d) + Math.cos(d0) * Math.cos(d) * Math.cos(a);
      if (cc < 0.25) return null;
      const k = 2 / (1 + cc);
      return [W / 2 - k * Math.cos(d) * Math.sin(a) * sc, H / 2 - k * (Math.cos(d0) * Math.sin(d) - Math.sin(d0) * Math.cos(d) * Math.cos(a)) * sc];
    };
    const inside = (p, m) => p && p[0] > -m && p[0] < W + m && p[1] > -m && p[1] < H + m;
    const bg = g.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, Math.max(W, H) * .75);
    bg.addColorStop(0, '#0d1a3d'); bg.addColorStop(1, '#040814');
    g.fillStyle = bg; g.fillRect(0, 0, W, H);
    if (!SKY) return;

    // constellation lines
    g.strokeStyle = 'rgba(127,227,208,.30)'; g.lineWidth = 1.3 * u; g.lineJoin = 'round'; g.beginPath();
    for (const L of SKY.l) {
      let prev = null;
      for (let i = 0; i < L.length; i += 2) {
        const p = pr(L[i] / 100, L[i + 1] / 100);
        if (p && prev && (inside(p, 80) || inside(prev, 80))) { g.moveTo(prev[0], prev[1]); g.lineTo(p[0], p[1]); }
        prev = p;
      }
    }
    g.stroke();

    // stars: bigger dot = brighter star
    const S = SKY.s; g.fillStyle = '#fff';
    for (let i = 0; i < S.length; i += 3) {
      const m = S[i + 2] / 10, p = pr(S[i] / 100, S[i + 1] / 100);
      if (!inside(p, 4)) continue;
      const r = Math.max(.55, (6.9 - m) * .62) * u * (fov > 70 ? .8 : 1);
      g.globalAlpha = m > 5 ? .55 : m > 4 ? .8 : 1;
      g.beginPath(); g.arc(p[0], p[1], r, 0, 7); g.fill();
    }
    g.globalAlpha = 1;

    // names
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = `800 ${Math.round((13 * u + 3) * (o.text || 1))}px Outfit,system-ui,sans-serif`; g.fillStyle = 'rgba(127,227,208,.62)';
    for (const [n, ra, de] of SKY.c) { const p = pr(ra, de), w = p ? g.measureText(n.toUpperCase()).width / 2 + 6 : 0; if (inside(p, -30 * u) && p[0] - w > 0 && p[0] + w < W) g.fillText(n.toUpperCase(), p[0], p[1]); }
    g.font = `600 ${Math.round((11 * u + 3) * (o.text || 1))}px Outfit,system-ui,sans-serif`; g.fillStyle = 'rgba(238,243,251,.85)'; g.textAlign = 'left';
    for (const [n, ra, de] of SKY.n) { const p = pr(ra, de); if (inside(p, -24 * u) && p[0] + 9 * u + g.measureText(n).width + 4 < W) g.fillText(n, p[0] + 9 * u, p[1] - 8 * u); }

    // where it is heading: a gold dotted path with a date every week
    const P = (c.path || []).filter(r => r[0] >= t[0]).map(r => [r[0], pr(r[1], r[2])]).filter(r => r[1]);
    if (P.length > 2) {
      g.strokeStyle = 'rgba(255,210,127,.9)'; g.lineWidth = 2 * u; g.setLineDash([2 * u, 6 * u]); g.lineCap = 'round'; g.beginPath();
      P.forEach((r, i) => i ? g.lineTo(r[1][0], r[1][1]) : g.moveTo(r[1][0], r[1][1])); g.stroke(); g.setLineDash([]);
      g.font = `800 ${Math.round((12 * u + 3) * (o.text || 1))}px Outfit,system-ui,sans-serif`; g.fillStyle = '#ffd27f'; g.textAlign = 'left';
      const end = P[P.length - 1][1], far = Math.hypot(end[0] - W / 2, end[1] - H / 2);
      P.forEach((r, i) => {
        if (!i || i % 7 || !inside(r[1], -20 * u) || Math.hypot(r[1][0] - W / 2, r[1][1] - H / 2) < 34 * u) return;
        g.beginPath(); g.arc(r[1][0], r[1][1], 3.4 * u, 0, 7); g.fill();
        const d = new Date(r[0] + 'T00:00:00Z');
        if (far > 60 * u) g.fillText(MON[d.getUTCMonth()] + ' ' + d.getUTCDate(), r[1][0] + 8 * u, r[1][1] + 13 * u);
      });
    }

    // the comet: a fuzzy head, and a short tail pointing away from the Sun
    const s = sunRaDec(+now), da = s[0] * R - a0, ds = s[1] * R,
      pa = Math.atan2(Math.sin(da) * Math.cos(ds), Math.cos(d0) * Math.sin(ds) - Math.sin(d0) * Math.cos(ds) * Math.cos(da)) + Math.PI,
      tx = -Math.sin(pa), ty = -Math.cos(pa), cx = W / 2, cy = H / 2, tl = 46 * u;
    const tg = g.createLinearGradient(cx, cy, cx + tx * tl, cy + ty * tl);
    tg.addColorStop(0, 'rgba(160,240,225,.75)'); tg.addColorStop(1, 'rgba(160,240,225,0)');
    g.fillStyle = tg; g.beginPath(); g.moveTo(cx - ty * 5 * u, cy + tx * 5 * u); g.lineTo(cx + tx * tl - ty * 15 * u, cy + ty * tl + tx * 15 * u);
    g.lineTo(cx + tx * tl + ty * 15 * u, cy + ty * tl - tx * 15 * u); g.lineTo(cx + ty * 5 * u, cy - tx * 5 * u); g.closePath(); g.fill();
    const hg = g.createRadialGradient(cx, cy, 0, cx, cy, 15 * u);
    hg.addColorStop(0, '#fff'); hg.addColorStop(.3, 'rgba(160,240,225,.95)'); hg.addColorStop(1, 'rgba(160,240,225,0)');
    g.fillStyle = hg; g.beginPath(); g.arc(cx, cy, 15 * u, 0, 7); g.fill();
    g.strokeStyle = '#ffd27f'; g.lineWidth = 2.2 * u; g.beginPath(); g.arc(cx, cy, 26 * u, 0, 7); g.stroke();
    if (o.label !== false) {
      g.font = `800 ${Math.round((15 * u + 3) * (o.text || 1))}px Outfit,system-ui,sans-serif`; g.textAlign = 'center';
      const txt = o.label || 'Comet is here', y = cy - 42 * u, w = g.measureText(txt).width + 18 * u;
      g.fillStyle = 'rgba(4,8,20,.78)'; g.beginPath(); g.roundRect ? g.roundRect(cx - w / 2, y - 13 * u - 2, w, 26 * u + 4, 8 * u) : g.rect(cx - w / 2, y - 13 * u - 2, w, 26 * u + 4); g.fill();
      g.fillStyle = '#ffd27f'; g.fillText(txt, cx, y);
    }

    // compass and scale
    g.font = `800 ${Math.round((12 * u + 3) * (o.text || 1))}px Outfit,system-ui,sans-serif`; g.fillStyle = 'rgba(238,243,251,.8)'; g.textAlign = 'center';
    g.fillText('NORTH', W / 2, 14 * u + 4); g.textAlign = 'left'; g.fillText('EAST', 10 * u, H / 2); g.textAlign = 'right'; g.fillText('WEST', W - 10 * u, H / 2);
    if (o.scale !== false) {
      const ten = 2 * Math.tan(10 * R / 2) * sc, x = 14 * u, y = H - 18 * u;
      g.strokeStyle = 'rgba(238,243,251,.8)'; g.lineWidth = 2 * u; g.beginPath(); g.moveTo(x, y - 5 * u); g.lineTo(x, y); g.lineTo(x + ten, y); g.lineTo(x + ten, y - 5 * u); g.stroke();
      g.textAlign = 'left'; g.fillText('one fist at arm\u2019s length', x + ten + 8 * u, y - 2 * u);
    }
  }

  async function load(maxAgeDays) {
    const got = await Promise.allSettled(FEEDS.concat(window.ONS_COMETS_LOCAL || []).map(u => fetch(u + '?t=' + Math.floor(Date.now() / 6e5), { cache: 'no-store' }).then(r => r.ok ? r.json() : null)));
    let best = null;
    for (const r of got) if (r.status === 'fulfilled' && r.value && r.value.comets && (!best || r.value.updated > best.updated)) best = r.value;
    if (best && Date.now() - Date.parse(best.updated) > (maxAgeDays || 4) * 864e5) return null;
    return best;
  }

  window.ONS_CHART = { draw, today, load };
})();
