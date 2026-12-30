// M1 testleri: özgün izometrik harita korunur; aletler kendi iş genişliğinde çalışır.
// Çalıştırma: node M1.test.mjs
import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';

const html = fs.readFileSync(new URL('./M1.html', import.meta.url), 'utf8');
const near = (a, b, eps = 1e-6) => Math.abs(a - b) <= eps;
let passed = 0;
function check(name, fn) { fn(); passed++; console.log('PASS', name); }
function sliceFn(startMarker, endMarker) {
  const a = html.indexOf(startMarker), b = html.indexOf(endMarker, a);
  assert.ok(a >= 0 && b > a, `function slice bulunamadı: ${startMarker}`);
  return html.slice(a, b);
}

check('module syntax', () => {
  const m = html.match(/<script type="module">([\s\S]*)<\/script>/);
  assert.ok(m, 'module script bulunamadı');
  new vm.Script(m[1]);
});

// --- Özgün izometrik harita geri yüklendi (eksenli kare yok) ---
check('isometric map restored: rotated mapOff, diamond grass, original clamps', () => {
  assert.ok(!html.includes('PLOT_MIN'));
  assert.ok(html.includes('function mapOff(x,z){ let e=99.5*0.4472136; return Math.abs(x-z)>e||x+z<-e||x+z>e+200*0.4472136; }'));
  assert.ok(html.includes('for(let m=-99;m<=199;m++) for(let n=-99;n<=199;n++)'));
  assert.ok(html.includes('if(Math.abs(m-n)>99||m+n<-99||m+n>299) continue;'));
  assert.ok(html.includes('uv.push((px-pz)/Math.SQRT2/11,-(px+pz)/Math.SQRT2/11)'));
  assert.ok(!html.includes('for(let m=0;m<302;m++)'));
  assert.equal(html.split('-46,91').length - 1, 4);
  assert.equal(html.split('-60,90').length - 1, 2);
  assert.ok(html.includes('Math.abs(x-z)+r*1.2-100*MAP_D'));
  assert.ok(html.includes('x+z+r*1.2-300*MAP_D'));
});

const d = 0.4472136, e = 99.5 * d;
const mapOff = new Function(sliceFn('function mapOff(x,z)', 'function mapBlocked') + ';return mapOff;')();
check('isometric plot corners inside, just outside blocked', () => {
  const umin = -e + 0.5, umax = e + 200 * d - 0.5, vmax = e - 0.5; // (u=x+z, v=x-z) köşelerin hemen içi
  for (const [u, v] of [[umin, -vmax], [umin, vmax], [umax, -vmax], [umax, vmax]])
    assert.equal(mapOff((u + v) / 2, (u - v) / 2), false, `corner u=${u},v=${v}`);
  assert.equal(mapOff(22.36, 22.36), false);      // merkez içeride
  assert.equal(mapOff(0, -60), true);             // v sınırı dışı
  assert.equal(mapOff(80, 80), true);             // u sınırı dışı
});

// --- Pulluk: alet ekseninde, ölçekli ---
function makePlowHit(scale) {
  return new Function('mapOff', '_e', sliceFn('function plowHit(x,z,u,yaw)', '\nvar MAP_SOLID') + ';return plowHit;')(mapOff, scale);
}
check('plowHit is tool-axis aligned and scaled by _e', () => {
  const hit = makePlowHit(0.85), u = { x: 22.36, z: 22.36 };
  assert.ok(hit(22.36 + 0.15, 22.36, u, 0));
  assert.ok(!hit(22.36 + 0.16, 22.36, u, 0));
  assert.ok(hit(22.36, 22.36 + 0.28, u, 0));
  assert.ok(!hit(22.36, 22.36 + 0.30, u, 0));
  assert.ok(hit(22.36, 22.36 - 0.15, u, Math.PI / 2));
  assert.ok(!hit(22.36, 22.36 + 0.28, u, Math.PI / 2));
  assert.ok(!hit(-100, 0, u, 0)); // harita dışı asla çalışmaz
});
check('plow operation uses plowHit (no world-axis .34/.20 thresholds left)', () => {
  assert.ok(html.includes('plowHit(x,U,u,ns.rotation.y)'));
  assert.ok(html.includes('plowHit(P.x,P.z,u,ns.rotation.y)'));
  assert.ok(html.includes('plowHit(YA[E*2],YA[E*2+1],u,ns.rotation.y)'));
  assert.ok(!html.includes('Math.abs(x-u.x)<.34'));
  assert.ok(near((0.25 + 0.18) - (-0.40 - 0.18), 1.01, 1e-9)); // bıçak merkezleri + yarı genişlik
});

// --- Biçerdöver: tabla görseli 3.20 m, biçme genişliği her ölçekte eşit ---
check('combine header width matches cutting width at every scale', () => {
  assert.ok(html.includes('Ce(i,3.2,.6,.12'));
  assert.ok(html.includes('Math.abs(p)<1.6*Hn&&f>1*Hn&&f<2.15*Hn'));
  assert.ok(html.includes('Math.abs(v)<1.6*a&&C>1*a&&C<2.15*a&&(gn[D]=2'));
  for (const s of [1, 1.25, 1.5]) assert.ok(near(2 * 1.6 * s, 3.2 * s));
});

// --- Mibzer: 3.12 m çerçeve genişliği (değiştirilmedi) ---
check('seeder width 3.12*_e', () => {
  assert.ok(html.includes('Math.abs(v)<1.56*h'));
  assert.ok(html.includes('for(let i of[-1.56,1.56])'));
  for (const s of [0.7, 0.85, 1]) assert.ok(near(2 * 1.56 * s, 3.12 * s));
});

// --- Kültivatör: çift ölçek yok, kanatlar açıkken 3.06 m ---
check('cultivator hit uses unscaled local metres and full wing width', () => {
  assert.ok(html.includes('CU.fold<0.05?1.53:0.74'));
  assert.ok(html.includes('Math.abs(p.x)<half&&p.z>-0.25&&p.z<1.35'));
  assert.ok(!html.includes('half*_e'));
  assert.ok(near(2 * 1.53, 3.06));
  assert.ok(near(2 * 0.74, 1.48));
});

// --- Tüm fonksiyonlar bağlı ---
check('all tool functions are present and wired', () => {
  for (const id of ['rearPlow', 'rearSeeder', 'rearCrate', 'rearCulti', 'cultiFold', 'rearToggle', 'reset', 'export'])
    assert.ok(html.includes(`id="${id}"`), id);
  for (const k of ['header', 'thresher', 'pipe', 'unload', 'lights', 'night', 'lift'])
    assert.ok(html.includes(`data-k="${k}"`), k);
  for (const code of ['KeyQ', 'KeyE', 'KeyF', 'KeyG', 'KeyL', 'KeyN', 'KeyH', 'KeyC', 'KeyK', 'KeyR', 'KeyV'])
    assert.ok(html.includes(code), code);
  assert.ok(html.includes('gt.reel.rotation.x+=F.spin*n'));
  assert.ok(html.includes('gt.auger.rotation.x+=F.spin*2*n'));
  assert.ok(html.includes('gt.pipe.rotation.y='));
  assert.ok(html.includes('CU.wings'));
  assert.ok(html.includes('lo.forEach(a=>{a.g.rotation.x-=et.speed*n/(a.r*_e)})'));
});

// --- Özel assetler: dosyalar var, metre ölçeği doğru, iş genişlikleri ---
function glbSize(buf) {
  const ln = buf.readUInt32LE(12); const js = JSON.parse(buf.subarray(20, 20 + ln).toString());
  const mul = (A, B) => { const C = new Array(16).fill(0); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += A[k * 4 + r] * B[c * 4 + k]; C[c * 4 + r] = s; } return C; };
  const comp = n => {
    if (n.matrix) return n.matrix;
    const t = n.translation || [0, 0, 0], q = n.rotation || [0, 0, 0, 1], sc = n.scale || [1, 1, 1];
    const [x, y, z, w] = q;
    const R = [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w), 0, 2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w), 0, 2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y), 0, 0, 0, 0, 1];
    const M = new Array(16).fill(0);
    for (let c = 0; c < 3; c++) for (let r = 0; r < 3; r++) M[c * 4 + r] = R[c * 4 + r] * sc[c];
    M[12] = t[0]; M[13] = t[1]; M[14] = t[2]; M[15] = 1; return M;
  };
  const apply = (M, p) => [M[0] * p[0] + M[4] * p[1] + M[8] * p[2] + M[12], M[1] * p[0] + M[5] * p[1] + M[9] * p[2] + M[13], M[2] * p[0] + M[6] * p[1] + M[10] * p[2] + M[14]];
  const world = {};
  const trav = (i, P) => { const M = mul(P, comp(js.nodes[i])); world[i] = M; (js.nodes[i].children || []).forEach(c => trav(c, M)); };
  js.scenes[js.scene || 0].nodes.forEach(r => trav(r, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]));
  const mn = [1e18, 1e18, 1e18], mx = [-1e18, -1e18, -1e18];
  js.nodes.forEach((n, i) => {
    if (n.mesh == null) return;
    for (const pr of js.meshes[n.mesh].primitives) {
      const a = js.accessors[pr.attributes.POSITION];
      for (const x of [a.min[0], a.max[0]]) for (const y of [a.min[1], a.max[1]]) for (const z of [a.min[2], a.max[2]]) {
        const p = apply(world[i], [x, y, z]);
        for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], p[k]); mx[k] = Math.max(mx[k], p[k]); }
      }
    }
  });
  return [mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]];
}
function defsIn(txt) {
  const out = {}; const re = /\{id:'([^']+)',file:'([^']+)'[^}]*?s:([0-9.]+)(?:,workW:([0-9.]+))?/g; let m;
  while ((m = re.exec(txt))) out[m[1]] = { file: m[2], s: parseFloat(m[3]), workW: m[4] ? parseFloat(m[4]) : 0 };
  return out;
}
const AV = defsIn(html.slice(html.indexOf('var AV_DEFS'), html.indexOf('var AI_DEFS')));
const AI = defsIn(html.slice(html.indexOf('var AI_DEFS'), html.indexOf('Object.assign(gw')));

check('özel asset GLB dosyaları var ve metre ölçeğinde', () => {
  const expectH = { tahil: 2.30, misir: 2.45, pamuk: 3.08, silaj: 3.49 }; // yerleşik biçerdöver boyu 5.94m'ye ölçekli
  for (const [id, d] of Object.entries(AV)) {
    const buf = fs.readFileSync(new URL('./m1-assets/' + d.file, import.meta.url));
    assert.equal(buf.subarray(0, 4).toString(), 'glTF', d.file);
    const sz = glbSize(buf).map(v => v * d.s);
    if (expectH[id]) assert.ok(Math.abs(sz[1] - expectH[id]) < 0.12, `${id} yükseklik ${sz[1]}`);
    if (id === 'traktorA') assert.ok(Math.abs(sz[0] - 2.30) < 0.08, `traktor genişlik ${sz[0]}`);
    if (d.workW > 0) assert.ok(Math.abs(sz[2] - d.workW) < 0.15, `${id} tabla ${sz[2]} != ${d.workW}`);
  }
  const expW = { pullukA: 2.05, mibzerA: 3.63, kultivatorA: 3.21, dipkazan: 4.49, diskaro: 2.49, rotovator: 2.97, gubre: 2.34, ilac: 12.18, baler: 2.90 };
  for (const [id, d] of Object.entries(AI)) {
    const buf = fs.readFileSync(new URL('./m1-assets/' + d.file, import.meta.url));
    assert.equal(buf.subarray(0, 4).toString(), 'glTF', d.file);
    const raw = glbSize(buf); const wdt = (id === 'baler' ? raw[2] : raw[0]) * d.s;
    assert.ok(Math.abs(wdt - expW[id]) < 0.09, `${id} genişlik ${wdt} != ${expW[id]}`);
    if (id !== 'gubre') assert.ok(d.workW <= wdt + 0.01, `${id} iş genişliği alet genişliğini aşıyor`);
  }
  // üretim istasyonları (binalar): dosya var, küçük, klipli (gerçek metre boyutu harness'ta Box3 ile ölçülür)
  const btxt = html.slice(html.indexOf('var BUILDING_DEFS'), html.indexOf('];', html.indexOf('var BUILDING_DEFS')));
  const bids = [...btxt.matchAll(/\{id:'([^']+)',file:'([^']+)'\}/g)];
  assert.equal(bids.length, 17, 'bina tanımı sayısı ' + bids.length);
  for (const m of bids) {
    const buf = fs.readFileSync(new URL('./m1-assets/' + m[2], import.meta.url));
    assert.equal(buf.subarray(0, 4).toString(), 'glTF', m[2]);
    assert.ok(buf.length < 2000000, m[2] + ' çok büyük: ' + buf.length);
    const jlen = buf.readUInt32LE(12);
    const j = JSON.parse(buf.subarray(20, 20 + jlen).toString());
    assert.ok((j.animations || []).some(a => /uretiyor|uretim/i.test(a.name)), m[2] + ' üretim klibi yok');
    assert.ok((j.meshes || []).length > 0, m[2] + ' mesh yok');
  }
});
check('özel asset fonksiyonları oyuna bağlı', () => {
  for (const s of ['assetStep(n)', 'implSoil(ir)', 'harvestWork(rig)', 'activateAssetVehicle', "fetch('m1-assets/'", 'assignPark'])
    assert.ok(html.includes(s), s);
});

check('özel assetler yerleşik sistemlerle entegre (kamera/panel/tık/Escape/sınır)', () => {
  const az = html.slice(html.indexOf('/* ===== ÖZEL ASSETLER'));
  for (const s of [
    'function syncAssetUI(r)', 'syncAssetUI(r)',          // panel senkronu
    'Wn.x=rig.root.position.x',                           // kamera takibi
    "e.code==='Escape'&&assetActive",                     // Escape çıkışı
    'assetActive=null; Po();',                            // yerleşik araca tıklayınca bırak
    'gw[def.id]=def.label',                               // rearTxt etiketi
    'var tryMove=function(yw)',                           // sınırda güvenli kayma/dönüş
    'cornersOut(rig,px,pz,ny)',                           // dönüş öncesi köşe güvenliği
    'tl=function(){ _assetTl(); baleCount=0; };',          // sıfırlamada balya sayacı
    'collectSpin(root,clip)',                              // track hedefli spinner seçimi
    'q0i=[-q0[0],-q0[1],-q0[2],q0[3]]',                   // doğru eksen çıkarımı (q0^-1*q)
    "addPivot('tabla_mafsali'",                            // üretici poz mafsalları
    "addPivot('helezon_mafsali'",                          // helezon salınımı
    '/aks_basi|(^|_)on_mafsal/i',                           // direksiyon sadece aks başlarında
    'function wheatNear(x,z,r,cb)',                         // buğday kovası (optimizasyon)
    'Promise.all(_assetJobs)',                              // tüm assetler tek seferde sahneye
    'var BUILDING_DEFS',                                     // üretim istasyonları
    'function placeBuildings',                              // bina yerleşimi
    'function buildingStep',                                // bina klip oynatma
    'prepBuildingClip',
    'front-1.15,front+0.05'                                // hasat bandı tabla ucunda
  ]) assert.ok(az.includes(s), s);
});

console.log(`\nALL ${passed} CHECKS PASSED`);
