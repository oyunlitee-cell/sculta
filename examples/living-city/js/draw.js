// Çizim: hareketli her şey vektör olarak, çizimin izometrik açısıyla çizilir.
(() => {
  const W = window.World, S = window.Sim, C = window.CITY, K = W.K, INK = '#161a28';
  const D = window.Draw = {};
  let g, city, scale; // aktif tuval, zemin resmi, resim pikseli / dünya birimi
  D.use = (ctx, img) => { g = ctx; city = img; scale = img.width / C.w; };

  const shades = new Map();
  function shade(hex, f) { // f<1 koyulaştırır, >1 açar
    const k = hex + f; let v = shades.get(k); if (v) return v;
    const n = parseInt(hex.slice(1), 16), c = [n >> 16, n >> 8 & 255, n & 255].map(x => Math.round(f <= 1 ? x * f : x + (255 - x) * (f - 1)));
    v = `rgb(${c})`; shades.set(k, v); return v;
  }
  // Taban çokgeninden yükselen dilim. lo/hi: [boyuna, enine] noktaları, a: yön
  function prism(x, y, a, lo, z0, z1, color, hi = lo, top = color, lw = 0.55) {
    const c = Math.cos(a), s = Math.sin(a), n = lo.length, A = [], B = [];
    for (let i = 0; i < n; i++) {
      A.push([x + lo[i][0] * c - lo[i][1] * s, y + (lo[i][0] * s + lo[i][1] * c) * K - z0]);
      B.push([x + hi[i][0] * c - hi[i][1] * s, y + (hi[i][0] * s + hi[i][1] * c) * K - z1]);
    }
    g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = 'round';
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n, ex = lo[j][0] - lo[i][0], ey = lo[j][1] - lo[i][1]; // dışa normal (ey,-ex)
      const nx = ey * c + ex * s, ny = ey * s - ex * c, L = Math.hypot(nx, ny) || 1;
      if (ny / L < 0.04) continue;
      g.fillStyle = shade(color, Math.round((0.82 - 0.17 * nx / L) * 20) / 20);
      g.beginPath(); g.moveTo(...A[i]); g.lineTo(...A[j]); g.lineTo(...B[j]); g.lineTo(...B[i]); g.closePath(); g.fill(); g.stroke();
    }
    g.fillStyle = shade(top, 1.08); g.beginPath(); B.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.fill(); g.stroke();
  }
  const rect = (a, b, w) => [[a, -w], [b, -w], [b, w], [a, w]];
  const loc = (x, y, a, l, w, z) => [x + l * Math.cos(a) - w * Math.sin(a), y + (l * Math.sin(a) + w * Math.cos(a)) * K - z];
  D.loc = loc;
  function wheels(x, y, a, ls, w, r) {
    const side = Math.cos(a) > 0 ? 1 : -1; // izleyiciye bakan yan
    for (const l of ls) for (const sd of [side]) {
      g.beginPath(); for (let i = 0; i <= 12; i++) { const t = i / 12 * 6.283; g.lineTo(...loc(x, y, a, l + Math.cos(t) * r, sd * (w + 0.2), r + Math.sin(t) * r)); }
      g.fillStyle = '#1b1e29'; g.fill();
      g.beginPath(); for (let i = 0; i <= 8; i++) { const t = i / 8 * 6.283; g.lineTo(...loc(x, y, a, l + Math.cos(t) * r * 0.42, sd * (w + 0.3), r + Math.sin(t) * r * 0.42)); }
      g.fillStyle = '#b9c0cc'; g.fill();
    }
  }
  function stripe(x, y, a, l0, l1, w, z0, z1, color) {
    const sd = Math.cos(a) > 0 ? 1 : -1; g.fillStyle = color; g.beginPath();
    for (const [l, z] of [[l0, z0], [l1, z0], [l1, z1], [l0, z1]]) g.lineTo(...loc(x, y, a, l, sd * (w + 0.1), z)); g.fill();
  }
  function shadow(x, y, a, l, w) { g.fillStyle = 'rgba(14,18,40,.3)'; g.beginPath(); [[-l, -w], [l, -w], [l, w], [-l, w]].forEach(p => { const q = loc(x + 1.5, y + 1.2, a, ...p, 0); g.lineTo(...q); }); g.fill(); }

  const GLASS = '#5c86ac';
  D.vehicle = (c, time) => {
    const { x, y, a, type, color } = c, w = type === 'bus' || type === 'truck' || type === 'fire' ? 8 : type === 'van' || type === 'ambulance' ? 7.4 : 6.8;
    const L = S.KIND[type].L / 2; g.globalAlpha = c.alpha ?? 1; shadow(x, y, a, L, w);
    if (type === 'bus') {
      prism(x, y, a, rect(-L, L, w), 2, 7, color); prism(x, y, a, rect(-L, L, w), 7, 12.5, GLASS); prism(x, y, a, rect(-L, L, w), 12.5, 15, color, rect(-L + 0.8, L - 0.8, w - 0.8), '#f6f1e6');
      for (let i = -3; i <= 3; i++) stripe(x, y, a, i * 7.4 - 0.5, i * 7.4 + 0.5, w, 7, 12.5, INK);
      if (c.doors) { const s = Math.cos(a) > 0; if (s) stripe(x, y, a, L - 11, L - 5, w, 3, 12, '#ffe39a'); }
      wheels(x, y, a, [-L + 9, L - 10], w, 3.1);
    } else if (type === 'truck' || type === 'fire') {
      const cab = () => { prism(x, y, a, rect(L - 13, L, w - 0.4), 2, 8, color); prism(x, y, a, rect(L - 13, L, w - 0.4), 8, 13.5, GLASS, rect(L - 13, L - 2, w - 1), color); };
      const box = () => type === 'fire' ? (prism(x, y, a, rect(-L, L - 14, w), 2, 13, color), stripe(x, y, a, -L + 1, L - 15, w, 6, 8, '#fff6df'), prism(x, y, a, rect(-L + 2, L - 8, 1.8), 14.5, 16, '#d8dde6')) : prism(x, y, a, rect(-L, L - 14, w), 3, 17, '#efe9dc', undefined, '#f8f4ea');
      if (Math.sin(a) > 0) { box(); cab(); } else { cab(); box(); }
      wheels(x, y, a, [-L + 6, -L + 14, L - 7], w, 3.2);
    } else if (type === 'van' || type === 'ambulance') {
      prism(x, y, a, rect(-L, L, w), 2, 7.5, color); prism(x, y, a, rect(-L, L - 5, w), 7.5, 14, color, rect(-L, L - 8, w - 0.8));
      stripe(x, y, a, L - 13, L - 7, w - 0.4, 8, 12, GLASS);
      if (type === 'ambulance') { stripe(x, y, a, -L + 1, L - 1, w, 5, 7, '#e23b35'); stripe(x, y, a, -9, -7, w, 8, 13, '#e23b35'); stripe(x, y, a, -10.5, -5.5, w, 9.6, 11.4, '#e23b35'); }
      wheels(x, y, a, [-L + 7, L - 7], w, 2.9);
    } else {
      const up = type === 'suv' ? 1 : 0, r = type === 'hatch' ? -L + 1 : -L + 5;
      prism(x, y, a, [[-L, -w], [L - 1.5, -w], [L, -w + 2], [L, w - 2], [L - 1.5, w], [-L, w]], 1.8, 6.6 + up, color);
      prism(x, y, a, rect(r, L - 8, w - 0.6), 6.6 + up, 11 + up * 1.4, GLASS, rect(r + 2, L - 12, w - 1.8), color);
      if (type === 'police') { stripe(x, y, a, -L + 1, L - 2, w, 3.4, 5.4, '#2456b8'); }
      if (type === 'taxi') { stripe(x, y, a, -8, 6, w, 4, 5.2, INK); prism(x, y, a, rect(-3, 0, 3), 11.2, 13.2, '#fff3c4', undefined, '#fff3c4', 0.4); }
      wheels(x, y, a, [-L + 6.5, L - 7], w, 2.7);
    }
    // farlar ve stoplar
    if (Math.sin(a) > -0.15) for (const s of [-1, 1]) { g.fillStyle = '#fff4c2'; const q = loc(x, y, a, L, s * (w - 2.6), 4.8); g.beginPath(); g.arc(q[0], q[1], 0.95, 0, 7); g.fill(); }
    if (Math.sin(a) < 0.15) for (const s of [-1, 1]) { g.fillStyle = c.brake ? '#ff4634' : '#a32a28'; const q = loc(x, y, a, -L, s * (w - 2.2), 5); g.beginPath(); g.arc(q[0], q[1], 0.95, 0, 7); g.fill(); }
    if (['police', 'ambulance', 'fire'].includes(type)) {
      const h = type === 'police' ? 12 : type === 'fire' ? 14.5 : 15, on = c.siren || type === 'police', f = on && Math.sin(time * 14) > 0, l0 = type === 'fire' ? L - 9 : 0;
      for (const s of [-1, 1]) { const q = loc(x, y, a, l0, s * 3, h); g.fillStyle = on ? ((s > 0) === f ? '#ff4a3d' : '#3f7bff') : '#7d3a3a'; g.beginPath(); g.arc(q[0], q[1], 1.5, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = 0.4; g.stroke(); }
    }
    g.globalAlpha = 1;
  };
  D.crate = (x, y, a, z, color, l = 12, w = 6, h = 9) => { prism(x, y, a, rect(-l, l, w), z, z + h, color); for (const i of [-0.5, 0, 0.5]) stripe(x, y, a, l * i - 0.4, l * i + 0.4, w, z + 1, z + h - 1, 'rgba(20,20,40,.35)'); };
  D.lift = l => { const [x, y] = [l.p[0], l.p[1] * K]; shadow(x, y, l.a, 11, 6); prism(x, y, l.a, rect(-10, 9, 6), 2, 7, '#f0b429'); prism(x, y, l.a, rect(-7, 2, 5), 7, 14, GLASS, undefined, '#f0b429'); wheels(x, y, l.a, [-6, 6], 6, 2.8); if (l.box) D.crate(x, y, l.a + 1.57, 14.5, l.box, 11, 6, 8); };

  // ---- insanlar
  D.person = (p, time) => {
    const x = p.p[0], y = p.p[1] * K, z = p.size, mv = p.moving, sw = mv ? Math.sin(p.step) : 0, dir = (p.dx || 1) < 0 ? -1 : 1, bob = mv ? Math.abs(Math.cos(p.step)) * 0.5 : Math.sin(time * 2 + p.step) * 0.12;
    g.save(); g.translate(x, y); g.fillStyle = 'rgba(14,18,40,.3)'; g.beginPath(); g.ellipse(0.4, 0.2, 2.7 * z, 1.25 * z, 0, 0, 7); g.fill();
    g.scale(z * dir, z); g.lineCap = 'round';
    const leg = (o) => { g.beginPath(); g.moveTo(o * 0.7, -4); g.lineTo(o * 0.7 + sw * o * 1.7, -0.4 - Math.max(0, sw * o) * 0.7); g.stroke(); };
    g.strokeStyle = INK; g.lineWidth = 2.1; leg(-1); leg(1); g.strokeStyle = p.pants; g.lineWidth = 1.4; leg(-1); leg(1);
    g.translate(0, -bob);
    g.fillStyle = INK; g.beginPath(); g.roundRect(-2.1, -8.4, 4.2, 5.2, 1.4); g.fill();
    g.fillStyle = p.shirt; g.beginPath(); g.roundRect(-1.7, -8, 3.4, 4.4, 1.1); g.fill();
    g.strokeStyle = p.skin; g.lineWidth = 1; g.beginPath(); g.moveTo(0.4, -7); g.lineTo(0.6 - sw * 1.6, -4.4); g.stroke();
    g.fillStyle = INK; g.beginPath(); g.arc(0, -10, 2.35, 0, 7); g.fill();
    g.fillStyle = p.skin; g.beginPath(); g.arc(0, -9.9, 1.95, 0, 7); g.fill();
    g.fillStyle = p.hair; g.beginPath(); if (p.g === 'f') { g.arc(-0.3, -10.3, 2.05, Math.PI * 0.72, Math.PI * 1.95); g.lineTo(-1.2, -7.6); } else g.arc(-0.1, -10.5, 1.95, Math.PI * 0.95, Math.PI * 1.98); g.fill();
    if (p.where && p.where.fish && p.state === 'spot' && !mv) { g.strokeStyle = '#6b4526'; g.lineWidth = 0.5; g.beginPath(); g.moveTo(1, -6); g.lineTo(8, -12); g.stroke(); g.strokeStyle = 'rgba(255,255,255,.7)'; g.lineWidth = 0.25; g.beginPath(); g.moveTo(8, -12); g.lineTo(11, 9); g.stroke(); }
    if (S.rain > 0.5) { g.fillStyle = INK; g.beginPath(); g.arc(0.6, -13, 5, Math.PI, 0); g.fill(); g.fillStyle = p.shirt; g.beginPath(); g.arc(0.6, -13.2, 4.5, Math.PI, 0); g.fill(); g.strokeStyle = INK; g.lineWidth = 0.4; g.beginPath(); g.moveTo(0.6, -13); g.lineTo(0.8, -6); g.stroke(); }
    g.restore();
    if (p.dog && mv) { const s = Math.sin(p.step * 1.4), X = x + dir * 7, Y = y + 1.4; g.fillStyle = '#7a4d2b'; g.strokeStyle = INK; g.lineWidth = 0.4; g.beginPath(); g.ellipse(X, Y - 2.2, 2.3, 1.1, 0, 0, 7); g.fill(); g.stroke(); g.beginPath(); g.arc(X + dir * 2.3, Y - 3.4, 1.2, 0, 7); g.fill(); g.stroke(); g.beginPath(); for (const o of [-1.4, 1.4]) { g.moveTo(X + o, Y - 1.4); g.lineTo(X + o + s * o * 0.5, Y); } g.moveTo(x + dir * 1.5, y - 5); g.lineTo(X + dir, Y - 3); g.stroke(); }
  };
  D.bubble = (p) => {
    const x = p.p[0], y = p.p[1] * K - 15; g.font = '600 5px "Baloo 2"'; const w = g.measureText(p.say.m).width + 5;
    g.globalAlpha = Math.min(1, p.say.t * 3); g.fillStyle = '#fffaf0'; g.strokeStyle = INK; g.lineWidth = 0.5; g.beginPath(); g.roundRect(x - w / 2, y - 7.5, w, 7.2, 2.4); g.fill(); g.stroke();
    g.beginPath(); g.moveTo(x - 1.2, y - 0.6); g.lineTo(x, y + 1.4); g.lineTo(x + 1.2, y - 0.6); g.fill(); g.fillStyle = INK; g.textAlign = 'center'; g.fillText(p.say.m, x, y - 2.2); g.globalAlpha = 1;
  };

  // ---- tren
  D.wagon = (T, i) => {
    const s = T.s - T.dir * (i + 0.5) * T.LEN; if (s < -30 || s > W.at(S.rail, 1e9).p.s + 1e9) return;
    if (s < 0 || s > S.rail.L) return;
    const q = W.at(S.rail, s), x = q.p[0], y = q.p[1] * K, a = q.a + (T.dir < 0 ? Math.PI : 0), L = T.LEN / 2 - 2, w = 7.4;
    if (x > 815) return;
    shadow(x, y, a, L, w + 1);
    if (T.freight && i) { prism(x, y, a, rect(-L, L, w), 1.5, 4, '#3a3f50'); if (i % 3 === 2) { prism(x, y, a, rect(-L + 1, L - 1, w - 0.5), 4, 10, '#6d4b33'); prism(x, y, a, rect(-L + 4, L - 4, w - 3), 10, 12.5, '#2a2a30'); } else D.crate(x, y, a, 4, T.colors[i], L - 1, w - 0.5, 11); }
    else if (T.freight) { prism(x, y, a, rect(-L, L, w), 2, 7, '#c23a30'); if (Math.sin(a) > 0) { prism(x, y, a, rect(-L, L - 14, w - 1.4), 7, 13, '#c23a30'); prism(x, y, a, rect(L - 14, L - 3, w), 7, 16, GLASS, undefined, '#e8b53a'); } else { prism(x, y, a, rect(L - 14, L - 3, w), 7, 16, GLASS, undefined, '#e8b53a'); prism(x, y, a, rect(-L, L - 14, w - 1.4), 7, 13, '#c23a30'); } }
    else { const n = i ? rect(-L, L, w) : [[-L, -w], [L - 6, -w], [L, -w + 4], [L, w - 4], [L - 6, w], [-L, w]]; prism(x, y, a, n, 2, 7, '#f3efe4'); prism(x, y, a, n, 7, 12, GLASS); prism(x, y, a, n, 12, 14.5, '#2f7fd0'); stripe(x, y, a, -L, L - (i ? 0 : 6), w, 3.5, 5.2, '#e8473f'); for (let k = -2; k <= 2; k++) stripe(x, y, a, k * 8 - 0.8, k * 8 + 0.8, w, 7, 12, '#f3efe4'); }
    wheels(x, y, a, [-L + 5, -L + 11, L - 11, L - 5], w, 2);
  };
  D.gateSigns = time => {
    for (const [x, y] of [[329, 292], [366, 318]]) {
      g.strokeStyle = INK; g.lineWidth = 1.8; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y - 14); g.stroke(); g.strokeStyle = '#f4f1ea'; g.lineWidth = 1; g.stroke();
      const f = S.gate && Math.sin(time * 9) > 0; g.lineWidth = 0.5; g.strokeStyle = INK;
      for (const s of [-1, 1]) { g.fillStyle = S.gate && (s > 0) === f ? '#ff3b2f' : '#5a2222'; g.beginPath(); g.arc(x + s * 2.4, y - 14, 1.7, 0, 7); g.fill(); g.stroke(); }
      D.arm = (D.arm ?? 0) + ((S.gate ? 1 : 0) - (D.arm ?? 0)) * 0.03; const t = (1 - D.arm) * 1.35, s = x < 345 ? 1 : -1;
      const ex = x + s * 17 * Math.cos(t) * 0.9, ey = y - 6 - 17 * Math.sin(t) - s * 0 + (x < 345 ? -4 : 4) * Math.cos(t) * -1.4;
      g.strokeStyle = INK; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y - 6); g.lineTo(ex, ey); g.stroke(); g.strokeStyle = '#fff'; g.lineWidth = 1.2; g.stroke(); g.setLineDash([3, 3]); g.strokeStyle = '#e23b35'; g.stroke(); g.setLineDash([]);
    }
  };

  // ---- deniz
  D.boat = (b, time) => {
    const x = b.p[0], y = b.p[1] * K + Math.sin(time * 1.6 + x_(b)) * 0.8, a = b.a, big = b.type === 'fisher';
    g.fillStyle = 'rgba(0,40,90,.35)'; g.beginPath(); g.ellipse(x + 2, y + 2, 15, 6, 0, 0, 7); g.fill();
    const hull = [[-11, -4.5], [5, -5], [14, 0], [5, 5], [-11, 4.5]], hi = hull.map(p => [p[0] * 1.1, p[1] * 1.15]);
    prism(x, y, a, hull, 0, 5, b.type === 'sail' ? '#f4f1ea' : b.color, hi, '#c98f55');
    if (b.type === 'sail') {
      const m = loc(x, y, a, 1, 0, 5), t = [m[0], m[1] - 30], bk = loc(x, y, a, -11, 0, 8), fr = loc(x, y, a, 13, 0, 7);
      g.lineWidth = 0.6; g.strokeStyle = INK; g.fillStyle = '#fffaf0'; g.beginPath(); g.moveTo(...t); g.quadraticCurveTo((t[0] + bk[0]) / 2 + 3, (t[1] + bk[1]) / 2 + 3, ...bk); g.lineTo(m[0], m[1] - 3); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = b.color; g.beginPath(); g.moveTo(t[0], t[1] + 4); g.lineTo(...fr); g.lineTo(m[0], m[1] - 3); g.closePath(); g.fill(); g.stroke(); g.lineWidth = 1; g.beginPath(); g.moveTo(...m); g.lineTo(...t); g.stroke();
    } else if (big) { prism(x, y, a, rect(-7, 1, 3.4), 5, 12, '#f4f1ea', undefined, '#d8453a'); const m = loc(x, y, a, 4, 0, 5); g.strokeStyle = INK; g.lineWidth = 0.8; g.beginPath(); g.moveTo(...m); g.lineTo(m[0], m[1] - 17); g.lineTo(...loc(x, y, a, 13, 0, 9)); g.stroke(); }
    else prism(x, y, a, rect(-3, 4, 3.4), 5, 8, GLASS);
  };
  const x_ = b => b.v;
  D.ship = (s, time) => {
    const x = s.p[0], y = s.p[1] * K + Math.sin(time) * 0.6, a = s.a;
    g.fillStyle = 'rgba(0,36,84,.4)'; g.beginPath(); [[-74, -20], [60, -20], [88, 0], [60, 24], [-74, 24]].forEach(p => g.lineTo(...loc(x, y + 4, a, ...p, 0))); g.fill();
    const h = [[-68, -17], [44, -18], [76, 0], [44, 18], [-68, 17]], up = h.map(p => [p[0] * 1.04, p[1] * 1.05]);
    prism(x, y, a, h, -1, 5, '#a8332c', h, '#a8332c', 0.7); prism(x, y, a, h, 5, 17, '#27304a', up, '#8b93a3', 0.7);
    const parts = []; s.boxes.forEach((c, i) => { if (i < s.load) parts.push([(i % 4) * 25 - 34, i < 4 ? 0 : 0, i < 4 ? 17 : 26, c]); });
    const bridge = [-57, 0, 17, null], all = [...parts, bridge].sort((p, q) => (p[0] - q[0]) * Math.sin(a) || p[2] - q[2]);
    all.sort((p, q) => p[0] === q[0] ? p[2] - q[2] : (p[0] - q[0]) * Math.sin(a));
    for (const [l, w, z, c] of all) if (c) { const q = loc(x, y, a, l, w, 0); D.crate(q[0], q[1], a, z, c, 11.5, 12, 9); } else { const q = loc(x, y, a, l, w, 0); prism(...q, a, rect(-8, 8, 14), z, z + 14, '#f4f1ea'); prism(...q, a, rect(-7, 7, 15), z + 14, z + 20, GLASS, undefined, '#f4f1ea'); prism(q[0], q[1], a, rect(-5, 0, 4), z + 20, z + 29, '#e2792d'); }
  };
  D.sea = (time) => {
    g.save(); g.beginPath(); g.moveTo(720, 1075); for (const [x, y] of C.quay) g.lineTo(x, y + 3); g.lineTo(1463, 1075); g.closePath(); g.clip(); g.lineCap = 'round';
    for (let i = 0; i < 120; i++) { // kıpırdayan ışıltılar
      const r = i * 97.13, x = 760 + (r * 7.3 + time * (3 + i % 4)) % 720, y = 740 + (r * 3.7) % 340, a = Math.sin(time * 1.3 + i * 2.1); if (a < 0.1) continue;
      g.strokeStyle = `rgba(150,215,255,${a * 0.38})`; g.lineWidth = 1.1; g.beginPath(); const l = 5 + i % 7; g.moveTo(x - l, y + l * 0.45); g.quadraticCurveTo(x, y - 1.4, x + l, y - l * 0.45); g.stroke();
    }
    for (let k = 0; k < 3; k++) { // kıyıya vuran köpük
      const f = (time * 0.16 + k / 3) % 1; g.strokeStyle = `rgba(225,246,255,${Math.sin(f * Math.PI) * 0.5})`; g.lineWidth = 1.3; g.beginPath();
      for (let x = 760, on = false; x <= 1463; x += 9) { if (x > 1122 && x < 1200) { on = false; continue; } const y = S.quayY(x) + 27 - f * 23 + Math.sin(x * 0.07 + time + k * 2) * 1.6; on ? g.lineTo(x, y) : g.moveTo(x, y); on = true; } // iskelenin altından geçme
      g.stroke();
    }
    g.restore();
  };
  D.pool = (time, day) => {
    const P = C.pool; g.save(); g.beginPath(); P.forEach(p => g.lineTo(...p)); g.clip(); g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 0.7;
    for (let i = 0; i < 9; i++) { const t = (i / 9 + time * 0.02) % 1, x = 960 + t * 60, y = 921 - t * 20 + Math.sin(time * 1.5 + i) * 1.5; g.beginPath(); g.moveTo(x - 4, y); g.quadraticCurveTo(x, y - 2, x + 4, y); g.stroke(); } g.restore();
    if (day) for (let i = 0; i < 3; i++) { const t = 0.5 + 0.5 * Math.sin(time * (0.22 + i * 0.05) + i * 2), x = 968 + t * 40 + i * 2, y = 923 - t * 19 + i * 3 - 2; g.fillStyle = 'rgba(255,255,255,.6)'; g.beginPath(); g.ellipse(x, y + 0.6, 3.4, 1.3, 0, 0, 7); g.fill(); g.fillStyle = INK; g.beginPath(); g.arc(x, y - 0.8, 1.9, 0, 7); g.fill(); g.fillStyle = ['#f6cda6', '#d39c6b', '#eab98a'][i]; g.beginPath(); g.arc(x, y - 0.8, 1.5, 0, 7); g.fill(); g.fillStyle = ['#e8473f', '#4a2f1f', '#f3b52c'][i]; g.beginPath(); g.arc(x, y - 1.1, 1.5, Math.PI, 0); g.fill(); }
  };

  // ---- hipodrom
  D.horse = (h, race) => {
    const q = S.trackAt(h.s, h.r), x = q.p[0], y = q.p[1] * K, a = q.a, k = Math.sin(h.gait), up = Math.abs(k) * (h.v > 40 ? 1.6 : 0.5), P = (l, z, w = 0) => loc(x, y, a, l, w, z);
    shadow(x, y, a, 8, 2.4); g.lineCap = 'round';
    const legs = (c, w) => { g.strokeStyle = c; g.lineWidth = w; for (const [l, ph] of [[-5, 0], [-4, 1.4], [4, 2.6], [5, 0.9]]) { const s = Math.sin(h.gait + ph) * (h.v > 40 ? 4.5 : 2); g.beginPath(); g.moveTo(...P(l, 6 + up)); g.lineTo(...P(l + s, Math.max(0, Math.cos(h.gait + ph)) * 1.8)); g.stroke(); } };
    legs(INK, 2); legs(h.color, 1.2);
    const line = (A, B, w, c) => { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(...A); g.lineTo(...B); g.stroke(); };
    const A = P(-5.5, 7.6 + up), B = P(5.5, 7.8 + up), N = P(9.5, 12.5 + up + k * 0.6), H = P(13, 11.3 + up + k * 0.6);
    line(A, P(-10, 7 + up), 1.4, INK);
    for (const [e, c] of [[1.1, INK], [0, h.color]]) { line(A, B, 5 + e, c); line(B, N, 3 + e, c); line(N, H, 2.3 + e, c); }
    line(P(6, 11 + up), P(9, 14 + up), 1, INK);
    if (race) { const m = P(0, 11 + up), t = P(1.6, 13.6 + up); line(m, t, 4.6, INK); line(m, t, 3.5, h.silk); g.fillStyle = INK; g.beginPath(); g.arc(t[0], t[1] - 3, 2.4, 0, 7); g.fill(); g.fillStyle = h.silk; g.beginPath(); g.arc(t[0], t[1] - 3.1, 1.9, 0, 7); g.fill(); }
  };

  // ---- stadyum
  const seats = []; { const q = [[[1024, 551], [1118, 503], [1119, 519], [1037, 562]], [[1129, 503], [1194, 536], [1182, 545], [1130, 519]]]; for (const [A, B, Cc, Dd] of q) for (let r = 0; r < 5; r++) for (let i = 0; i < 26; i++) { const u = (i + (r % 2) * 0.5) / 26.5, v = (r + 0.5) / 5, t = W.lerp(A, B, u), b = W.lerp(Dd, Cc, u), p = W.lerp(t, b, v); seats.push([...p, ['#f4f1ea', '#e8473f', '#f3b52c', '#59b6ff', '#f6cda6', '#d9d9e2'][(i * 7 + r * 3) % 6], (i * 13 + r * 29) % 100]); } }
  D.stadium = time => {
    const M = S.match, at = S.pitchAt;
    g.save(); g.beginPath(); [[1123, 527], [1176, 552], [1089, 594], [1042, 569]].forEach(p => g.lineTo(...p)); g.closePath(); g.clip();
    for (let i = 0; i < 12; i++) { g.fillStyle = i % 2 ? '#3f9a2c' : '#4aa934'; g.beginPath(); for (const [a, b] of [[i / 12, 0], [(i + 1) / 12, 0], [(i + 1) / 12, 1], [i / 12, 1]]) g.lineTo(...at(a, b)); g.fill(); }
    g.strokeStyle = 'rgba(255,255,255,.85)'; g.lineWidth = 0.8;
    const L = p => { g.beginPath(); p.forEach(q => g.lineTo(...at(...q))); g.stroke(); };
    L([[0.03, 0.04], [0.97, 0.04], [0.97, 0.96], [0.03, 0.96], [0.03, 0.04]]); L([[0.5, 0.04], [0.5, 0.96]]); L([[0.03, 0.25], [0.17, 0.25], [0.17, 0.75], [0.03, 0.75]]); L([[0.97, 0.25], [0.83, 0.25], [0.83, 0.75], [0.97, 0.75]]);
    L(Array.from({ length: 21 }, (_, i) => [0.5 + 0.1 * Math.cos(i / 20 * 6.283), 0.5 + 0.17 * Math.sin(i / 20 * 6.283)])); g.restore();
    for (const s of [0.03, 0.97]) { const a = at(s, 0.41), b = at(s, 0.59); g.strokeStyle = '#fff'; g.lineWidth = 0.9; g.beginPath(); g.moveTo(...a); g.lineTo(a[0], a[1] - 5); g.lineTo(b[0], b[1] - 5); g.lineTo(...b); g.stroke(); }
    if (!M.on) return;
    for (const [x, y, c, k] of seats) { const j = M.cel > 0 ? Math.abs(Math.sin(time * 9 + k)) * 2 : Math.max(0, Math.sin(time * 2 - x * 0.06)) * 0.7; g.fillStyle = c; g.fillRect(x - 0.9, y - 1.6 - j, 1.8, 2.2); g.fillStyle = '#c98f63'; g.fillRect(x - 0.6, y - 2.7 - j, 1.2, 1.2); }
    const all = M.players.map(p => [...at(0.03 + p.x * 0.94, 0.04 + p.y * 0.92), p]).sort((a, b) => a[1] - b[1]);
    for (const [x, y, p] of all) { const c = p.side ? M.away[1] : M.home[1], s = p.run ? Math.sin(time * 13 + p.f[1] * 20) * 1.1 : 0.5, j = M.cel > 0 && p.side === M.lastSide ? Math.abs(Math.sin(time * 8)) * 2 : 0; g.fillStyle = 'rgba(10,40,10,.35)'; g.beginPath(); g.ellipse(x, y, 1.8, 0.8, 0, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = 0.9; g.beginPath(); g.moveTo(x, y - 2.6 - j); g.lineTo(x - s, y - j); g.moveTo(x, y - 2.6 - j); g.lineTo(x + s, y - j); g.stroke(); g.fillStyle = INK; g.fillRect(x - 1.5, y - 5.6 - j, 3, 3.3); g.fillStyle = c; g.fillRect(x - 1.1, y - 5.3 - j, 2.2, 2.7); g.fillStyle = '#e0a878'; g.beginPath(); g.arc(x, y - 6.6 - j, 1.25, 0, 7); g.fill(); }
    const b = at(0.03 + M.ball[0] * 0.94, 0.04 + M.ball[1] * 0.92); g.fillStyle = INK; g.beginPath(); g.arc(b[0], b[1] - 1, 1.25, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(b[0], b[1] - 1.1, 0.9, 0, 7); g.fill();
  };

  D.heli = H => {
    const a = H.a, x = H.x, y = H.y - H.z, w = Math.cos(a);
    g.fillStyle = `rgba(14,18,40,${0.3 - H.z * 0.002})`; g.beginPath(); g.ellipse(H.x, H.y + 2, 14, 5, 0, 0, 7); g.fill();
    const tail = () => { prism(x, y, a, rect(-24, -5, 1.3), 6, 8.5, '#f4f1ea'); prism(x, y, a, rect(-25, -21, 0.7), 7, 14, '#e23b35'); };
    if (Math.sin(a) > 0) tail(); prism(x, y, a, [[-8, -4], [4, -5], [10, -2], [10, 2], [4, 5], [-8, 4]], 2, 8, '#f4f1ea'); prism(x, y, a, [[-7, -3.6], [4, -4.6], [9, -2], [9, 2], [4, 4.6], [-7, 3.6]], 8, 12, GLASS, [[-7, -3], [2, -3.6], [5, -1.6], [5, 1.6], [2, 3.6], [-7, 3]], '#e23b35'); if (Math.sin(a) <= 0) tail();
    g.strokeStyle = INK; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y - 12); g.lineTo(x, y - 15); g.stroke(); g.fillStyle = 'rgba(220,230,245,.22)'; g.beginPath(); g.ellipse(x, y - 15, 22, 10, 0, 0, 7); g.fill();
    g.lineWidth = 1.3; g.strokeStyle = 'rgba(30,34,50,.8)'; for (const o of [0, 1.571]) { const t = H.spin + o; g.beginPath(); g.moveTo(x - Math.cos(t) * 22, y - 15 - Math.sin(t) * 10); g.lineTo(x + Math.cos(t) * 22, y - 15 + Math.sin(t) * 10); g.stroke(); }
  };
  D.birds = time => {
    const h = S.hour(); if (h < 6 || h > 19.5) return;
    for (const b of S.birds) { // iki martı sürüsü deniz üstünde, biri ormanın üstünde
      const cx = b.f === 0 ? 1220 + Math.sin(time * 0.05) * 160 : b.f === 1 ? 1000 + Math.cos(time * 0.04) * 90 : 300 + Math.sin(time * 0.03) * 220, cy = b.f === 0 ? 900 + Math.cos(time * 0.06) * 50 : b.f === 1 ? 985 : 300 + Math.cos(time * 0.02) * 160, t = time * b.sp + b.ph;
      const x = cx + Math.cos(t) * b.r * 1.5, y = cy + Math.sin(t) * b.r * 0.7, fl = Math.sin(time * 7 + b.k) * (Math.sin(time * 0.6 + b.k) > 0 ? 2.4 : 0.4), dark = b.f === 2;
      g.fillStyle = 'rgba(8,20,50,.18)'; g.beginPath(); g.ellipse(x + 6, y + b.h * 0.7, 3, 1.1, 0, 0, 7); g.fill();
      for (const [lw, c] of [[2, INK], [1.1, dark ? '#4a4f63' : '#ffffff']]) { g.strokeStyle = c; g.lineWidth = lw; g.beginPath(); g.moveTo(x - 5, y - fl); g.quadraticCurveTo(x - 2, y - 2, x, y); g.quadraticCurveTo(x + 2, y - 2, x + 5, y - fl); g.stroke(); }
    }
  };
  D.fx = () => {
    for (const q of S.fx) {
      const t = q.age / q.life;
      if (q.kind === 'smoke') { g.fillStyle = `rgba(${q.c},${0.5 * (1 - t)})`; g.beginPath(); g.arc(q.x, q.y, q.r * (1 + t * 2.2), 0, 7); g.fill(); }
      else if (q.kind === 'water') { g.fillStyle = 'rgba(214,240,255,.9)'; g.beginPath(); g.arc(q.x, q.y, q.r, 0, 7); g.fill(); }
      else if (q.kind === 'foam') { g.fillStyle = `rgba(235,250,255,${0.6 * (1 - t)})`; g.beginPath(); g.ellipse(q.x, q.y, q.r * (1 + t * 3), q.r * (1 + t * 3) * 0.5, 0, 0, 7); g.fill(); }
      else if (q.kind === 'conf') { g.fillStyle = q.c; g.globalAlpha = 1 - t * t; g.fillRect(q.x, q.y, q.r * 1.6, q.r * Math.abs(Math.cos(q.age * 9 + q.x)) + 0.4); g.globalAlpha = 1; }
    }
  };
  D.fire = () => { for (const q of S.fx) if (q.kind === 'fire') { const t = q.age / q.life; g.fillStyle = t < 0.3 ? '#fff0a0' : t < 0.6 ? '#ffa62e' : '#e8452a'; g.globalAlpha = 1 - t * 0.5; g.beginPath(); g.ellipse(q.x, q.y, q.r * (1 - t * 0.6), q.r * (1.5 - t * 0.7), 0, 0, 7); g.fill(); } g.globalAlpha = 1; };
  D.sparks = () => { for (const q of S.fx) if (q.kind === 'spark') { const t = q.age / q.life; g.fillStyle = `rgba(${q.c},${1 - t * t})`; g.beginPath(); g.arc(q.x, q.y, q.r * (1 - t * 0.5), 0, 7); g.fill(); } };

  // Arkada kalan nesnenin üstünü binanın kendi pikselleriyle yeniden kapat
  D.occlude = (x, y, r, h) => {
    for (const b of C.buildings) {
      const B = b.box; if (x + r < B[0] || x - r > B[2] || y + 5 < B[1] || y - h > B[3]) continue;
      if (y >= b.front(x)) continue;
      const x0 = Math.max(0, Math.max(x - r, B[0])), y0 = Math.max(0, Math.max(y - h, B[1])), w = Math.min(x + r, B[2]) - x0, hh = Math.min(y + r * 0.6, B[3]) - y0; if (w <= 0 || hh <= 0) continue;
      g.save(); g.clip(b.path); g.drawImage(city, x0 * scale, y0 * scale, w * scale, hh * scale, x0, y0, w, hh); g.restore();
    }
  };
})();
