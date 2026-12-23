// Kamera, ışık, arayüz ve ana döngü.
(() => {
  const C = window.CITY, W = window.World, S = window.Sim, D = window.Draw, K = W.K;
  const $ = id => document.getElementById(id), cv = $('city'), g = cv.getContext('2d', { alpha: false });
  const img = {}, cam = { x: 740, y: 540, z: 1 }, goal = { x: 740, y: 540, z: 1 };
  let vw = 0, vh = 0, dpr = 1, minZ = 1, speed = 1, time = 0, sel = null, follow = false;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  function resize() {
    vw = innerWidth; vh = innerHeight; dpr = Math.min(devicePixelRatio || 1, 2);
    cv.width = vw * dpr; cv.height = vh * dpr; const first = minZ === 1 && goal.z === 1;
    minZ = Math.max(vw / C.w, vh / C.h); if (first) goal.z = cam.z = Math.max(minZ, vw < 700 ? 1.25 : minZ); fix(goal); fix(cam);
  }
  const fix = c => { c.z = clamp(c.z, minZ, 6); const w = vw / 2 / c.z, h = vh / 2 / c.z; c.x = clamp(c.x, w, C.w - w); c.y = clamp(c.y, h, C.h - h); };
  const toWorld = (x, y) => [(x - vw / 2) / cam.z + cam.x, (y - vh / 2) / cam.z + cam.y];
  const flyTo = (x, y, z = Math.max(goal.z, minZ * 2.1)) => { goal.x = x; goal.y = y; goal.z = z; fix(goal); };
  function zoomAt(f, x = vw / 2, y = vh / 2) {
    const wx = (x - vw / 2) / goal.z + goal.x, wy = (y - vh / 2) / goal.z + goal.y; goal.z = clamp(goal.z * f, minZ, 6);
    if (!follow) { goal.x = wx - (x - vw / 2) / goal.z; goal.y = wy - (y - vh / 2) / goal.z; } fix(goal);
  }

  // ---- gün ışığı: saat -> çarpan renk
  const SKY = [[0, 66, 80, 146], [4.8, 70, 84, 150], [6, 150, 120, 150], [7, 255, 214, 180], [8.5, 255, 252, 246], [16.5, 255, 250, 238], [18.3, 255, 196, 146], [19.4, 168, 118, 160], [20.6, 84, 92, 160], [22, 66, 80, 146], [24, 66, 80, 146]];
  function sky(h) { let i = 1; while (SKY[i][0] < h) i++; const a = SKY[i - 1], b = SKY[i], t = (h - a[0]) / (b[0] - a[0]); return [1, 2, 3].map(k => (a[k] + (b[k] - a[k]) * t) * (1 - S.rain * (k === 3 ? 0.18 : 0.3)) * (1 - S.snow * 0.08)); }
  const glowCache = {};
  function glow(x, y, r, color, a = 1, squash = 1) {
    let s = glowCache[color];
    if (!s) { s = glowCache[color] = document.createElement('canvas'); s.width = s.height = 64; const q = s.getContext('2d'), n = parseInt(color.slice(1), 16), c = [n >> 16, n >> 8 & 255, n & 255]; const d = q.createRadialGradient(32, 32, 0, 32, 32, 32); d.addColorStop(0, `rgba(${c},.85)`); d.addColorStop(0.35, `rgba(${c},.35)`); d.addColorStop(1, `rgba(${c},0)`); q.fillStyle = d; q.fillRect(0, 0, 64, 64); }
    g.globalAlpha = a; g.drawImage(s, x - r, y - r * squash, r * 2, r * 2 * squash); g.globalAlpha = 1;
  }
  const hash = i => { const x = Math.sin(i * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
  function litChance(b, h) {
    if (b.kind === 'home' || b.kind === 'villa') { const p = h > 17 && h < 22 ? 0.78 : h >= 22 ? 0.78 - (h - 22) * 0.28 : h < 5.5 ? 0.1 : 0.45; return b.id === 'otel' ? Math.max(0.3, p) : p; }
    return S.open(b, h) ? 0.95 : 0.1;
  }

  // Sabit ışık ve bulut kaynakları
  const clouds = Array.from({ length: 7 }, (_, i) => ({ x: hash(i) * 1900 - 200, y: hash(i + 40) * 1000, s: 0.8 + hash(i + 9) * 0.9 }));
  const cloudImg = document.createElement('canvas'); { cloudImg.width = 320; cloudImg.height = 160; const q = cloudImg.getContext('2d'); for (const [x, y, r] of [[90, 90, 60], [150, 70, 66], [215, 88, 62], [130, 104, 50], [180, 102, 52]]) { const d = q.createRadialGradient(x, y, r * 0.3, x, y, r); d.addColorStop(0, 'rgba(12,20,50,.5)'); d.addColorStop(1, 'rgba(12,20,50,0)'); q.fillStyle = d; q.beginPath(); q.arc(x, y, r, 0, 7); q.fill(); } }
  const drops = Array.from({ length: 420 }, (_, i) => [hash(i), hash(i + 500), 0.6 + hash(i + 900) * 0.7]);

  function render() {
    const h = S.hour(), L = sky(h), dark = clamp((212 - (L[0] + L[1] + L[2]) / 3) / 100, 0, 1) * (1 - S.rain * 0.3 * (h > 8 && h < 17));
    const s = cam.z * dpr, ox = cv.width / 2 - cam.x * s, oy = cv.height / 2 - cam.y * s;
    g.setTransform(s, 0, 0, s, ox, oy); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
    const x0 = cam.x - vw / 2 / cam.z, y0 = cam.y - vh / 2 / cam.z, vwW = vw / cam.z, vhW = vh / cam.z, sc = img.city.width / C.w;
    const vis = (x, y, m = 40) => x > x0 - m && x < x0 + vwW + m && y > y0 - m && y < y0 + vhW + m;
    const layer = im => g.drawImage(im, x0 * sc, y0 * sc, vwW * sc, vhW * sc, x0, y0, vwW, vhW);
    D.use(g, img.city); layer(img.city);
    if (S.snow > 0.03) { g.fillStyle = `rgba(232,241,255,${0.2 * S.snow})`; g.fillRect(x0, y0, vwW, vhW); }
    D.sea(time); D.pool(time, h > 9 && h < 19 && S.rain < 0.4 && S.snow < 0.3); D.stadium(time);

    // Tüm canlılar: arkadan öne
    const Q = [];
    const add = (x, y, r, H, f) => { if (vis(x, y, 90)) Q.push({ x, y, r, H, f }); };
    for (const c of S.cars) add(c.x, c.y, 34, 28, () => D.vehicle(c, time));
    for (const q of S.slots) if (q.car && q.car !== 'yolda') add(q.p[0], q.p[1] * K, 26, 20, () => D.vehicle({ x: q.p[0], y: q.p[1] * K, a: q.a, type: q.car.type, color: q.car.color }, time));
    for (const p of S.people) if (!p.hidden) add(p.p[0], p.p[1] * K, 9, 16, () => D.person(p, time));
    for (const p of S.locals) if (!p.hidden) add(p.p[0], p.p[1] * K, 9, 16, () => D.person(p, time));
    for (const H of S.horses) if (H.show) { const q = S.trackAt(H.s, H.r).p; add(q[0], q[1] * K, 18, 24, () => D.horse(H, S.race.on)); }
    if (S.train) for (let i = 0; i < S.train.n; i++) { const t = S.train, q = W.at(S.rail, t.s - t.dir * (i + 0.5) * t.LEN); add(q.p[0], q.p[1] * K, 0, 0, () => { g.save(); g.beginPath(); g.rect(-60, 0, 852, 500); g.clip(); D.wagon(t, i); g.restore(); }); }
    for (const b of S.boats) add(b.p[0], b.p[1] * K, 0, 0, () => D.boat(b, time));
    if (S.ship && S.ship.p) { const p = S.ship; Q.push({ x: p.p[0], y: p.p[1] * K, r: 0, f: () => D.ship(p, time) }); }
    add(S.lift.p[0], S.lift.p[1] * K, 20, 30, () => D.lift(S.lift));
    Q.sort((a, b) => a.y - b.y);
    for (const q of Q) { q.f(); if (q.r) D.occlude(q.x, q.y, q.r, q.H); }
    layer(img.front);
    D.gateSigns(time); if (sel && sel.t !== 'b') { const [x, y] = where(sel); marker(x, y); }
    if (sel && sel.t === 'b') { g.strokeStyle = '#fff'; g.lineWidth = 2.4; g.stroke(sel.o.path); g.strokeStyle = '#d9463c'; g.lineWidth = 1.2; g.stroke(sel.o.path); }
    D.fx(); if (S.heli) D.heli(S.heli); D.birds(time);
    for (const c of clouds) { const w = 300 * c.s, x = (c.x + time * 5) % 2000 - 320, y = c.y; if (dark < 0.7) { g.globalAlpha = 0.34 * (1 - dark); g.drawImage(cloudImg, x, y, w, w * 0.5); g.globalAlpha = 1; } }

    // ---- gece
    g.globalCompositeOperation = 'multiply'; g.fillStyle = `rgb(${L.map(Math.round)})`; g.fillRect(x0 - 2, y0 - 2, vwW + 4, vhW + 4); g.globalCompositeOperation = 'source-over';
    if (dark > 0.02) {
      g.globalAlpha = dark; const slow = Math.floor(S.t / S.HOUR * 3);
      for (let i = 0; i < WINDOWS.length; i++) { const [x, y, w, hh, b] = WINDOWS[i]; if (!vis(x, y)) continue; const B = C.buildings[b]; if (hash(i * 3 + Math.floor((slow + i) / 7) * 0.37) < litChance(B, h)) g.drawImage(img.win, (x - 1) * sc, (y - 1) * sc, (w + 2) * sc, (hh + 2) * sc, x - 1, y - 1, w + 2, hh + 2); }
      g.globalAlpha = 1; g.globalCompositeOperation = 'lighter';
      for (const [x, y] of C.lamps) if (vis(x, y, 60)) { glow(x, y + 22, 46, '#ffc46b', dark * 0.5, 0.55); glow(x, y + 1, 9, '#fff0c0', dark); }
      const club = S.open(W.places.gecekulubu, h);
      C.neon.forEach(([x, y, r, c], i) => { if (vis(x, y, 80)) glow(x, y, r * (i < 3 && club ? 1 + 0.25 * Math.sin(time * 7 + i * 2) : 1), c, dark * (i < 3 ? (club ? 0.9 : 0.15) : 0.55)); });
      if (club) for (let i = 0; i < 3; i++) { const a = -1.57 + Math.sin(time * 0.6 + i * 2) * 0.7; const q = g.createLinearGradient(1137, 752, 1137 + Math.cos(a) * 230, 752 + Math.sin(a) * 230), c = ['209,60,255', '53,214,255', '255,60,180'][i]; q.addColorStop(0, `rgba(${c},${0.34 * dark})`); q.addColorStop(1, `rgba(${c},0)`); g.fillStyle = q; g.beginPath(); g.moveTo(1137, 752); g.lineTo(1137 + Math.cos(a - 0.09) * 230, 752 + Math.sin(a - 0.09) * 230); g.lineTo(1137 + Math.cos(a + 0.09) * 230, 752 + Math.sin(a + 0.09) * 230); g.fill(); }
      if (S.match.on) { glow(1108, 556, 125, '#e9f6ff', dark * 0.75, 0.62); for (const [x, y] of [[985, 548], [1125, 482], [1222, 533], [1088, 607]]) glow(x, y, 26, '#ffffff', dark); }
      for (const c of S.cars) if (vis(c.x, c.y, 70) && c.alpha > 0.3 && !W.behind(c.x, c.y - 3)) {
        const l = S.KIND[c.type].L / 2, f = D.loc(c.x, c.y, c.a, l + 20, 0, 0), k = D.loc(c.x, c.y, c.a, -l - 1, 0, 4); glow(f[0], f[1], 26, '#fff0bd', dark * 0.62, 0.6);
        for (const s of [-4, 4]) { const p = D.loc(c.x, c.y, c.a, l, s, 4.8); if (Math.sin(c.a) > -0.2) glow(p[0], p[1], 5, '#fff6d8', dark); } glow(k[0], k[1], c.brake ? 10 : 6, '#ff3a2a', dark * 0.8);
      }
      if (S.train) { const t = S.train; if (t.s > 0 && t.s < S.rail.L - 45) { const p = W.at(S.rail, t.s); glow(p.p[0] + t.dir * 16, p.p[1] * K - t.dir * 6, 38, '#fff0bd', dark * 0.8, 0.6); } if (!t.freight) for (let i = 0; i < t.n; i++) { const q = W.at(S.rail, t.s - t.dir * (i + 0.5) * t.LEN).p; if (q[0] < 780 && q[0] > 0) glow(q[0], q[1] * K - 8, 20, '#ffd98a', dark * 0.55, 0.6); } }
      for (const b of S.boats) glow(b.p[0], b.p[1] * K - 9, 13, '#ffdf9a', dark * 0.8); if (S.ship && S.ship.p) { const p = S.ship.p; for (const o of [-60, -20, 20, 62]) { const q = D.loc(p[0], p[1] * K, S.ship.a, o, 0, 26); glow(q[0], q[1], 16, '#ffe6b0', dark * 0.7); } }
      glow(1022, 176, 26 + Math.sin(time * 11) * 2, '#ff9a3c', dark * 0.95, 0.75); // karavanın kamp ateşi
      for (const q of [[1196, 806], [1210, 818], [1048, 872], [985, 890]]) glow(q[0], q[1], 18, '#ffcf7a', dark * 0.6, 0.7);
      glow(990, 910, 40, '#38c8ff', dark * 0.5, 0.5); g.globalCompositeOperation = 'source-over';
      g.fillStyle = '#ff8a2e'; if (dark > 0.4) for (let i = 0; i < 4; i++) { g.beginPath(); g.arc(1022 + Math.sin(time * 9 + i * 2) * 1.5, 177 - i * 1.7, 2 - i * 0.4, 0, 7); g.fill(); }
    }
    g.globalCompositeOperation = 'lighter';
    for (const c of S.cars) if (c.siren && !W.behind(c.x, c.y)) glow(c.x, c.y - 10, 34, Math.sin(time * 14) > 0 ? '#ff3a2a' : '#2f6bff', 0.35 + dark * 0.5);
    for (const f of S.fires) glow(f.b.roof[0], f.b.roof[1], 60 * f.power + 14, '#ff8a2e', 0.16 + dark * 0.35 + 0.06 * Math.sin(time * 17));
    D.sparks(); g.globalCompositeOperation = 'source-over'; D.fire();

    if (cam.z > 1.5) for (const p of S.people) if (p.say && !p.hidden && vis(p.p[0], p.p[1] * K) && !W.behind(p.p[0], p.p[1] * K - 4)) D.bubble(p);
    if (S.match.on) score();
    // ---- yağış ekran uzayında
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (S.rain > 0.03) { g.strokeStyle = `rgba(190,215,255,${0.42 * S.rain})`; g.lineWidth = 1.2; g.beginPath(); for (const [a, b, v] of drops) { const y = ((b + time * 1.7 * v) % 1.1) * vh, x = ((a - time * 0.12 * v) % 1 + 1) % 1 * (vw + 40); g.moveTo(x, y); g.lineTo(x - 4 * v, y + 20 * v); } g.stroke(); }
    if (S.snow > 0.03) { g.fillStyle = `rgba(255,255,255,${0.9 * S.snow})`; g.beginPath(); for (const [a, b, v] of drops) { const y = ((b + time * 0.11 * v) % 1.05) * vh, x = (((a + Math.sin(time * 0.5 + b * 20) * 0.012 + time * 0.012) % 1) + 1) % 1 * vw; g.moveTo(x + 2.6 * v, y); g.arc(x, y, 2.6 * v, 0, 7); } g.fill(); }
  }
  function marker(x, y) { const b = Math.sin(time * 5) * 1.3; g.fillStyle = '#d9463c'; g.strokeStyle = '#fff'; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y - 20 + b); g.lineTo(x - 4, y - 27 + b); g.lineTo(x + 4, y - 27 + b); g.closePath(); g.stroke(); g.fill(); g.strokeStyle = 'rgba(255,255,255,.9)'; g.beginPath(); g.ellipse(x, y, 9, 4.3, 0, 0, 7); g.stroke(); }
  function score() { const M = S.match, m = Math.min(90, Math.floor(M.t / M.dur * 90)), t = `${M.home[0]} ${M.score[0]} - ${M.score[1]} ${M.away[0]}   ${m}′`, z = 1 / clamp(cam.z, 1, 2.2) * 1.3; g.font = `700 ${11 * z}px "Baloo 2"`; g.textAlign = 'center'; const w = g.measureText(t).width + 14 * z; g.fillStyle = '#161a28'; g.beginPath(); g.roundRect(1108 - w / 2, 462 - 9 * z, w, 17 * z, 4 * z); g.fill(); g.fillStyle = '#ffe9b8'; g.fillText(t, 1108, 462 + 3.6 * z); }

  // ---- seçim ve bilgi paneli
  const where = q => q.t === 'p' ? (q.o.hidden && q.o.where ? q.o.where.c : [q.o.p[0], q.o.p[1] * K]) : q.t === 'c' ? [q.o.x, q.o.y] : q.t === 'h' ? (p => [p[0], p[1] * K])(S.trackAt(q.o.s, q.o.r).p) : q.t === 'o' ? [q.o.p[0], q.o.p[1] * K] : q.o.c;
  function hit(sx, sy) {
    const [x, y] = toWorld(sx, sy), R = Math.max(7, 13 / cam.z); let best = null, bd = R;
    const t = (o, k, px, py, r = 0) => { const d = Math.hypot(px - x, py - y) - r; if (d < bd && !W.behind(px, py)) { bd = d; best = { t: k, o }; } };
    for (const p of S.people.concat(S.locals)) if (!p.hidden) t(p, 'p', p.p[0], p.p[1] * K - 5);
    for (const c of S.cars) t(c, 'c', c.x, c.y - 6, 6); for (const H of S.horses) if (H.show) { const p = S.trackAt(H.s, H.r).p; t(H, 'h', p[0], p[1] * K - 7, 3); }
    for (const b of S.boats) t(b, 'o', b.p[0], b.p[1] * K - 8, 8); if (S.ship && S.ship.p) t(S.ship, 'o', S.ship.p[0], S.ship.p[1] * K - 14, 34);
    if (best) return best;
    const bs = C.buildings.filter(b => W.inside(b.poly, x, y)); if (bs.length) return { t: 'b', o: bs.sort((a, b) => b.base[1][1] - a.base[1][1])[0] };
    return null;
  }
  const esc = s => String(s).replace(/[<>&"]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c]));
  const hm = h => { h = ((h % 24) + 24) % 24; return String(Math.floor(h)).padStart(2, '0') + ':' + String(Math.floor(h % 1 * 60)).padStart(2, '0'); };
  const KINDS = { home: 'Konut', villa: 'Köşk', work: 'İş yeri', shop: 'Mağaza', food: 'Yeme içme', fun: 'Eğlence' };
  let shown = '';
  function panel() {
    const el = $('info'); if (!sel) { if (!el.hidden) { el.hidden = true; shown = ''; } return; }
    if (sel.t === 'c' && !S.cars.includes(sel.o) || sel.t === 'o' && sel.o.phase && sel.o !== S.ship) { sel = null; follow = false; return panel(); }
    const o = sel.o; let b = '';
    const foll = `<button class="act" data-act="follow">${follow ? 'Takibi bırak' : 'Takip et'}</button>`;
    if (sel.t === 'p') {
      const met = (n, v) => `<dt>${n}</dt><dd><meter min="0" max="100" low="30" high="55" optimum="90" value="${Math.round(v / 5) * 5}">%${Math.round(v)}</meter></dd>`;
      b = `<h2>${esc(o.name)}</h2><p>${o.age} yaşında, ${esc(o.role)}</p><p class="now">${esc(o.doing)}${o.state === 'in' && o.where ? `<br><small>${esc(o.where.name)}</small>` : ''}</p><dl>${met('Enerji', o.energy)}${met('Tokluk', o.food)}${met('Keyif', o.fun)}${o.home ? `<dt>Ev</dt><dd>${esc(o.home.name)}</dd>` : ''}${o.job ? `<dt>${o.kid ? 'Okul' : 'İş'}</dt><dd>${esc(o.job.name)}, ${hm(o.shift[0])} - ${hm(o.shift[1])}</dd>` : ''}</dl>${foll}`;
    } else if (sel.t === 'c') b = `<h2>${S.KIND[o.type].name}</h2><p class="now">${o.svc && o.done ? 'Durakta bekliyor' : o.why === 2 ? 'Yayaya yol veriyor' : o.why === 4 ? 'Trenin geçmesini bekliyor' : o.why === 3 ? 'Kavşakta sıra bekliyor' : o.v < 3 ? 'Trafikte bekliyor' : 'Yolda'}</p><dl><dt>Hedef</dt><dd>${esc(o.dest)}</dd><dt>Hız</dt><dd>${Math.round(o.v * 0.9 / 5) * 5} km/s</dd></dl>${foll}`;
    else if (sel.t === 'h') b = `<h2>${o.name}</h2><p>Yarış atı, ${o.i + 1} numara</p><p class="now">${S.race.on ? `Koşuyor: ${Math.min(3, Math.floor(o.dist) + 1)}. tur` : 'Antrenman turunda'}</p>${foll}`;
    else if (sel.t === 'o') b = `<h2>${esc(o.name)}</h2><p class="now">${o.phase ? { in: 'Limana yanaşıyor', dock: `Yük boşaltıyor, ${o.load} konteyner kaldı`, out: 'Açık denize dönüyor' }[o.phase] : o.rest > 0 ? 'Demirledi' : 'Seyirde'}</p>${foll}`;
    else {
      const ps = [...o.people], open = S.open(o), fire = S.fires.some(f => f.b === o);
      b = `<h2>${esc(o.name)}</h2><p>${o.id === 'otel' ? 'Otel' : KINDS[o.kind]}${o.hours && o.kind !== 'home' ? (o.hours[1] - o.hours[0] >= 24 ? ', gece gündüz açık' : `, ${hm(o.hours[0])} - ${hm(o.hours[1])}`) : ''}</p><p class="now">${fire ? 'Yangın var!' : o.kind === 'home' || o.kind === 'villa' ? `İçeride ${ps.length} kişi` : (open ? 'Açık' : 'Kapalı') + `, içeride ${ps.length} kişi`}</p>${o.id === 'stadyum' && S.match.on ? `<p><b>${S.match.home[0]} ${S.match.score[0]} - ${S.match.score[1]} ${S.match.away[0]}</b></p>` : ''}<ul>${ps.slice(0, 7).map(p => `<li><button data-p="${p.id}"><b>${esc(p.name)}</b> ${esc(p.doing.toLocaleLowerCase('tr'))}</button></li>`).join('')}</ul>${ps.length > 7 ? `<p>ve ${ps.length - 7} kişi daha</p>` : ''}`;
    }
    b = '<button class="x" data-act="close" aria-label="Kapat">×</button>' + b;
    if (b !== shown) { const f = el.contains(document.activeElement) && document.activeElement.dataset, k = f && (f.act ? `[data-act="${f.act}"]` : f.p ? `[data-p="${f.p}"]` : null); el.innerHTML = shown = b; el.hidden = false; if (k) el.querySelector(k)?.focus(); }
  }
  // pointerdown: panel yenilenirken tıklama kaybolmasın
  $('info').addEventListener('pointerdown', e => { const b = e.target.closest('button'); if (b) { e.preventDefault(); act(b); } });
  $('info').addEventListener('click', e => { if (e.detail === 0) { const b = e.target.closest('button'); if (b) act(b); } });
  function act(b) {
    if (b.dataset.act === 'close') { sel = null; follow = false; }
    else if (b.dataset.act === 'follow') { follow = !follow; if (follow) goal.z = Math.max(goal.z, minZ * 2.4, 2.4); }
    else if (b.dataset.p) { sel = { t: 'p', o: S.people.find(p => p.id === b.dataset.p) }; follow = true; goal.z = Math.max(goal.z, 2.4); }
    panel();
  }

  S.onfeed = () => { $('feed').innerHTML = S.feed.slice(0, 4).map((f, i) => `<li><button data-i="${i}"><time>${hm(f.h)}</time>${esc(f.text)}</button></li>`).join(''); };
  $('feed').addEventListener('click', e => { const b = e.target.closest('button'), f = b && S.feed[b.dataset.i]; if (f && f.at) { follow = false; flyTo(...f.at); } });
  const setSpeed = v => { speed = v; document.querySelectorAll('[data-speed]').forEach(b => b.setAttribute('aria-pressed', +b.dataset.speed === v)); };
  $('speed').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setSpeed(+b.dataset.speed); });
  const menu = open => { $('menu').hidden = !open; $('menubtn').setAttribute('aria-expanded', open); };
  $('menubtn').onclick = () => menu($('menu').hidden);
  const DO = { match: () => { S.startMatch(); flyTo(1105, 560); }, race: () => { S.startRace(); flyTo(320, 420); }, train: () => { S.callTrain(); flyTo(400, 290); }, ship: () => { S.callShip(); flyTo(1330, 800); }, heli: () => { S.callHeli(); flyTo(520, 430); }, ambulance: () => S.callAmbulance(), fire: () => { S.startFire(); if (S.fires[0]) flyTo(...S.fires[0].b.c); }, works: () => { S.fireworks(16); flyTo(1240, 720, minZ * 1.4); }, acik: () => S.setWeather('acik'), yagmur: () => S.setWeather('yagmur'), kar: () => S.setWeather('kar') };
  $('menu').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { follow = false; if (!speed) setSpeed(1); DO[b.dataset.do](); menu(false); } });
  const isDay = () => S.hour() > 6.5 && S.hour() < 19.2;
  $('skybtn').onclick = () => S.jump(isDay() ? 21 : 9);
  $('zoomin').onclick = () => zoomAt(1.5); $('zoomout').onclick = () => zoomAt(1 / 1.5);

  // ---- fare, dokunma, klavye
  const pts = new Map(); let moved = 0, pinch = 0;
  cv.addEventListener('pointerdown', e => { cv.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size === 1) moved = 0; pinch = 0; menu(false); });
  cv.addEventListener('pointermove', e => {
    const p = pts.get(e.pointerId); if (!p) { if (e.pointerType === 'mouse') cv.classList.toggle('hit', !!hit(e.clientX, e.clientY)); return; }
    const dx = e.clientX - p[0], dy = e.clientY - p[1]; pts.set(e.pointerId, [e.clientX, e.clientY]);
    if (pts.size === 1) { moved += Math.abs(dx) + Math.abs(dy); if (moved > 6) { follow = false; cv.classList.add('drag'); goal.x -= dx / goal.z; goal.y -= dy / goal.z; fix(goal); cam.x = goal.x; cam.y = goal.y; } }
    else { moved = 99; const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) zoomAt(d / pinch, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); pinch = d; }
  });
  const up = e => { if (!pts.delete(e.pointerId)) return; cv.classList.remove('drag'); pinch = 0; if (e.type === 'pointerup' && moved <= 6) { sel = hit(e.clientX, e.clientY); follow = false; panel(); } };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  cv.addEventListener('wheel', e => { e.preventDefault(); zoomAt(Math.exp(-clamp(e.deltaY, -120, 120) * 0.0022), e.clientX, e.clientY); }, { passive: false });
  addEventListener('keydown', e => {
    if (e.key === 'Escape') { menu(false); sel = null; follow = false; panel(); return; }
    if (e.target.closest && e.target.closest('button')) return;
    const st = 90 / goal.z, m = { ArrowLeft: [-st, 0], ArrowRight: [st, 0], ArrowUp: [0, -st], ArrowDown: [0, st] }[e.key];
    if (m) { follow = false; goal.x += m[0]; goal.y += m[1]; fix(goal); e.preventDefault(); } else if (e.key === '+' || e.key === '=') zoomAt(1.3); else if (e.key === '-') zoomAt(1 / 1.3); else if (e.key === ' ') { setSpeed(speed ? 0 : 1); e.preventDefault(); }
  });
  addEventListener('resize', resize);

  let last = 0, ui = 0;
  function frame(now) {
    const dt = Math.min(0.1, (now - last) / 1000 || 0); last = now; time += speed ? dt : 0;
    let left = dt * speed; while (left > 1e-4) { const s = Math.min(left, 0.05); S.step(s); left -= s; }
    if (follow && sel) { const [x, y] = where(sel); goal.x = x; goal.y = y; fix(goal); }
    const k = 1 - Math.exp(-dt * 7); cam.z += (goal.z - cam.z) * k; cam.x += (goal.x - cam.x) * k; cam.y += (goal.y - cam.y) * k; fix(cam);
    render();
    if ((ui += dt) > 0.25) {
      ui = 0; $('time').textContent = hm(S.hour()); $('day').textContent = S.day + '. gün, ' + { acik: 'açık', yagmur: 'yağmurlu', kar: 'karlı' }[S.weather];
      $('stats').textContent = `${S.people.length + S.locals.length} sakin, ${S.people.filter(p => !p.hidden).length} kişi dışarıda, ${S.cars.length} araç yolda`; $('skybtn').textContent = isDay() ? 'Geceye geç' : 'Gündüze geç'; panel();
    }
    requestAnimationFrame(frame);
  }
  const load = (k, src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { img[k] = i; ok(); }; i.onerror = () => no(new Error(src)); i.src = (window.ASSETS || {})[src] || 'assets/' + src; });
  Promise.all([load('city', 'city.webp'), load('front', 'front.webp'), load('win', 'windows.webp'), document.fonts.load('700 12px "Baloo 2"')]).then(() => {
    const q = new URLSearchParams(location.search); S.init(q.has('saat') ? +q.get('saat') : 8); resize(); S.onfeed(); $('load').classList.add('off'); requestAnimationFrame(frame);
  }).catch(e => { $('loadmsg').textContent = `Yüklenemedi: ${e.message}. Sayfayı yenile.`; console.error(e); });
  window.Sehir = { cam, goal, flyTo, select: (t, o, f) => { sel = { t, o }; follow = !!f; panel(); } };
})();
