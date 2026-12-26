#!/usr/bin/env python3
"""
Yetişkin buğday (Triticum aestivum) — Sculta tasarım üreteci.

Üretir:
  wheat.sculta        tek sap (ana örnek)
  wheat-clump.sculta  5 saplı demet (tüm parçalar transform kopyalarıyla)

Teknik: sap = loft (boğumlu, hafif kıvrık, başağa doğru sarkan eksen),
yapraklar = sheet (kemerli, uçları sarkan, hafif burgulu),
tane = revolve (gözyaşı profili), kılçık = cone.
Başakçıklar rachis (başak ekseni) boyunca iki sıra halinde dönüşümlü dizilir.

Çalıştırma: python3 wheat-gen.py
"""
import math, os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- sap ekseni
# (z, merkez_x, yarıçap) — boğumlarda hafif şişmeler, üste başağa devam (rachis)
STATIONS = [
    (0.000, 0.000, 0.0125),
    (0.030, 0.000, 0.0108),
    (0.100, 0.001, 0.0096),
    (0.195, 0.002, 0.0090),
    (0.210, 0.002, 0.0100),   # boğum 1
    (0.225, 0.002, 0.0088),
    (0.400, 0.004, 0.0078),
    (0.415, 0.004, 0.0087),   # boğum 2
    (0.430, 0.004, 0.0076),
    (0.600, 0.007, 0.0066),
    (0.615, 0.008, 0.0075),   # boğum 3
    (0.630, 0.008, 0.0064),
    (0.780, 0.013, 0.0054),
    (0.880, 0.020, 0.0047),   # başak tabanı
    (0.915, 0.024, 0.0041),   # rachis
    (0.950, 0.029, 0.0034),
    (0.985, 0.035, 0.0028),
    (1.020, 0.042, 0.0022),
    (1.050, 0.050, 0.0017),
    (1.070, 0.056, 0.0012),
]
SEG = 16

def x_at(z):
    if z <= STATIONS[0][0]:
        return STATIONS[0][1]
    for (z0, c0, _), (z1, c1, _) in zip(STATIONS, STATIONS[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0) if z1 > z0 else 0.0
            return c0 + (c1 - c0) * t
    return STATIONS[-1][1]

def tau_at(z):
    """z yüksekliğinde eksenin dikeyden sapma açısı (derece, +X'e doğru)."""
    e = 0.005
    return math.degrees(math.atan2(x_at(z + e) - x_at(z - e), 2 * e))

def f4(v): return f"{v:.4f}"
def f5(v): return f"{v:.5f}"
def pt(p): return f"({f4(p[0])}, {f4(p[1])}, {f4(p[2])})"

def add3(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub3(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul3(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def cross3(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])

# ------------------------------------------------------------------- yapraklar
def leaf_grid(z_node, az_deg, width, p1, p2, twist_deg):
    """Kemerli yaprak ızgarası (sheet için 7 sıra x 3 sütun).
    p1/p2: (yatay uzaklık, dikey yükseklik) kontrol noktaları (m)."""
    base = (x_at(z_node), 0.0, z_node)
    az = math.radians(az_deg)
    hu = (math.cos(az), math.sin(az))            # yatay ileri yönü
    wu = (-math.sin(az), math.cos(az))           # yatay yan yönü
    rows = []
    for s in (0.0, 0.16, 0.34, 0.52, 0.70, 0.86, 1.0):
        h  = 2*(1-s)*s*p1[0] + s*s*p2[0]
        v  = 2*(1-s)*s*p1[1] + s*s*p2[1]
        dh = 2*(1-s)*p1[0] + 2*s*(p2[0] - p1[0])
        dv = 2*(1-s)*p1[1] + 2*s*(p2[1] - p1[1])
        tl = math.hypot(dh, dv) or 1.0
        dh /= tl; dv /= tl
        wdt = width * (1 - s**2.4) ** 0.5 * (0.62 + 0.38 * min(s / 0.18, 1.0))
        wdt = max(wdt, 0.0007)
        T  = (hu[0]*dh, hu[1]*dh, dv)            # bıçak teğeti
        Wd = (wu[0], wu[1], 0.0)                 # enine yön
        N  = cross3(Wd, T)
        nl = math.sqrt(sum(c*c for c in N)) or 1.0
        N = mul3(N, 1.0 / nl)
        if N[2] < 0:
            N = mul3(N, -1.0)
        psi = math.radians(twist_deg) * s        # uçlara doğru hafif burgu
        W2 = add3(mul3(Wd, math.cos(psi)), mul3(N, math.sin(psi)))
        N2 = add3(mul3(Wd, -math.sin(psi)), mul3(N, math.cos(psi)))
        C = (base[0] + hu[0]*h, base[1] + hu[1]*h, base[2] + v)
        left  = sub3(sub3(C, mul3(W2, wdt/2)), mul3(N2, 0.05*wdt))
        cen   = add3(C, mul3(N2, 0.17*wdt))      # hafif orta damar sırtı
        right = add3(add3(C, mul3(W2, wdt/2)), mul3(N2, -0.05*wdt))
        rows.append((left, cen, right))
    return rows

def sheet_str(rows):
    inner = ",\n          ".join("[" + ", ".join(pt(p) for p in row) + "]" for row in rows)
    return "sheet([" + inner + "], t=0.0012)"

# ------------------------------------------------------------------ malzemeler
MAT = {
    "stem":      'mat("wheat_stem", color=(0.84, 0.69, 0.35), metallic=0.0, roughness=0.85)',
    "leaf":      'mat("wheat_leaf", color=(0.55, 0.65, 0.28), metallic=0.0, roughness=0.80)',
    "leaf_flag": 'mat("wheat_leaf_flag", color=(0.50, 0.63, 0.26), metallic=0.0, roughness=0.78)',
    "leaf_dry":  'mat("wheat_leaf_dry", color=(0.82, 0.67, 0.34), metallic=0.0, roughness=0.90)',
    "grain":     'mat("wheat_grain", color=(0.94, 0.75, 0.36), metallic=0.05, roughness=0.68)',
    "awn":       'mat("wheat_awn", color=(0.96, 0.88, 0.63), metallic=0.0, roughness=0.90)',
}
INTERMEDIATES = ["grain", "gr2", "gr3", "gr4", "spike_g",
                 "awn_a", "awn_b", "awn_c", "awnLa", "awnLb", "awnLc"]

def awn_def(name, length, tilt_y, tilt_x, base, r0=0.0016, r1=0.0003, segs=6):
    """Yerel kılçık: koni, tabanı `base` noktasında, +Z'den tilt_y/tolt_x kadar yatık."""
    s = (f"{name} = cone({f5(r0)}, {f5(r1)}, {f4(length)}, segs={segs})"
         f" | move(0, 0, {f4(length/2)})")
    if tilt_x:
        s += f" | rot({f4(tilt_x)}, 0, 0)"
    s += (f" | rot(0, {f4(tilt_y)}, 0)"
          f" | move({f4(base[0])}, {f4(base[1])}, {f4(base[2])})")
    return s

# Parametre kümeleri: HERO = tam detaylı v2; GAME = oyundaki tarla için hafif varyant
HERO = dict(stem_seg=16, grain_segs=10, ngrains=4, N=19, spacing=0.0080,
            s_hi=1.05, s_lo=0.90, ag0=38, ag1=28, aa0=18, aa1=11, zt=1.056, term_s=0.92,
            awn_r0=0.0016, awn_r1=0.0003, awn_segs=6,
            awns={'a': (0.068, 9, 0, (0.0305, 0.0000, 0.0425)),
                  'b': (0.060, -3, 9, (0.0315, 0.0018, 0.0435)),
                  'c': (0.054, -11, -7, (0.0290, -0.0018, 0.0405))},
            awns_long={'a': 0.098, 'b': 0.090, 'c': 0.084})
GAME = dict(stem_seg=10, grain_segs=7, ngrains=3, N=15, spacing=0.0098,
            s_hi=1.12, s_lo=0.95, ag0=38, ag1=28, aa0=18, aa1=11, zt=1.052, term_s=0.95,
            awn_r0=0.0019, awn_r1=0.0004, awn_segs=5,
            awns={'a': (0.070, 9, 0, (0.0230, 0.0000, 0.0385)),
                  'b': (0.062, -3, 9, (0.0240, 0.0018, 0.0395)),
                  'c': (0.056, -11, -7, (0.0220, -0.0018, 0.0370))},
            awns_long={'a': 0.100, 'b': 0.092, 'c': 0.086})

FIELD = dict(stem_seg=8, grain_segs=6, ngrains=3, N=13, spacing=0.0115,
             s_hi=1.15, s_lo=0.98, ag0=38, ag1=28, aa0=18, aa1=11, zt=1.052, term_s=0.95,
             awn_r0=0.0021, awn_r1=0.0004, awn_segs=4,
             grain_profile="[(0, 0), (0.0034, 0.0020), (0.0054, 0.0090), (0.0052, 0.0170), (0.0030, 0.0225), (0, 0.0270)]",
             awns={'a': (0.068, 9, 0, (0.0230, 0.0000, 0.0385)),
                   'b': (0.060, -3, 9, (0.0240, 0.0018, 0.0395)),
                   'c': (0.054, -11, -7, (0.0220, -0.0018, 0.0370))},
             awns_long={'a': 0.095, 'b': 0.088, 'c': 0.082})

def emit_single(L, P):
    """Tek sapı tanımlar; (parça_adı, malzeme_anahtarı) listesini döndürür."""
    parts = []
    def part(name, expr, matkey):
        L.append(f"{name} = {expr}\n  | smooth(35) | {MAT[matkey]}")
        parts.append((name, matkey))

    # ---- sap + rachis: boğumlu, hafif kıvrık loft
    seg = P['stem_seg']
    prof = []
    for (z, cx, r) in STATIONS:
        pts = ", ".join(
            f"({f4(cx + r*math.cos(2*math.pi*i/seg))}, {f4(r*math.sin(2*math.pi*i/seg))})"
            for i in range(seg))
        prof.append(f"({f4(z)}, [{pts}])")
    part("stem", "loft([\n    " + ",\n    ".join(prof) + "\n  ])", "stem")

    # ---- yapraklar (en alttaki kuruyup sarkmış; üsttekiler yeşil başak yaprağı)
    leaves = [
        # ad           z      az   genişlik  p1              p2              burgu malzeme
        ("leaf_low",  0.210,  30, 0.023, (0.16, 0.10), (0.34, -0.06),  35, "leaf_dry"),
        ("leaf_l2",   0.420, 140, 0.022, (0.15, 0.13), (0.31,  0.03), -30, "leaf"),
        ("leaf_mid",  0.615, 250, 0.021, (0.14, 0.12), (0.28,  0.04),  25, "leaf"),
        ("leaf_flag", 0.835, 178, 0.019, (0.10, 0.14), (0.23, 0.10),  18, "leaf_flag"),
    ]
    for (nm, zn, az, w, p1, p2, tw, mk) in leaves:
        part(nm, sheet_str(leaf_grid(zn, az, w, p1, p2, tw)), mk)

    # ---- başakçık ara parçaları: tane (revolve) x3 birleşimi + kılçıklar (cone)
    prof = P.get('grain_profile', "[(0, 0), (0.0034, 0.0016), (0.0052, 0.0070), (0.0058, 0.0125), (0.0052, 0.0180), (0.0036, 0.0225), (0.0017, 0.0255), (0, 0.0270)]")
    L.append(f"grain = revolve({prof}, segs={P['grain_segs']})")
    gsrc = ["grain"]
    if P['ngrains'] >= 2:
        L.append("gr2 = grain | rot(0, 24, 0) | move(0.0042, 0, 0.0110)"); gsrc.append("gr2")
    if P['ngrains'] >= 3:
        L.append("gr3 = grain | rot(0, 38, 0) | move(0.0098, 0, 0.0210)"); gsrc.append("gr3")
    if P['ngrains'] >= 4:
        L.append("gr4 = grain | rot(0, 48, 0) | move(0.0150, 0, 0.0290)"); gsrc.append("gr4")
    L.append("spike_g = grain" + "".join(f" | add({g})" for g in gsrc[1:]))
    # kılçıklar: başakçık ekseninden küçük sapmalarla (asıl yönü zincirdeki rotY verir)
    for suf in ("a", "b", "c"):
        ln, ty, tx, base = P['awns'][suf]
        L.append(awn_def("awn_" + suf, ln, ty, tx, base, P['awn_r0'], P['awn_r1'], P['awn_segs']))
        L.append(awn_def("awnL" + suf, P['awns_long'][suf], ty, tx, base, P['awn_r0'], P['awn_r1'], P['awn_segs']))

    # ---- başakçıkların rachis boyunca iki sıra dönüşümlü dizilimi
    # taneler rachis'e ~36-26° ile açılır; kılçıklar daha dik (~22-14°) yükselir
    N = P['N']
    for k in range(N):
        z = 0.905 + k * P['spacing']
        ax, tau = x_at(z), tau_at(z)
        frac = k / (N - 1)
        s = P['s_hi'] + (P['s_lo'] - P['s_hi']) * frac                    # üstte küçülür
        ag = P['ag0'] + (P['ag1'] - P['ag0']) * frac                       # tane (başakçık) açısı
        aa = P['aa0'] + (P['aa1'] - P['aa0']) * frac                        # kılçık açısı (daha dik)
        rx = ((k * 37) % 5 - 2) * 3.0             # hafif doğal düzensizlik
        idx = f"{k+1:02d}"
        mir = "mirror(x) | " if k % 2 else ""     # B sırası aynalı (-X)
        sgn = -1 if k % 2 else 1
        chain_g = (f"{mir}scale({f4(s)}, {f4(s)}, {f4(s)}) | rot({f4(rx)}, 0, 0)"
                   f" | rot(0, {f4(tau + sgn*ag)}, 0) | move({f4(ax)}, 0, {f4(z)})")
        chain_a = (f"{mir}scale({f4(s)}, {f4(s)}, {f4(s)}) | rot({f4(rx)}, 0, 0)"
                   f" | rot(0, {f4(tau + sgn*aa)}, 0) | move({f4(ax)}, 0, {f4(z)})")
        L.append(f"spike_g{idx} = spike_g | {chain_g} | smooth(35) | {MAT['grain']}")
        parts.append((f"spike_g{idx}", "grain"))
        for suf, src2 in (("a", "awn_a"), ("b", "awn_b"), ("c", "awn_c")):
            L.append(f"awn{idx}{suf} = {src2} | {chain_a} | {MAT['awn']}")
            parts.append((f"awn{idx}{suf}", "awn"))

    # ---- uç başakçığı + uzun sakal kılçıkları (rachis'e yakın, dik demet)
    zt = P['zt']; axt, taut = x_at(zt), tau_at(zt)
    L.append(f"term_gA = spike_g | scale({f4(P['term_s'])}, {f4(P['term_s'])}, {f4(P['term_s'])}) | rot(0, {f4(taut+10)}, 0) "
             f"| move({f4(axt)}, 0, {f4(zt)}) | smooth(35) | {MAT['grain']}")
    L.append(f"term_gB = spike_g | mirror(x) | scale(0.92, 0.92, 0.92) | rot(0, {f4(taut-10)}, 0) "
             f"| move({f4(axt)}, 0, {f4(zt)}) | smooth(35) | {MAT['grain']}")
    parts += [("term_gA", "grain"), ("term_gB", "grain")]
    for nm, src2, mir2, drot in (("awnTa", "awnLa", False, 6), ("awnTb", "awnLa", True, -6),
                                 ("awnTc", "awnLc", False, 2), ("awnTd", "awnLb", False, 4),
                                 ("awnTe", "awnLb", True, -4)):
        m = " | mirror(x)" if mir2 else ""
        L.append(f"{nm} = {src2}{m} | rot(0, {f4(taut+drot)}, 0) | move({f4(axt)}, 0, {f4(zt)}) | {MAT['awn']}")
        parts.append((nm, "awn"))
    return parts

HEADER = """# Yetişkin buğday (Triticum aestivum) — Sculta-Pipe, Z-up, metre
# Olgun başak: boğumlu sap (loft), kemerli yapraklar (sheet), iki sıralı
# başakçıklar (revolve taneler) ve uzun kılçıklar (cone). Boy ~1.07 m.
# Bu dosya wheat-gen.py ile üretildi; elle düzenlemek yerine üreteci güncelleyin.

"""

def build(clump=False, P=None):
    P = P or HERO
    L = [HEADER]
    parts = emit_single(L, P)
    if clump:
        L.append("\n# --- aynı sapın 4 arkadaşı: daha yatık / farklı boy ve konumda kopyalar")
        stalks = [  # (kopya_no, (x,y), yatma°, azimuth°, ölçek)
            (2, (0.038, 0.012), 7, 35, 0.94),
            (3, (-0.030, 0.024), 9, 145, 1.03),
            (4, (-0.014, -0.036), 6, 255, 0.90),
            (5, (0.024, -0.028), 11, 318, 0.97),
        ]
        for (n, (px, py), tilt, az, sc) in stalks:
            for (nm, mk) in parts:
                L.append(f"{nm}_c{n} = {nm} | scale({f4(sc)}, {f4(sc)}, {f4(sc)})"
                         f" | rot(0, {f4(tilt)}, 0) | rot(0, 0, {f4(az)})"
                         f" | move({f4(px)}, {f4(py)}, 0) | {MAT[mk]}")
    inter = ["grain", "spike_g", "awn_a", "awn_b", "awn_c", "awnLa", "awnLb", "awnLc"]
    inter += [f"gr{i}" for i in range(2, P['ngrains'] + 1)]
    for nm in inter:
        L.append(f'del("{nm}")')
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    for fname, clump, P in (("wheat.sculta", False, HERO),
                            ("wheat-clump.sculta", True, HERO),
                            ("wheat-game.sculta", False, GAME),
                            ("wheat-field.sculta", False, FIELD)):
        text = build(clump, P)
        path = os.path.join(HERE, fname)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"{fname}: {len(text.splitlines())} satır yazıldı -> {path}")
