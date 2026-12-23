// Yaşam: saat, hava, trafik, kent sakinleri, tren, gemi, yarış, maç, yangın...
(() => {
  const W = window.World, C = window.CITY, { uv, len, lerp } = W;
  const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const HOUR = 25; // 1x hızda bir oyun saati kaç gerçek saniye
  const S = window.Sim = { t: 8 * HOUR, HOUR, day: 1, cars: [], people: [], parked: [], feed: [], weather: 'acik', rain: 0, snow: 0, wind: 1, fires: [], fx: [], stats: {} };
  S.hour = () => (S.t / HOUR) % 24;
  const news = S.news = (text, at) => { S.feed.unshift({ text, at, h: S.hour(), id: Math.random() }); S.feed.length = Math.min(S.feed.length, 6); S.onfeed && S.onfeed(); };
  const fx = (o) => { if (S.fx.length < 700) S.fx.push(Object.assign({ age: 0, vx: 0, vy: 0, g: 0 }, o)); };

  // ================= TRAFİK =================
  const PAINT = ['#e8473f', '#f4f1ea', '#3f7fd6', '#2b3246', '#f0a530', '#6bb04a', '#a9b4c2', '#8d5bc4', '#3ab3b0', '#c96a3b'];
  const KIND = {
    sedan: { L: 30, v: 1, name: 'Otomobil' }, suv: { L: 31, v: 0.95, name: 'Arazi aracı' }, hatch: { L: 26, v: 1, name: 'Küçük otomobil' },
    taxi: { L: 30, v: 1.1, name: 'Taksi', color: '#ffc21f' }, van: { L: 34, v: 0.9, name: 'Kargo minibüsü' }, truck: { L: 50, v: 0.8, name: 'Kamyon' },
    bus: { L: 56, v: 0.8, name: 'Belediye otobüsü', color: '#e5483b' }, police: { L: 30, v: 1.15, name: 'Polis aracı', color: '#f4f6fa' },
    ambulance: { L: 36, v: 1.5, name: 'Ambulans', color: '#fbfbf7' }, fire: { L: 48, v: 1.5, name: 'İtfaiye aracı', color: '#df2f28' }
  };
  S.KIND = KIND;
  const TERM = { H0: 'Batı çevre yolu', H9: 'Doğu çevre yolu', VW: 'Yeşil Çatılı Köşk', VO: 'Ahşap Köşk', VR: 'Kırmızı Çatılı Köşk', VB: 'Tepe Mahallesi', NE: 'Köşe Apartmanı', E2: 'Sarı Apartman', HB: 'Otel otoparkı', Hv2: 'Katlı Otopark', WX: 'Hipodrom' };
  // Stadyum otoparkındaki park yerleri
  const slots = [];
  for (const e of W.edges.filter(e => e.type === 'lot')) {
    const [a, b] = e.pts, d = [(b[0] - a[0]) / e.L, (b[1] - a[1]) / e.L];
    for (let t = 34; t < e.L - 34; t += 21) for (const s of [-1, 1]) {
      const p = lerp(a, b, t / e.L);
      slots.push({ e, t, p: [p[0] - d[1] * 19 * s, p[1] + d[0] * 19 * s], a: Math.atan2(d[0] * s, -d[1] * s), car: null });
    }
  }
  S.slots = slots;
  const lock = {};
  function newCar(type, from, to, o = {}) {
    const lane = o.lane ?? (Math.random() < 0.4 && !['bus', 'truck'].includes(type) ? -9 : 7);
    const path = W.carPath(from, to, lane, o.pre, o.post); if (!path) return null;
    const c = Object.assign({ type, color: KIND[type].color || pick(PAINT), path, s: 0, v: 20, hint: 1, wait: 0, alpha: 0, lane, len: KIND[type].L, from, to, id: Math.random(), driver: null, dest: o.dest || TERM[to] || 'Şehir turu' }, o);
    place(c); S.cars.push(c); return c;
  }
  function place(c) { const q = W.at(c.path, c.s, c.hint); c.p = q.p; c.a = q.a; c.hint = q.i; c.road = q.type; c.x = c.p[0]; c.y = c.p[1] * W.K; }
  function reroute(c, from, to, o = {}) {
    const path = W.carPath(from, to, c.lane, o.pre, o.post); if (!path) return false;
    Object.assign(c, { path, s: 0, hint: 1, from, to, wait: 0, done: false, dest: o.dest || TERM[to] || c.dest }); place(c); return true;
  }
  const free = p => S.cars.every(c => len(c.p, p) > 46);
  function spawnTraffic() {
    const h = S.hour(), busy = h < 5.5 ? 0.3 : h < 7 ? 0.6 : h < 10 ? 1 : h < 16 ? 0.8 : h < 20 ? 1 : h < 23 ? 0.7 : 0.45;
    if (S.cars.filter(c => !c.svc).length >= 33 * busy) return;
    const r = Math.random(), type = r < 0.32 ? 'sedan' : r < 0.52 ? 'hatch' : r < 0.7 ? 'suv' : r < 0.8 ? 'taxi' : r < 0.9 ? 'van' : 'truck';
    let from = Math.random() < 0.72 ? pick(['H0', 'H9']) : pick(['NE', 'E2', 'HB', 'WX', 'VB', 'VW', 'VO', 'VR', 'NE', 'E2', 'HB', 'Hv2']);
    if (type === 'truck') from = pick(['H0', 'H9']);
    let to; do to = Math.random() < 0.62 ? (from === 'H0' ? 'H9' : from === 'H9' ? 'H0' : pick(['H0', 'H9'])) : pick(Object.keys(TERM)); while (to === from);
    if (type === 'truck' && !['H0', 'H9'].includes(to)) to = 'HB';
    if (to === 'H9' && from === 'Hv2') to = 'H0';
    const parkers = slots.filter(s => !s.car);
    const match = S.match && S.match.on;
    if (!['truck', 'taxi', 'van'].includes(type) && parkers.length > 8 && Math.random() < (match || (h > 17 && h < 19.5) ? 0.5 : 0.1)) {
      const s = pick(parkers); const c = newCar(type, from, { e: s.e, t: s.t }, { post: s.p, dest: 'Stadyum otoparkı' });
      if (c) { if (!free2(c)) { S.cars.pop(); return; } s.car = 'yolda'; c.slot = s; } return;
    }
    const c = newCar(type, from, to); if (c && !free2(c)) S.cars.pop();
  }
  const free2 = c => S.cars.every(o => o === c || len(o.p, c.p) > 48);
  function leaveLot() {
    const h = S.hour(), full = slots.filter(s => s.car && s.car !== 'yolda');
    const want = S.match && S.match.on ? 40 : h > 9 && h < 21 ? 16 : 6;
    if (full.length <= want) return;
    const s = pick(full); if (!S.cars.every(o => len(o.p, s.p) > 45)) return;
    const c = newCar(s.car.type, { e: s.e, t: s.t }, pick(['H0', 'H9', 'HB', 'NE']), { pre: s.p, color: s.car.color, alpha: 1 });
    if (c) s.car = null;
  }
  // Demiryolu geçidi
  const XING = uv([347, 308]);
  S.gate = 0;
  function moveCar(c, dt) {
    const k = KIND[c.type], hurry = c.siren;
    let max = (c.road === 'hwy' ? 82 : c.road === 'dirt' ? 32 : c.road === 'lot' ? 22 : 48) * k.v * (1 - S.rain * 0.18 - S.snow * 0.3);
    const f = [Math.cos(c.a), Math.sin(c.a)];
    // viraja girerken yavaşla
    const ahead = W.at(c.path, c.s + 22, c.hint);
    let da = Math.abs(ahead.a - c.a) % (Math.PI * 2); if (da > Math.PI) da = Math.PI * 2 - da;
    if (da > 0.3) max = Math.min(max, 36);
    let why = 0;
    const look = 26 + c.v * 0.75;
    for (const o of S.cars) {
      if (o === c) continue;
      const dx = o.p[0] - c.p[0], dy = o.p[1] - c.p[1]; if (dx > 110 || dx < -110 || dy > 110 || dy < -110) continue;
      const fw = dx * f[0] + dy * f[1], sd = Math.abs(dy * f[0] - dx * f[1]), dot = Math.cos(o.a - c.a);
      if (fw <= 0 || dot < -0.35) continue;
      const gap = fw - (c.len + (Math.abs(dot) > 0.6 ? o.len : 18)) / 2 - 5;
      if (sd > (dot > 0.7 ? 8 : 13) || gap > look) continue;
      if (dot < 0.75 && o.why === 1 && o.stuckOn === c && c.v < 3 && o.v < 3 && c.id < o.id) continue; // karşılıklı bekleme
      if (c.wait > 3.5 && dot < 0.7) continue; // kilitlenmeyi çöz
      const m = gap <= 0 ? 0 : Math.min(max, (dot > 0.6 ? o.v * 0.8 : 0) + gap * 1.5);
      if (m < max) { max = m; why = 1; c.stuckOn = o; }
    }
    for (const p of S.people) {
      if (!p.crossing || p.hidden) continue;
      const dx = p.p[0] - c.p[0], dy = p.p[1] - c.p[1], fw = dx * f[0] + dy * f[1];
      if (fw < 0 || fw > 24 + c.v * 0.7 || Math.abs(dy * f[0] - dx * f[1]) > 13) continue;
      if (c.wait < 7) { max = Math.min(max, Math.max(0, (fw - c.len / 2 - 8) * 1.6)); why = 2; }
    }
    // kavşak önceliği: çevre yolu geçer, diğerleri sırayla girer
    for (const m of c.path.marks) {
      const n = W.node[m.n], d = m.s - c.s;
      if (d < -34 || d > 70 || n.out.length < 3) continue;
      if (n.hwy && c.road === 'hwy') { // çevre yolu durmaz; yalnızca kavşağa girmiş araca yol verir
        const l = lock[m.n]; if (l && l !== c && l.road !== 'hwy' && l.v > 5 && d > 34 && d < 64 && c.wait < 5) { max = Math.min(max, Math.max(0, (d - 42) * 1.6)); why = 3; }
        if (l === c && d < -10) lock[m.n] = null; continue;
      }
      if (d < -28) { if (lock[m.n] === c) lock[m.n] = null; continue; }
      const stop = n.hwy && c.road !== 'hwy' ? 55 : 27;
      if (d < stop - 9) continue;
      const l = lock[m.n]; let exit = null, busy = l && l !== c && l.wait < 2.5 && Math.cos(l.a - c.a) < 0.75 && S.cars.includes(l);
      if (!busy && n.hwy && c.road !== 'hwy' && !hurry) for (const o of S.cars) {
        if (o.road !== 'hwy' || o === c) continue;
        if (o.v < 12) { if (len(o.p, exit || (exit = W.at(c.path, m.s + 30, c.hint).p)) < 36) { busy = true; break; } continue; } // çıkış doluysa kavşağı tıkama
        const dx = n.p[0] - o.p[0], dy = n.p[1] - o.p[1], fw = dx * Math.cos(o.a) + dy * Math.sin(o.a);
        if (fw > -8 && fw < 100 && Math.hypot(dx, dy) < 110) { busy = true; break; }
      }
      if (busy && c.wait < 9 && !hurry) { max = Math.min(max, Math.max(0, (d - stop) * 1.6)); why = 3; }
      else if (d < stop + 12) lock[m.n] = c;
    }
    const gx = XING[0] - c.p[0], gy = XING[1] - c.p[1], gf = gx * f[0] + gy * f[1];
    if (S.gate && gf > 24 && gf < 60 && Math.hypot(gx, gy) < 62) { max = Math.min(max, (gf - 30) * 1.5); why = 4; }
    max = Math.max(0, max);
    c.brake = c.v > max + 2 || c.v < 2;
    c.v += Math.max(-150 * dt, Math.min(38 * dt, max - c.v));
    if (c.v < 1.5 && why && why !== 4) c.wait += dt; else if (c.v > 8) c.wait = 0;
    c.why = why;
    const left = c.path.L - c.s;
    const fades = !['H0', 'H9'].includes(c.to) && !c.post && typeof c.to === 'string';
    c.alpha = Math.min(1, c.alpha + dt * 1.6, fades ? left / 14 : 1);
    if (c.stopEnd && left < 60) c.v = Math.min(c.v, 6 + left * 0.9);
    c.s += c.v * dt; place(c);
    if (c.s >= c.path.L - 0.5) c.done = true;
  }
  const gone = c => { for (const k in lock) if (lock[k] === c) lock[k] = null; S.cars.splice(S.cars.indexOf(c), 1); };

  // Hizmet araçları: otobüs, polis, ambulans, itfaiye
  const curb = id => { const b = W.places[id]; return { e: b.curb.e, t: Math.max(8, Math.min(b.curb.e.L - 8, b.curb.t)) }; };
  const BUS = ['lokanta', 'market', 'galeri', 'tugla', 'balikci', 'pastane', 'pansiyon'];
  S.busStops = BUS.map(id => ({ id, name: W.places[id].name, p: W.places[id].curb }));
  function busNext(c) { c.leg = (c.leg + 1) % BUS.length; const q = curb(BUS[c.leg]); if (reroute(c, c.at, q, { dest: W.places[BUS[c.leg]].name + ' durağı' })) c.at = q; }
  function patrolNext(c) { const b = pick(C.buildings.filter(b => b.curb && b.id !== c.last)); c.last = b.id; const q = curb(b.id); if (reroute(c, c.at, q, { dest: b.name + ' çevresi' })) c.at = q; }
  function service() {
    for (let i = 0; i < 2; i++) {
      const a = curb(BUS[i * 3]), c = newCar('bus', a, curb(BUS[i * 3 + 1]), { svc: 'bus', leg: i * 3 + 1, lane: 7, color: i ? '#2f8fd8' : '#e5483b', stopEnd: true, dest: W.places[BUS[i * 3 + 1]].name + ' durağı' });
      if (c) c.at = curb(BUS[i * 3 + 1]);
    }
    const p = curb('polis'), q = curb('belediye'), c = newCar('police', p, q, { svc: 'police', dest: 'Belediye çevresi' }); if (c) c.at = q;
  }
  function dispatch(type, base, target, label) {
    const c = newCar(type, base, curb(target), { svc: type, siren: true, stopEnd: true, dest: W.places[target].name, base, target, at: curb(target), phase: 'git' });
    if (c) c.label = label; return c;
  }
  S.callAmbulance = id => {
    if (S.cars.some(c => c.svc === 'ambulance')) return;
    const b = W.places[id] || pick(C.buildings.filter(b => b.curb && !['hastane', 'polis'].includes(b.id)));
    if (dispatch('ambulance', 'C0', b.id)) news(`Ambulans ${b.name} için yola çıktı`, b.c);
  };
  S.startFire = id => {
    if (S.fires.length) return;
    const b = W.places[id] || pick(C.buildings.filter(b => b.curb && ['home', 'food', 'shop'].includes(b.kind) && b.id !== 'otel'));
    S.fires.push({ b, power: 0.15, out: false, age: 0 }); news(`${b.name} binasında yangın! İtfaiye yolda`, b.c);
    dispatch('fire', 'G0', b.id);
  };
  function serviceDone(c, dt) {
    c.v = 0; c.idle = (c.idle || 0) + dt;
    if (c.svc === 'bus') { c.doors = true; if (c.idle > 5) { c.idle = 0; c.doors = false; busNext(c); } }
    else if (c.svc === 'police') { if (c.idle > 3) { c.idle = 0; patrolNext(c); } }
    else if (c.phase === 'git') {
      const f = c.svc === 'fire' && S.fires[0];
      if (f) { f.spray = c; f.power -= dt * 0.07; if (f.power > 0) return; news(`${f.b.name} yangını söndürüldü`, f.b.c); S.fires = []; }
      else if (c.idle < 7) return;
      c.idle = 0; c.phase = 'don'; c.siren = c.svc === 'ambulance';
      if (!reroute(c, c.at, c.base, { dest: c.svc === 'fire' ? 'İtfaiye' : 'Şehir Hastanesi' })) gone(c);
    } else gone(c);
  }

  // ================= KENT SAKİNLERİ =================
  const NM = { m: ['Mehmet', 'Mustafa', 'Ahmet', 'Ali', 'Emre', 'Can', 'Burak', 'Kerem', 'Hasan', 'Yusuf', 'Ozan', 'Deniz', 'Tolga', 'Serkan', 'Arda', 'Onur', 'Kemal', 'Barış', 'Umut', 'Selim'], f: ['Ayşe', 'Fatma', 'Zeynep', 'Elif', 'Merve', 'Selin', 'Defne', 'Ebru', 'Gamze', 'Hülya', 'İrem', 'Nazlı', 'Pınar', 'Sevgi', 'Yasemin', 'Buse', 'Ceren', 'Derya', 'Esra', 'Melis'] };
  const SN = ['Yılmaz', 'Kaya', 'Demir', 'Çelik', 'Şahin', 'Yıldız', 'Aydın', 'Öztürk', 'Arslan', 'Doğan', 'Koç', 'Kurt', 'Aksoy', 'Polat', 'Güneş', 'Taş', 'Ateş', 'Bulut', 'Keskin', 'Erdem'];
  const SKIN = ['#f6cda6', '#eab98a', '#d39c6b', '#a8734a', '#f9d9bb'], HAIR = ['#2a1c17', '#4a2f1f', '#7a4a26', '#171a22', '#b98540', '#8a8a90'];
  const SHIRT = ['#e84c3d', '#2f8fd8', '#f3b52c', '#3aa655', '#8e5bd0', '#f07fb0', '#f5f0e6', '#28b5ad', '#ef7a35', '#394a78'];
  const homes = C.buildings.filter(b => (b.kind === 'home' || b.gate));
  const jobs = C.buildings.filter(b => b.jobs && b.w !== undefined);
  const foods = C.buildings.filter(b => b.kind === 'food'), shops = C.buildings.filter(b => b.kind === 'shop');
  const open = S.open = (b, h = S.hour()) => !b.hours || (h >= b.hours[0] && h < b.hours[1]) || h + 24 < b.hours[1];

  function born(i) {
    const g = i % 2 ? 'f' : 'm', home = homes[i % homes.length];
    const kid = i % 9 === 4, old = i % 11 === 7, age = kid ? 8 + Math.floor(rnd(9)) : old ? 66 + Math.floor(rnd(18)) : 21 + Math.floor(rnd(42));
    const p = { id: 'k' + i, name: pick(NM[g]) + ' ' + pick(SN), g, age, kid, old, home, skin: pick(SKIN), hair: old ? '#c9c9cf' : pick(HAIR), shirt: pick(SHIRT), pants: pick(['#2c3550', '#4b4038', '#3d5a80', '#5a4a6a', '#2a2a30']), size: kid ? 0.78 : rnd(0.95, 1.08), pace: old ? 0.75 : kid ? 1.15 : rnd(0.9, 1.15), dog: i % 13 === 5, energy: rnd(60, 100), food: rnd(45, 100), fun: rnd(30, 90), hidden: true, step: rnd(6), where: home, state: 'in', until: 0, doing: 'Evde', say: null };
    if (kid) { p.role = 'Öğrenci'; p.job = W.places.okul; p.shift = [8.5, 15]; }
    else if (old) p.role = 'Emekli';
    else {
      p.job = jobs[(i * 7) % jobs.length]; p.role = p.job.jobs[i % p.job.jobs.length];
      const [a, b] = p.job.hours, L = Math.min(8.5, b - a);
      const st = p.job.hours[1] - a > 9 ? a + (i % 3) * (b - a - L) / 2 : a; p.shift = [st % 24, st % 24 + L];
    }
    p.bed = 22.5 + rnd(-1, 2) + (p.shift && p.shift[1] > 23 ? 4 : 0) - (kid ? 1.5 : 0); p.up = p.bed + 7.6 - 24;
    home.people.add(p); return p;
  }
  const within = (h, a, b) => (h >= a && h < b) || (h + 24 >= a && h + 24 < b) || (h - 24 >= a && h - 24 < b);
  const DO = { market: 'Alışveriş yapıyor', manav: 'Alışveriş yapıyor', firin: 'Sıcak ekmek alıyor', kahve: 'Kahve içiyor', pastane: 'Tatlı yiyor', eczane: 'İlaç alıyor', galeri: 'Sergi geziyor', hipodrom: 'At yarışı izliyor', stadyum: 'Maç izliyor', gecekulubu: 'Dans ediyor', kitapci: 'Kitaplara bakıyor', cicekci: 'Çiçek seçiyor', teknoloji: 'Telefonlara bakıyor', galerioto: 'Araba bakıyor', benzin: 'Atıştırmalık alıyor', park1: 'Bahçede dolaşıyor', park2: 'Parkta dinleniyor', iskele: 'Balık tutuyor', guverte: 'Denizi seyrediyor', havuz: 'Havuz başında' };
  function decide(p) {
    const h = S.hour(), go = (to, hours, doing) => ({ to, hours, doing });
    if (p.shift && within(h, p.shift[0] - 0.7, p.shift[1] - 0.3)) {
      const lunch = p.shift[0] + 4;
      if (!p.kid && within(h, lunch, lunch + 0.8) && p.food < 75) return go(pick(foods.filter(b => open(b) && b !== p.job).concat(p.home)), 0.6, 'Öğle molasında');
      let end = p.shift[1] - h; if (end > 12) end -= 24; if (end < -12) end += 24;
      return go(p.job, Math.max(0.3, !p.kid && h < lunch ? Math.min(end, lunch - h) : end), p.kid ? 'Derste' : 'Çalışıyor');
    }
    if (within(h, p.bed, p.up + 24)) { let left = p.up - h; if (left < 0) left += 24; return go(p.home, Math.max(0.4, Math.min(9, left)), 'Uyuyor'); }
    if (p.energy < 22) return go(p.home, rnd(1, 2), 'Evde dinleniyor');
    const eat = foods.filter(b => open(b));
    if (p.food < 45 && eat.length && Math.random() < 0.8) return go(pick(eat), rnd(0.4, 0.8), 'Yemek yiyor');
    if (S.fires.length === 0 && S.rain > 0.5 && Math.random() < 0.55) return go(p.home, rnd(0.8, 1.6), 'Yağmurun dinmesini bekliyor');
    const pl = W.places, o = [];
    const add = (b, w, t = 1) => { if (b.kind === 'spot' || open(b)) o.push([b, w, t]); };
    if (S.match.on) add(pl.stadyum, 7, 1.4);
    if (S.race.on || h > 13 && h < 20) add(pl.hipodrom, S.race.on ? 4 : 1.2, 1);
    if (h > 7 && h < 21.5 && S.rain < 0.4) { add(pl.park1, 3); add(pl.park2, 3); add(pl.iskele, 2.2, 1.4); add(pl.guverte, 2, 1); if (h > 9 && h < 19 && !S.snow) add(pl.havuz, 2, 1.2); }
    if (!p.kid && (h > 20 || h < 3)) add(pl.gecekulubu, 5, 1.6);
    for (const s of shops) add(s, 0.7, 0.4);
    add(pl.galeri, 1.2, 0.7); add(pl.kahve, 1.8, 0.7); add(pl.market, 1.2, 0.35);
    o.push([p.home, h > 21 || h < 7 ? 6 : 1.6, 1.2]);
    let r = rnd(o.reduce((a, b) => a + b[1], 0));
    for (const [b, w, t] of o) if ((r -= w) <= 0) return go(b, t * rnd(0.7, 1.3), b === p.home ? 'Evde' : DO[b.id] || 'Geziyor');
    return go(p.home, 1, 'Evde');
  }
  function send(p, plan) {
    p.plan = plan;
    if (plan.to === p.where) { p.until = S.t + plan.hours * HOUR; p.doing = plan.doing; return; }
    const path = W.walk(p.where.w, plan.to.w); if (!path || path.length < 2) { p.until = S.t + 20; return; }
    p.where.people.delete(p); p.route = path; p.ri = 1; p.state = 'walk'; p.hidden = false; p.doing = plan.to === p.home ? 'Eve dönüyor' : plan.to === p.job ? (p.kid ? 'Okula gidiyor' : 'İşe gidiyor') : plan.to.name + ' yolunda';
    p.p = p.where.kind === 'spot' && p.p ? p.p : [...path[0].p]; p.off = rnd(-4, 4); p.wait = 0;
  }
  const GREET = ['Selam!', 'Günaydın!', 'Nasılsın?', 'Kolay gelsin', 'İyi günler', 'Naber?'], LATE = ['İyi akşamlar', 'İyi geceler', 'Selam!'];
  function movePerson(p, dt) {
    const h = dt / HOUR;
    p.energy = Math.max(0, Math.min(100, p.energy + (p.doing === 'Uyuyor' ? 13 : p.where === p.home && p.state === 'in' ? 4 : -3.6) * h));
    p.food = Math.max(0, Math.min(100, p.food + (p.state !== 'walk' && (p.where.kind === 'food' && p.where !== p.job || p.where === p.home && p.doing !== 'Uyuyor') ? 70 : -5) * h));
    p.fun = Math.max(0, Math.min(100, p.fun + (p.state !== 'walk' && (p.where.kind === 'fun' || p.where.kind === 'spot') ? 35 : -2.4) * h));
    if (p.say && (p.say.t -= dt) < 0) p.say = null;
    if (p.state === 'in' || p.state === 'spot') {
      if (S.t >= p.until || p.until - S.t > 12 * HOUR || (p.where.kind === 'spot' && S.rain > 0.6 && Math.random() < dt * 0.2)) { send(p, decide(p)); return; }
      if (p.state === 'spot') {
        if (p.goal) { const d = len(p.p, p.goal); if (d < 1.5) { p.goal = null; p.moving = false; } else { const st = Math.min(d, 12 * dt); p.dx = p.goal[0] - p.p[0]; p.p = lerp(p.p, p.goal, st / d); p.step += st * 0.5; p.moving = true; } }
        else if (!p.where.fish && Math.random() < dt * 0.12) p.goal = spotPoint(p.where);
      }
      return;
    }
    const t = p.route[p.ri], isLast = p.ri === p.route.length - 1, a = p.route[p.ri - 1].p;
    let q = t.p;
    if (!isLast && p.ri > 0) { const L = len(a, t.p) || 1; q = [t.p[0] - (t.p[1] - a[1]) / L * p.off, t.p[1] + (t.p[0] - a[0]) / L * p.off]; }
    if (t.cross && !p.crossing) { // karşıya geçmeden önce yola bak
      const m = lerp(p.p, q, 0.5), R = t.cross === 'hwy' ? 100 : 55;
      const danger = S.cars.some(c => { if (c.v < 6) return false; const dx = m[0] - c.p[0], dy = m[1] - c.p[1]; return Math.hypot(dx, dy) < R && dx * Math.cos(c.a) + dy * Math.sin(c.a) > -8; });
      // çevre yolunda yayalar tek tek değil, ışık yanınca topluca geçer
      if (danger && (t.cross === 'hwy' ? S.t % 26 > 3 : p.wait < 7)) { p.wait += dt; p.moving = false; return; }
      p.crossing = true; p.wait = 0;
    } else if (!t.cross) p.crossing = false;
    if (S.gate && len(p.p, XING) < 30 && len(p.p, XING) > 14 && len(q, XING) < len(p.p, XING)) { p.moving = false; return; }
    const d = len(p.p, q), st = 23 * p.pace * (p.crossing ? 1.35 : 1) * (S.rain > 0.4 ? 1.35 : 1) * dt;
    p.moving = true; p.dx = q[0] - p.p[0]; p.dy = q[1] - p.p[1]; p.step += st * 0.5;
    if (d <= st) {
      p.p = [...q]; p.ri++; if (p.ri < p.route.length && !p.route[p.ri].cross) p.crossing = false; else if (p.ri < p.route.length) p.crossing = false;
      if (p.ri >= p.route.length) {
        const b = p.plan.to; p.where = b; b.people.add(p); p.until = S.t + p.plan.hours * HOUR; p.doing = p.plan.doing; p.crossing = false;
        if (b.kind === 'spot') { p.state = 'spot'; p.goal = spotPoint(b); } else { p.state = 'in'; p.hidden = true; }
      }
    } else p.p = lerp(p.p, q, st / d);
  }
  const spotPoint = s => { const q = pick(s.uv); return [q[0] + rnd(-5, 5), q[1] + rnd(-6, 6)]; };
  let meetT = 0;
  function meet(dt) {
    if ((meetT += dt) < 0.7) return; meetT = 0;
    const o = S.people.filter(p => !p.hidden && !p.say); const h = S.hour();
    for (let k = 0; k < 14 && o.length > 1; k++) { const a = pick(o), b = o.find(q => q !== a && len(q.p, a.p) < 16); if (b && !a.crossing) { a.say = { m: pick(h > 18 || h < 5 ? LATE : h < 11 ? GREET : GREET.filter(g => g !== 'Günaydın!')), t: 2.6 }; break; } }
  }

  // Yola bağlı olmayan evlerin çevresinde yaşayanlar
  S.locals = [
    { name: 'Oduncu Hüseyin', role: 'Oduncu', pts: [[570, 118], [545, 122], [525, 108], [556, 98], [566, 150], [590, 158]] },
    { name: 'Nermin Hanım', role: 'Ahşap Köşk sakini', pts: [[130, 602], [165, 640], [180, 625], [128, 625], [148, 598]] },
    { name: 'Bahçıvan Rıza', role: 'Bahçıvan', pts: [[190, 255], [215, 240], [165, 232], [200, 222], [160, 250]] },
    { name: 'Leyla Hanım', role: 'Lacivert Çatılı Köşk sakini', pts: [[205, 1052], [250, 1052], [245, 1032], [215, 1033], [225, 1062]] },
    { name: 'Cem Bey', role: 'Kırmızı Çatılı Köşk sakini', pts: [[1250, 192], [1280, 210], [1300, 198], [1262, 205], [1282, 180]] },
    { name: 'Gezgin Kaan', role: 'Karavancı', pts: [[1012, 178], [1030, 172], [1000, 184], [1035, 162]] },
    { name: 'Gezgin Su', role: 'Karavancı', g: 'f', pts: [[1024, 182], [1008, 184], [1038, 172]] }
  ].map((l, i) => ({ ...l, id: 'y' + i, g: l.g || (/Hanım/.test(l.name) ? 'f' : 'm'), local: true, age: 34 + i * 5, skin: pick(SKIN), hair: pick(HAIR), shirt: SHIRT[i], pants: '#3a3f55', size: 1, pace: 0.7, step: i, p: uv(l.pts[0]), k: 0, rest: i, doing: 'Bahçede oyalanıyor', energy: 80, food: 70, fun: 75, hidden: false }));
  function moveLocal(p, dt) {
    const h = S.hour(); p.hidden = h > 22.5 || h < 6.5;
    if (p.hidden) return;
    if (p.rest > 0) { p.rest -= dt; p.moving = false; return; }
    const q = uv(p.pts[p.k]), d = len(p.p, q), st = 13 * dt;
    if (d < st) { p.p = q; p.k = Math.floor(rnd(p.pts.length)); p.rest = rnd(2, 9); } else { p.moving = true; p.dx = q[0] - p.p[0]; p.p = lerp(p.p, q, st / d); p.step += st * 0.5; }
  }

  // ================= TREN =================
  const rail = S.rail = W.polyPath(C.rail);
  let railX = 0; { let b = 1e9; for (let s = 0; s < rail.L; s += 2) { const d = len(W.at(rail, s).p, XING); if (d < b) { b = d; railX = s; } } }
  S.railX = railX; S.train = null;
  S.callTrain = () => {
    if (S.train) return; const freight = Math.random() < 0.45, n = freight ? 7 : 5, dir = Math.random() < 0.5 ? 1 : -1;
    S.train = { freight, n, dir, LEN: 46, s: dir > 0 ? -20 : rail.L + 20, v: freight ? 66 : 92, colors: Array.from({ length: n }, () => pick(['#d9682f', '#3b78c9', '#5a9c48', '#a43c3c'])) };
    news(freight ? 'Yük treni kuzey hattından geçiyor' : 'Yolcu treni kuzey hattından geçiyor', [347, 308]);
  };
  function moveTrain(dt) {
    const T = S.train; S.gate = 0; if (!T) return;
    T.s += T.v * T.dir * dt; const tail = T.s - T.dir * T.n * T.LEN;
    const lo = Math.min(T.s, tail), hi = Math.max(T.s, tail);
    if (railX > lo - 40 && railX < hi + 30 || (T.dir > 0 ? T.s < railX && railX - T.s < 260 : T.s > railX && T.s - railX < 260)) S.gate = 1;
    if (T.freight && Math.random() < dt * 9) { const q = W.at(rail, T.s - T.dir * 12); if (T.s > 0 && T.s < rail.L - 40) fx({ kind: 'smoke', x: q.p[0], y: q.p[1] * W.K - 20, vx: -T.dir * 5, vy: -9, r: 3, life: 2.4, c: '70,74,84' }); }
    if (tail > rail.L + 60 || (T.dir < 0 && tail < -60)) S.train = null;
  }

  // ================= DENİZ =================
  const quayY = S.quayY = x => { const Q = C.quay; for (let i = 1; i < Q.length; i++) if (x <= Q[i][0]) return Q[i - 1][1] + (Q[i][1] - Q[i - 1][1]) * (x - Q[i - 1][0]) / (Q[i][0] - Q[i - 1][0]); return Q.at(-1)[1]; };
  const seaPt = () => { for (;;) { const x = rnd(980, 1440), y = rnd(860, 1060); if (y > quayY(x) + 85) return uv([x, y]); } };
  S.boats = [0, 1, 2, 3].map(i => ({ type: i < 2 ? 'sail' : i === 2 ? 'fisher' : 'speed', p: seaPt(), to: seaPt(), a: 0, v: [13, 11, 9, 46][i], color: ['#e8473f', '#f3b52c', '#3aa655', '#2f8fd8'][i], name: ['Yelkenli “Poyraz”', 'Yelkenli “Martı”', 'Balıkçı teknesi “Reis”', 'Sürat teknesi'][i], rest: 0 }));
  function moveBoat(b, dt) {
    if (b.rest > 0) { b.rest -= dt; return; }
    const d = len(b.p, b.to); if (d < 24) { b.to = seaPt(); if (b.type === 'fisher') b.rest = rnd(10, 25); if (b.type === 'speed') b.rest = rnd(4, 14); return; }
    let da = Math.atan2(b.to[1] - b.p[1], b.to[0] - b.p[0]) - b.a; da = Math.atan2(Math.sin(da), Math.cos(da));
    b.a += Math.max(-0.7 * dt, Math.min(0.7 * dt, da)); if (b.type === 'speed') b.a += Math.max(-1.2 * dt, Math.min(1.2 * dt, da));
    const n = [b.p[0] + Math.cos(b.a) * b.v * dt, b.p[1] + Math.sin(b.a) * b.v * dt];
    if (n[1] * W.K < quayY(n[0]) + 55) { b.to = seaPt(); b.a += da > 0 ? dt : -dt; n[1] += 12 * dt; }
    b.p = n;
    if (b.v > 30 ? Math.random() < dt * 22 : Math.random() < dt * 3) fx({ kind: 'foam', x: b.p[0] - Math.cos(b.a) * 12, y: (b.p[1] - Math.sin(b.a) * 12) * W.K, r: 1.6, life: 1.6 });
  }
  const shipIn = W.rounded([[1700, 720], [1545, 752], [1352, 832]].map(p => ({ p: uv(p) })), 160);
  const shipOut = W.rounded([[1352, 832], [1290, 866], [1200, 985], [1000, 1180]].map(p => ({ p: uv(p) })), 130);
  S.ship = null; S.cargo = 0;
  S.callShip = () => { if (S.ship) return; S.ship = { phase: 'in', path: shipIn, s: 0, hint: 1, v: 26, load: 8, t: 0, name: pick(['M/V Anadolu', 'M/V Ege Yıldızı', 'M/V Karadeniz']), boxes: Array.from({ length: 8 }, () => pick(['#e2792d', '#3f74c9', '#c43d36', '#4c9d57', '#e8c13c'])) }; news(`${S.ship.name} limana yaklaşıyor`, [1345, 800]); };
  const DOCK = uv([1318, 772]), YARD = uv([1262, 752]);
  S.lift = { p: [...YARD], a: 0, box: null, go: null };
  function moveShip(dt) {
    const s = S.ship, L = S.lift;
    const to = s && s.phase === 'dock' && !L.box && s.load ? DOCK : YARD, d = len(L.p, to);
    if (d > 2) { L.a = Math.atan2(to[1] - L.p[1], to[0] - L.p[0]); L.p = lerp(L.p, to, Math.min(1, 24 * dt / d)); }
    else if (s && s.phase === 'dock' && to === DOCK && s.load) { s.load--; L.box = s.boxes[s.load]; }
    else if (L.box) { L.box = null; S.cargo++; }
    if (!s) return;
    if (s.phase === 'dock') { s.t += dt; if (!s.load && s.t > 10 && !L.box) { s.phase = 'out'; s.path = shipOut; s.s = 0; s.hint = 1; news(`${s.name} yükünü boşalttı, limandan ayrılıyor`, [1345, 800]); } }
    else {
      const left = s.path.L - s.s, v = s.phase === 'in' ? Math.min(s.v, 3 + left * 0.35) : Math.min(s.v, 3 + s.s * 0.3);
      s.s += v * dt; if (left < 1) { if (s.phase === 'in') { s.phase = 'dock'; s.t = 0; } else { S.ship = null; return; } }
    }
    const q = W.at(s.path, s.s, s.hint); s.p = q.p; s.a = q.a; s.hint = q.i;
  }

  // ================= HİPODROM =================
  const T1 = uv(C.track.c1), T2 = uv(C.track.c2), axis = len(T1, T2), ax = [(T2[0] - T1[0]) / axis, (T2[1] - T1[1]) / axis];
  S.lap = r => 2 * axis + 2 * Math.PI * r;
  S.trackAt = (s, r) => {
    const L = S.lap(r); s = ((s % L) + L) % L; const nx = -ax[1], ny = ax[0], b = Math.atan2(ax[1], ax[0]);
    if (s < axis) return { p: [T1[0] + ax[0] * s + nx * r, T1[1] + ax[1] * s + ny * r], a: b };
    s -= axis; if (s < Math.PI * r) { const t = b + Math.PI / 2 - s / r; return { p: [T2[0] + Math.cos(t) * r, T2[1] + Math.sin(t) * r], a: t - Math.PI / 2 }; }
    s -= Math.PI * r; if (s < axis) return { p: [T2[0] - ax[0] * s - nx * r, T2[1] - ax[1] * s - ny * r], a: b + Math.PI };
    s -= axis; const t = b - Math.PI / 2 - s / r; return { p: [T1[0] + Math.cos(t) * r, T1[1] + Math.sin(t) * r], a: t - Math.PI / 2 };
  };
  const HN = ['Rüzgar', 'Yağız', 'Şimşek', 'Bozkır', 'Karayel', 'Altın Yele'], HC = ['#7a4425', '#3a2620', '#a8632f', '#c9b29a', '#23202a', '#8f5a33'];
  S.horses = HN.map((name, i) => ({ name, i, color: HC[i], silk: SHIRT[i], r: 50 + i * 3.4, s: 0, v: 0, gait: i, dist: 0 }));
  S.race = { on: false, start: 0 };
  S.startRace = () => { if (S.race.on) return; S.race = { on: true, start: 4 }; S.horses.forEach(h => { h.s = 0; h.dist = 0; h.v = 0; h.f = rnd(0.94, 1.06); }); news('Hipodromda koşu başlıyor', [310, 435]); };
  function moveHorses(dt) {
    const R = S.race, h = S.hour();
    if (R.on && R.start > 0) { R.start -= dt; return; }
    let win = null;
    S.horses.forEach((H, i) => {
      H.show = R.on || (h > 8 && h < 19 && i < 2);
      if (!H.show) return;
      if (R.on && Math.random() < dt * 0.5) H.f = Math.max(0.88, Math.min(1.12, H.f + rnd(-0.07, 0.07)));
      const v = R.on ? 78 * H.f : 20 + i * 5; H.v += (v - H.v) * Math.min(1, dt * 2); H.s += H.v * dt; H.gait += H.v * dt * 0.2;
      if (R.on) { H.dist += H.v * dt / S.lap(H.r); if (H.dist >= 3 && (!win || H.dist > win.dist)) win = H; if (Math.random() < dt * 7) { const q = S.trackAt(H.s - 8, H.r); fx({ kind: 'smoke', x: q.p[0], y: q.p[1] * W.K, vy: -2, r: 1.4, life: 0.7, c: '214,176,120' }); } }
    });
    if (win) { news(`Koşuyu ${win.name} kazandı!`, [310, 435]); S.race = { on: false }; confetti(395, 335, 40); }
  }

  // ================= STADYUM =================
  const P = C.pitch.map(uv); // üst, sağ, alt, sol
  S.pitchAt = (a, b) => { const u = lerp(P[3], P[0], a), v = lerp(P[2], P[1], a); const q = lerp(u, v, b); return [q[0], q[1] * W.K]; };
  const TEAM = [['Sahilspor', '#e8473f'], ['Tepegücü', '#f4f1ea'], ['Liman FK', '#f3b52c'], ['Demiryolu SK', '#59b6ff']];
  S.match = { on: false, players: [], ball: [0.5, 0.5] };
  S.startMatch = () => {
    if (S.match.on) return; const away = pick(TEAM.slice(1)), form = [[0.04, 0.5], [0.2, 0.2], [0.18, 0.5], [0.2, 0.8], [0.36, 0.3], [0.36, 0.7], [0.46, 0.5]], pl = [];
    form.forEach(f => { pl.push({ side: 0, f, x: f[0], y: f[1] }); pl.push({ side: 1, f: [1 - f[0], f[1]], x: 1 - f[0], y: f[1] }); });
    S.match = { on: true, t: 0, dur: HOUR * 2, home: TEAM[0], away, score: [0, 0], players: pl, ball: [0.5, 0.5], tgt: [0.5, 0.5], own: 2, cel: 0 };
    news(`${TEAM[0][0]} - ${away[0]} maçı başladı`, [1105, 555]);
  };
  function moveMatch(dt) {
    const M = S.match; if (!M.on) return; M.t += dt;
    if (M.cel > 0) { M.cel -= dt; if (M.cel <= 0) { M.ball = [0.5, 0.5]; M.tgt = [0.5, 0.5]; } }
    const bd = Math.hypot(M.tgt[0] - M.ball[0], M.tgt[1] - M.ball[1]), bs = 0.42 * dt;
    if (bd < bs) {
      M.ball = [...M.tgt];
      if (M.shot !== undefined && M.cel <= 0) {
        const sc = M.shot; M.shot = undefined;
        if (Math.random() < 0.3) { M.score[sc]++; M.cel = 4; news(`GOL! ${M.home[0]} ${M.score[0]} - ${M.score[1]} ${M.away[0]}`, [1105, 555]); confetti(1080, 520, 60); }
        else { M.own = sc ? 0 : 1; M.tgt = [sc ? 0.2 : 0.8, rnd(0.2, 0.8)]; }
      } else if (M.cel <= 0 && Math.random() < dt * 1.6) { // pas, top kaybı ya da şut
        let near = M.players[0], nd = 9; for (const p of M.players) { const d = Math.hypot(p.x - M.ball[0], p.y - M.ball[1]); if (d < nd) { nd = d; near = p; } }
        const goalX = near.side ? 0.0 : 1.0;
        if (Math.abs(goalX - near.x) < 0.33 && Math.random() < 0.4) { M.shot = near.side; M.tgt = [goalX, rnd(0.42, 0.58)]; }
        else { const m = pick(M.players.filter(p => p !== near && (p.side === near.side) !== (Math.random() < 0.22))); M.tgt = [m.x, m.y]; }
      }
    } else M.ball = [M.ball[0] + (M.tgt[0] - M.ball[0]) * bs / bd, M.ball[1] + (M.tgt[1] - M.ball[1]) * bs / bd];
    for (const p of M.players) {
      const k = p.f[0] === 0.04 || p.f[0] === 0.96 ? 0.08 : 0.5, chase = Math.hypot(p.x - M.ball[0], p.y - M.ball[1]) < 0.13;
      const tx = chase ? M.ball[0] : p.f[0] + (M.ball[0] - 0.5) * k + Math.sin(M.t * 0.7 + p.f[1] * 9 + p.side) * 0.03, ty = chase ? M.ball[1] : p.f[1] + (M.ball[1] - 0.5) * k * 0.6 + Math.cos(M.t * 0.6 + p.f[0] * 9) * 0.04;
      const d = Math.hypot(tx - p.x, ty - p.y) || 1, s = Math.min(d, (chase ? 0.15 : 0.1) * dt); p.x += (tx - p.x) / d * s; p.y += (ty - p.y) / d * s; p.run = s > 0.02 * dt;
    }
    if (M.t > M.dur) { news(`Maç bitti: ${M.home[0]} ${M.score[0]} - ${M.score[1]} ${M.away[0]}`, [1105, 555]); M.on = false; if (M.score[0] > M.score[1]) S.fireworks(6); }
  }
  function confetti(x, y, n) { for (let i = 0; i < n; i++) fx({ kind: 'conf', x: x + rnd(-40, 40), y: y + rnd(-10, 10), vx: rnd(-12, 12), vy: rnd(-34, -8), g: 26, r: 1.3, life: rnd(1.5, 3), c: pick(SHIRT) }); }
  let shells = 0, shellT = 0; S.fireworks = (n = 14) => { shells += n; };
  function moveFireworks(dt) {
    if (!shells || (shellT -= dt) > 0) return; shells--; shellT = rnd(0.25, 0.8);
    const x = rnd(1080, 1400), y = rnd(600, 760), c = pick(['255,90,90', '255,210,90', '110,220,255', '190,130,255', '130,255,150']);
    for (let i = 0; i < 46; i++) { const a = i / 46 * 6.283, v = rnd(26, 46); fx({ kind: 'spark', x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: 16, r: 1.5, life: rnd(0.9, 1.6), c }); }
  }

  // ================= HELİKOPTER, KUŞLAR =================
  S.heli = null; const PAD = [492, 424];
  S.callHeli = () => { if (S.heli) return; S.heli = { x: 1560, y: 300, z: 90, phase: 'in', t: 0, a: Math.PI }; news('Ambulans helikopter hastaneye iniyor', PAD); };
  function moveHeli(dt) {
    const H = S.heli; if (!H) return; H.spin = (H.spin || 0) + dt * (H.phase === 'land' && H.t > 2 ? 8 : 34);
    if (H.phase === 'land') { H.t += dt; if (H.t > 9) H.phase = 'out'; return; }
    const tx = H.phase === 'in' ? PAD[0] : -200, ty = H.phase === 'in' ? PAD[1] : 120, dx = tx - H.x, dy = ty - H.y, d = Math.hypot(dx, dy);
    H.a = Math.atan2(dy / W.K, dx); const near = H.phase === 'in' ? d : Math.hypot(H.x - PAD[0], H.y - PAD[1]);
    const v = Math.min(95, 8 + near * 0.6) * dt; H.z = Math.min(90, Math.max(0, near - 12) * 0.6);
    if (d < 2 && H.phase === 'in') { H.phase = 'land'; H.t = 0; H.z = 0; H.x = tx; H.y = ty; } else { H.x += dx / d * v; H.y += dy / d * v; }
    if (H.x < -150) S.heli = null;
  }
  S.birds = Array.from({ length: 20 }, (_, i) => ({ f: i < 9 ? 0 : i < 15 ? 1 : 2, ph: rnd(6.28), r: rnd(18, 70), sp: rnd(0.16, 0.3), k: rnd(6), h: rnd(40, 75) }));

  // ================= HAVA =================
  let weatherT = 9 * HOUR;
  S.setWeather = w => { S.weather = w; weatherT = rnd(4, 8) * HOUR; news({ acik: 'Hava açıldı', yagmur: 'Yağmur başladı', kar: 'Kar yağıyor' }[w]); };
  function weather(dt) {
    if ((weatherT -= dt) < 0) S.setWeather(S.weather === 'acik' ? (Math.random() < 0.6 ? 'yagmur' : 'kar') : 'acik');
    S.rain += ((S.weather === 'yagmur' ? 1 : 0) - S.rain) * Math.min(1, dt * 0.35); S.snow += ((S.weather === 'kar' ? 1 : 0) - S.snow) * Math.min(1, dt * 0.35);
  }

  // ================= DÖNGÜ =================
  let spawnT = 0, lotT = 0, prevH = 8;
  const at = (h, a) => (prevH < a && h >= a);
  S.step = dt => {
    S.t += dt; const h = S.hour(); S.day = Math.floor(S.t / HOUR / 24) + 1;
    if (h !== prevH && Math.abs(h - prevH) < 2) {
      for (const a of [6.5, 9.2, 12, 15, 18, 21, 23.4]) if (at(h, a)) S.callTrain();
      for (const a of [9, 14.5, 20.5]) if (at(h, a)) S.callShip();
      for (const a of [13.5, 16, 18]) if (at(h, a)) S.startRace();
      if (at(h, 19.5)) S.startMatch(); if (at(h, 10.4) || at(h, 22.3)) S.callAmbulance(); if (at(h, 11.3) || at(h, 17.2)) S.callHeli();
      if (at(h, 15.6) && S.day % 2) S.startFire();
    } prevH = h;
    weather(dt);
    if ((spawnT -= dt) < 0) { spawnT = rnd(0.4, 1.3); spawnTraffic(); }
    if ((lotT -= dt) < 0) { lotT = rnd(2, 5); leaveLot(); }
    for (const c of [...S.cars]) {
      if (!c.done) { moveCar(c, dt); continue; }
      if (c.slot) { c.slot.car = { type: c.type, color: c.color }; gone(c); } else if (c.svc) serviceDone(c, dt); else gone(c);
    }
    for (const p of S.people) movePerson(p, dt); for (const p of S.locals) moveLocal(p, dt); meet(dt);
    moveTrain(dt); moveShip(dt); S.boats.forEach(b => moveBoat(b, dt)); moveHorses(dt); moveMatch(dt); moveHeli(dt); moveFireworks(dt);
    for (const f of S.fires) {
      f.age += dt; if (!f.spray) f.power = Math.min(1, f.power + dt * 0.05);
      const [x, y] = f.b.roof, w = (f.b.box[2] - f.b.box[0]) * 0.28;
      if (Math.random() < dt * 40 * f.power) fx({ kind: 'fire', x: x + rnd(-w, w), y: y + rnd(-3, 5), vy: rnd(-26, -12), r: rnd(2, 4.4), life: rnd(0.4, 0.9) });
      if (Math.random() < dt * 14) fx({ kind: 'smoke', x: x + rnd(-w, w) * 0.6, y: y - 6, vx: 7, vy: -16, r: 4, life: 3.4, c: f.spray ? '190,195,205' : '50,50,58' });
      if (f.spray) for (let i = 0; i < 3; i++) if (Math.random() < dt * 40) { const c = f.spray, T = 0.8, x0 = c.x, y0 = c.y - 14; fx({ kind: 'water', x: x0, y: y0, vx: (x - x0) / T + rnd(-5, 5), vy: (y - y0) / T - 45 * T, g: 90, r: 1.1, life: T }); }
      if (f.age > HOUR * 6) S.fires = [];
    }
    if (Math.random() < dt * 5) { const s = pick(C.smoke); fx({ kind: 'smoke', x: s[0] + rnd(-1, 1), y: s[1], vx: 4 * S.wind, vy: -8, r: 1.6, life: 3.2, c: '205,208,216' }); }
    for (const f of C.fountains) if (Math.random() < dt * 34) fx({ kind: 'water', x: f[0], y: f[1] - 6, vx: rnd(-9, 9), vy: rnd(-22, -13), g: 52, r: 0.8, life: 0.75 });
    for (let i = S.fx.length - 1; i >= 0; i--) { const q = S.fx[i]; q.age += dt; if (q.age > q.life) { S.fx.splice(i, 1); continue; } q.vy += q.g * dt; q.x += q.vx * dt; q.y += q.vy * dt; }
  };
  // Herkesi o saatte olması gereken yere yerleştirir; bir kısmı yolda yakalanır
  function settle() {
    for (const p of S.people) {
      const d = decide(p); p.crossing = false; p.goal = null;
      if (p.where.w !== undefined && Math.random() < 0.28 && d.doing !== 'Uyuyor') { p.state = 'in'; send(p, d); continue; }
      p.where.people.delete(p); p.where = d.to; d.to.people.add(p); p.doing = d.doing; p.until = S.t + rnd(0.1, 1) * d.hours * HOUR;
      p.state = d.to.kind === 'spot' ? 'spot' : 'in'; p.hidden = p.state === 'in'; p.moving = false; if (!p.hidden) p.p = spotPoint(d.to);
    }
  }
  S.jump = h => { let d = h - S.hour(); if (d < 0) d += 24; S.t += d * HOUR; prevH = S.hour(); settle(); };
  S.init = h => {
    S.t = (h ?? 8) * HOUR - 35; if (S.t < 0) S.t += 24 * HOUR; prevH = S.hour(); for (let i = 0; i < 120; i++) S.people.push(born(i));
    // Şehir boş başlamasın: herkes o saatte olması gereken yere yakın dursun
    settle();
    service(); slots.forEach(s => { if (Math.random() < 0.3) s.car = { type: pick(['sedan', 'suv', 'hatch']), color: pick(PAINT) }; });
    for (let i = 0; i < 700; i++) S.step(0.05);
    S.feed.length = 0; news('Sahilkent’e hoş geldin', [730, 540]);
  };
})();
