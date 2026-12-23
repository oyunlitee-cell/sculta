// Harita geometrisi, yol ağı, kaldırım ağı ve yol bulma.
// "uv" uzayı: x aynı, dikey eksen izometrik ezilmeden kurtarılmış (v = y / k).
// Açı ve mesafe hesapları hep burada yapılır, ekrana çizerken geri ezilir.
(() => {
  const C = window.CITY, K = C.k;
  const uv = p => [p[0], p[1] / K], xy = p => [p[0], p[1] * K];
  const len = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
  const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  const LANE = { hwy: 18, road: 9, dirt: 4, lot: 1 };      // sağ şeridin eksene uzaklığı
  const WALK = { hwy: 42, road: 25, dirt: 6, lot: 24 };    // kaldırımın eksene uzaklığı

  const node = {};
  for (const n in C.nodes) node[n] = { id: n, p: uv(C.nodes[n]), out: [], hwy: false };
  const edges = C.edges.map(([a, b, type, mid], i) => {
    const pts = [node[a].p, ...(mid || []).map(uv), node[b].p];
    let L = 0; for (let j = 1; j < pts.length; j++) L += len(pts[j - 1], pts[j]);
    const e = { i, a, b, type, pts, L };
    node[a].out.push({ e, to: b }); node[b].out.push({ e, to: a });
    if (type === 'hwy') node[a].hwy = node[b].hwy = true;
    return e;
  });

  function dijkstra(adj, from, to) {
    const D = new Map([[from, 0]]), prev = new Map(), done = new Set();
    for (;;) {
      let u = null, best = 1e18;
      for (const [k, d] of D) if (!done.has(k) && d < best) { best = d; u = k; }
      if (u === null) return null;
      if (u === to) break;
      done.add(u);
      for (const l of adj(u)) {
        const d = best + l.w;
        if (d < (D.get(l.to) ?? 1e18)) { D.set(l.to, d); prev.set(l.to, u); }
      }
    }
    const r = [to]; while (r[0] !== from) r.unshift(prev.get(r[0]));
    return r;
  }
  const COST = { hwy: 0.7, road: 1, dirt: 1.6, lot: 3 };
  const roadAdj = u => node[u].out.map(o => ({ to: o.to, w: o.e.L * COST[o.e.type] }));

  // Bir noktaya en yakın yol kenarı: {e, t(uzunluk), d}
  function nearestOnRoad(p, types) {
    let best = { d: 1e9 };
    for (const e of edges) {
      if (types && !types.includes(e.type)) continue;
      let acc = 0;
      for (let j = 1; j < e.pts.length; j++) {
        const a = e.pts[j - 1], b = e.pts[j], L = len(a, b);
        const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / (L * L)));
        const d = len(p, lerp(a, b, t));
        if (d < best.d) best = { d, e, t: acc + t * L };
        acc += L;
      }
    }
    return best;
  }
  // e kenarının [t0, t1] parçası; t0 > t1 ise ters yönde
  function slice(e, t0, t1) {
    const rev = t0 > t1, lo = Math.min(t0, t1), hi = Math.max(t0, t1), out = [];
    let acc = 0;
    for (let j = 1; j < e.pts.length; j++) {
      const a = e.pts[j - 1], b = e.pts[j], L = len(a, b);
      if (acc + L >= lo && acc <= hi) {
        const s = Math.max(0, (lo - acc) / L), f = Math.min(1, (hi - acc) / L);
        if (!out.length) out.push(lerp(a, b, s));
        out.push(lerp(a, b, f));
      }
      acc += L;
    }
    return rev ? out.reverse() : out;
  }

  // Konum: düğüm adı ya da {e, t}. Araç için şeritli ve köşeleri yuvarlanmış yol üretir.
  function carPath(from, to, lane = 0, pre, post) {
    const ends = q => typeof q === 'string' ? [[q, 0]] : [[q.e.a, q.t], [q.e.b, q.e.L - q.t]];
    let best = null;
    for (const [a, da] of ends(from)) for (const [b, db] of ends(to)) {
      const ns = dijkstra(roadAdj, a, b); if (!ns) continue;
      let w = da + db;
      for (let i = 1; i < ns.length; i++) w += link(ns[i - 1], ns[i]).w;
      // aynı kenara geri dönüp U dönüşü yapma
      if (typeof from !== 'string' && ns[1] && link(ns[0], ns[1]).e === from.e) w += 5000;
      if (typeof to !== 'string' && ns.length > 1 && link(ns.at(-2), ns.at(-1)).e === to.e) w += 5000;
      if (!best || w < best.w) best = { w, ns };
    }
    if (!best) return null;
    const ns = best.ns, C0 = []; // {p, type, n}
    const push = (pts, type) => pts.forEach((p, i) => {
      if (i === 0 && C0.length) { C0.at(-1).type = type; return; }
      C0.push({ p, type });
    });
    if (typeof from !== 'string') push(slice(from.e, from.t, from.e.a === ns[0] ? 0 : from.e.L), from.e.type);
    else C0.push({ p: node[from].p, type: 'road' });
    C0.at(-1).n = ns[0];
    for (let i = 1; i < ns.length; i++) {
      const e = link(ns[i - 1], ns[i]).e;
      push(e.a === ns[i - 1] ? e.pts : [...e.pts].reverse(), e.type);
      C0.at(-1).n = ns[i];
    }
    if (typeof to !== 'string') push(slice(to.e, to.e.a === ns.at(-1) ? 0 : to.e.L, to.t), to.e.type);
    const q = C0.filter((c, i) => !i || len(c.p, C0[i - 1].p) > 0.5 || (C0[i - 1].n = C0[i - 1].n || c.n, C0[i - 1].type = c.type, false));
    if (q.length < 2) return null;
    const off = [], dir = [];
    for (let i = 0; i < q.length - 1; i++) {
      const a = q[i].p, b = q[i + 1].p, L = len(a, b);
      dir.push([(b[0] - a[0]) / L, (b[1] - a[1]) / L]);
      off.push(LANE[q[i].type] + (q[i].type === 'hwy' ? lane : 0));
    }
    const pts = q.map((c, i) => ({ p: corner(c.p, dir[i - 1] || dir[i], dir[i] || dir[i - 1], off[i - 1] ?? off[i], off[i] ?? off[i - 1]), n: c.n, type: c.type }));
    if (pre) pts.unshift({ p: pre, type: 'lot' });
    if (post) { pts.push({ p: post, type: 'lot' }); }
    return rounded(pts, 15);
  }
  const link = (a, b) => { const o = node[a].out.find(o => o.to === b); return { e: o.e, w: o.e.L * COST[o.e.type] }; };

  // İki komşu parçanın sağa kaydırılmış doğrularının kesişimi
  function corner(p, d1, d2, o1, o2) {
    const n1 = [-d1[1], d1[0]], n2 = [-d2[1], d2[0]], cr = d1[0] * d2[1] - d1[1] * d2[0];
    const a = [p[0] + n1[0] * o1, p[1] + n1[1] * o1], b = [p[0] + n2[0] * o2, p[1] + n2[1] * o2];
    if (Math.abs(cr) < 0.12) return lerp(a, b, 0.5);
    const t = ((b[0] - a[0]) * d2[1] - (b[1] - a[1]) * d2[0]) / cr, r = [a[0] + d1[0] * t, a[1] + d1[1] * t];
    return len(r, p) > 75 ? lerp(a, b, 0.5) : r;
  }
  function rounded(q, R) {
    const P = [], types = [], marks = [];
    let S = 0;
    const add = (p, type) => { if (P.length) { const d = len(P.at(-1), p); if (d < 0.01) return; S += d; } P.push(p); P.at(-1).s = S; types.push(type); };
    q.forEach((c, i) => {
      if (!i || i === q.length - 1) { add([...c.p], c.type); if (c.n) marks.push({ n: c.n, s: S }); return; }
      const a = q[i - 1].p, b = q[i + 1].p, r = Math.min(R, len(a, c.p) / 2, len(b, c.p) / 2);
      const s = lerp(c.p, a, r / (len(a, c.p) || 1)), e = lerp(c.p, b, r / (len(b, c.p) || 1));
      const s0 = S;
      for (let j = 0; j <= 6; j++) { const t = j / 6; add(lerp(lerp(s, c.p, t), lerp(c.p, e, t), t), j < 3 ? q[i - 1].type : c.type); }
      if (c.n) marks.push({ n: c.n, s: (Math.max(s0, P[Math.max(0, P.length - 7)].s) + S) / 2 });
    });
    return { P, types, marks, L: S };
  }
  function at(path, s, hint = 1) {
    const P = path.P; s = Math.max(0, Math.min(path.L, s));
    let i = Math.max(1, Math.min(hint, P.length - 1));
    while (i > 1 && P[i - 1].s > s) i--;
    while (i < P.length - 1 && P[i].s < s) i++;
    const a = P[i - 1], b = P[i], t = (s - a.s) / ((b.s - a.s) || 1);
    return { p: lerp(a, b, t), a: Math.atan2(b[1] - a[1], b[0] - a[0]), i, type: path.types[i - 1] };
  }

  // ---- Kaldırım ağı: her yolun iki yanı + kavşak köşeleri + yaya geçitleri
  const wn = [], wAdj = [];
  const addW = p => (wn.push(p), wAdj.push([]), wn.length - 1);
  const linkW = (a, b, cross) => {
    const w = len(wn[a], wn[b]) * (cross === 'hwy' ? 2.2 : cross ? 1.3 : 1);
    wAdj[a].push({ to: b, w, cross }); wAdj[b].push({ to: a, w, cross });
  };
  const sideEnds = new Map(); // kenar|düğüm|yan -> kaldırım düğümü
  for (const id in node) {
    const n = node[id];
    const arms = n.out.map(o => {
      const q = o.e.a === id ? o.e.pts[1] : o.e.pts.at(-2), L = len(n.p, q);
      const d = [(q[0] - n.p[0]) / L, (q[1] - n.p[1]) / L];
      return { o, d, ang: Math.atan2(d[1], d[0]) };
    }).sort((a, b) => a.ang - b.ang);
    const cs = arms.map((A, i) => { // A'nın sağı ile bir sonrakinin solu arasındaki köşe
      const B = arms[(i + 1) % arms.length], wa = WALK[A.o.e.type], wb = WALK[B.o.e.type];
      if (arms.length === 1) return [n.p[0] - A.d[1] * wa, n.p[1] + A.d[0] * wa];
      return corner(n.p, [-A.d[0], -A.d[1]], B.d, -wa, -wb);
    });
    if (arms.length === 1) {
      const A = arms[0], w = WALK[A.o.e.type];
      const r = addW([n.p[0] - A.d[1] * w, n.p[1] + A.d[0] * w]), l = addW([n.p[0] + A.d[1] * w, n.p[1] - A.d[0] * w]);
      sideEnds.set(A.o.e.i + id + 'R', r); sideEnds.set(A.o.e.i + id + 'L', l);
      linkW(r, l, A.o.e.type === 'dirt' ? null : A.o.e.type);
    } else {
      const ids = cs.map(addW);
      arms.forEach((A, i) => {
        const r = ids[i], l = ids[(i - 1 + ids.length) % ids.length];
        sideEnds.set(A.o.e.i + id + 'R', r); sideEnds.set(A.o.e.i + id + 'L', l);
        if (r !== l) linkW(r, l, A.o.e.type === 'dirt' ? null : A.o.e.type);
      });
    }
  }
  for (const e of edges) for (const side of [1, -1]) {
    const w = WALK[e.type] * side;
    let prev = sideEnds.get(e.i + e.a + (side > 0 ? 'R' : 'L'));
    for (let j = 1; j < e.pts.length - 1; j++) {
      const a = e.pts[j - 1], b = e.pts[j], c = e.pts[j + 1], l1 = len(a, b), l2 = len(b, c);
      const cur = addW(corner(b, [(b[0] - a[0]) / l1, (b[1] - a[1]) / l1], [(c[0] - b[0]) / l2, (c[1] - b[1]) / l2], w, w));
      linkW(prev, cur); prev = cur;
    }
    linkW(prev, sideEnds.get(e.i + e.b + (side > 0 ? 'L' : 'R')));
  }
  // Kapı/mekan noktasını en yakın kaldırıma bağlar
  function attach(p) {
    let best = { d: 1e9 };
    for (let a = 0; a < wn.length; a++) for (const l of wAdj[a]) {
      if (l.to < a || l.cross || l.door) continue;
      const A = wn[a], B = wn[l.to], L = len(A, B) || 1;
      const t = Math.max(0, Math.min(1, ((p[0] - A[0]) * (B[0] - A[0]) + (p[1] - A[1]) * (B[1] - A[1])) / (L * L)));
      const q = lerp(A, B, t), d = len(p, q);
      if (d < best.d) best = { d, a, b: l.to, q };
    }
    const m = addW(best.q);
    const drop = (x, y) => { wAdj[x].splice(wAdj[x].findIndex(l => l.to === y && !l.cross), 1); };
    drop(best.a, best.b); drop(best.b, best.a);
    linkW(best.a, m); linkW(m, best.b);
    const door = addW(p);
    wAdj[door].push({ to: m, w: best.d, door: true }); wAdj[m].push({ to: door, w: best.d + 400, door: true });
    return door;
  }
  const cache = new Map();
  function walk(from, to) {
    const k = from * 4096 + to; if (cache.has(k)) return cache.get(k);
    const r = dijkstra(u => wAdj[u], from, to);
    const path = r && r.map((n, i) => ({ p: wn[n], cross: i ? wAdj[r[i - 1]].find(l => l.to === n).cross : null }));
    if (cache.size > 6000) cache.clear();
    cache.set(k, path); return path;
  }

  // ---- Binalar
  const places = {};
  const inside = (P, x, y) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > y) !== (P[j][1] > y) && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };
  C.buildings.forEach((b, i) => {
    b.i = i; b.poly = [...b.base, ...b.top]; b.people = new Set();
    const X = b.poly.map(p => p[0]), Y = b.poly.map(p => p[1]);
    b.box = [Math.min(...X), Math.min(...Y), Math.max(...X), Math.max(...Y)];
    b.c = [(b.box[0] + b.box[2]) / 2, (b.box[1] + b.box[3]) / 2];
    b.roof = [b.c[0], b.box[1] + (b.box[3] - b.box[1]) * 0.28];
    b.path = new Path2D('M' + b.poly.map(p => p.join(' ')).join('L') + 'Z');
    // zemin çizgisi: bunun üstünde kalan nesne binanın arkasındadır
    b.front = x => { const B = b.base; if (x <= B[1][0]) return B[0][1] + (B[1][1] - B[0][1]) * (x - B[0][0]) / (B[1][0] - B[0][0]); return B[1][1] + (B[2][1] - B[1][1]) * (x - B[1][0]) / (B[2][0] - B[1][0]); };
    if (b.door || b.gate) {
      b.doorUV = b.door ? uv(b.door) : node[b.gate].p;
      b.w = attach(b.doorUV);
      b.curb = nearestOnRoad(b.doorUV, ['road', 'hwy', 'dirt']);
    }
    places[b.id] = b;
  });
  C.spots.forEach(s => { s.w = attach(uv(s.via)); s.kind = 'spot'; s.people = new Set(); s.uv = s.pts.map(uv); places[s.id] = s; });

  // Ekran noktası bir binanın arkasında mı?
  const behind = (x, y) => C.buildings.some(b => x > b.box[0] && x < b.box[2] && y > b.box[1] && y < b.front(x) && inside(b.poly, x, y));

  function polyPath(pts) { const P = pts.map(uv); let s = 0; P.forEach((p, i) => { if (i) s += len(P[i - 1], p); p.s = s; }); return { P, types: P.map(() => 'rail'), marks: [], L: s }; }
  window.World = { K, uv, xy, len, lerp, node, edges, carPath, nearestOnRoad, slice, at, walk, wn, wAdj, places, inside, behind, polyPath, rounded };
})();
