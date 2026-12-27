#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
v4 tarzı buğday + mısır bitkileri — Sculta-Pipe üreteci (Z-up, metre).
Üretir: wheat-v4.sculta, wheat-clump-v4.sculta, corn-v4.sculta,
        corn-clump-v4.sculta, corn-cob-v4.sculta
Tarz: canlı, doymuş renkler, tombul düşük poli (konsept görsele uyumlu).
Çalıştırma: python3 plants-v4-gen.py
Sonra: her dosya için
  npx -y sculta-3d eval --strict --scene --out X.glb --render preview-X-iso.png --view iso X.sculta
"""
import math, os

HERE = os.path.dirname(os.path.abspath(__file__))

def n(v): return '%g' % v
def f4(v): return f"{v:.4f}"

def mat(name, color, roughness=0.7, metallic=0.0):
    return f'mat("{name}", color={color}, metallic={metallic}, roughness={roughness})'

# --- v4 paleti (doymuş, cıvıl cıvıl) ---
W_STEM  = mat("wheat_stem_v4",  (0.94,0.78,0.40), 0.8)
W_NODE  = mat("wheat_node_v4",  (0.78,0.58,0.26), 0.85)
W_LEAF  = mat("wheat_leaf_v4",  (0.38,0.67,0.24), 0.75)
W_LEAF2 = mat("wheat_leaf2_v4", (0.48,0.72,0.28), 0.75)
W_GRAIN = mat("wheat_grain_v4", (0.99,0.79,0.30), 0.55)
W_GRAIN2= mat("wheat_grain2_v4",(0.95,0.68,0.20), 0.55)
W_AWN   = mat("wheat_awn_v4",   (0.97,0.88,0.62), 0.9)

C_STALK = mat("corn_stalk_v4", (0.40,0.68,0.27), 0.8)
C_NODE  = mat("corn_node_v4",  (0.24,0.48,0.18), 0.85)
C_LEAF  = mat("corn_leaf_v4",  (0.24,0.62,0.20), 0.7)
C_LEAF2 = mat("corn_leaf2_v4", (0.38,0.71,0.25), 0.7)
C_HUSK  = mat("corn_husk_v4",  (0.58,0.77,0.38), 0.75)
C_KERN1 = mat("corn_kernel_v4", (0.99,0.80,0.24), 0.42)
C_KERN2 = mat("corn_kernel2_v4",(0.96,0.69,0.16), 0.42)
C_SILK  = mat("corn_silk_v4",  (0.93,0.81,0.54), 0.9)
C_TASS  = mat("corn_tassel_v4",(0.87,0.73,0.42), 0.85)
C_ROOT  = mat("corn_root_v4",  (0.42,0.54,0.26), 0.9)

# --- yaprak ızgarası (sheet): bezier kemer + burgu (wheat-gen deseninden) ---
def add3(a,b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def sub3(a,b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def mul3(a,s): return (a[0]*s, a[1]*s, a[2]*s)
def cross3(a,b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def pt(p): return f"({f4(p[0])}, {f4(p[1])}, {f4(p[2])})"

def leaf_grid(base, az_deg, width, p1, p2, twist_deg):
    az = math.radians(az_deg)
    hu = (math.cos(az), math.sin(az), 0.0)
    wu = (-math.sin(az), math.cos(az), 0.0)
    rows = []
    for s in (0.0, 0.2, 0.45, 0.7, 0.9, 1.0):
        h  = 2*(1-s)*s*p1[0] + s*s*p2[0]
        v  = 2*(1-s)*s*p1[1] + s*s*p2[1]
        dh = 2*(1-s)*p1[0] + 2*s*(p2[0]-p1[0])
        dv = 2*(1-s)*p1[1] + 2*s*(p2[1]-p1[1])
        tl = math.hypot(dh, dv) or 1.0
        dh/=tl; dv/=tl
        wdt = width * (1 - s**2.4) ** 0.5 * (0.65 + 0.35*min(s/0.18,1.0))
        wdt = max(wdt, 0.002)
        T = (hu[0]*dh, hu[1]*dh, dv)
        N = cross3(wu, T); nl = math.sqrt(sum(c*c for c in N)) or 1.0
        N = mul3(N, 1.0/nl)
        if N[2] < 0: N = mul3(N, -1.0)
        psi = math.radians(twist_deg)*s
        W2 = add3(mul3(wu, math.cos(psi)), mul3(N, math.sin(psi)))
        N2 = add3(mul3(wu, -math.sin(psi)), mul3(N, math.cos(psi)))
        C = (base[0]+hu[0]*h, base[1]+hu[1]*h, base[2]+v)
        left  = sub3(sub3(C, mul3(W2, wdt/2)), mul3(N2, 0.05*wdt))
        cen   = add3(C, mul3(N2, 0.17*wdt))
        right = add3(add3(C, mul3(W2, wdt/2)), mul3(N2, -0.05*wdt))
        rows.append((left, cen, right))
    return rows

def sheet_str(rows):
    inner = ",\n          ".join("[" + ", ".join(pt(p) for p in row) + "]" for row in rows)
    return "sheet([" + inner + "], t=0.004)"

# ================================================================ BUĞDAY
def emit_wheat(L, parts):
    def part(name, expr, m):
        L.append(f"{name} = {expr} | {m}")
        parts.append((name, m))
    # sap: boğumlu kalın loft, hafif kıvrık
    st = [(0.00,0.000,0.017),(0.06,0.000,0.014),(0.24,0.002,0.012),(0.26,0.002,0.014),
          (0.48,0.005,0.010),(0.50,0.005,0.012),(0.70,0.009,0.0085),(0.72,0.009,0.010),
          (0.86,0.014,0.0075)]
    seg=8; prof=[]
    for (z,cx,r) in st:
        pts=", ".join(f"({f4(cx+r*math.cos(2*math.pi*i/seg))}, {f4(r*math.sin(2*math.pi*i/seg))})" for i in range(seg))
        prof.append(f"({f4(z)}, [{pts}])")
    part("w_stem", "loft([\n    " + ",\n    ".join(prof) + "\n  ]) | smooth(25)", W_STEM)
    for i,(zz,rr) in enumerate([(0.25,0.016),(0.49,0.014),(0.71,0.012)]):
        part(f"w_node{i+1}", f"cyl({n(rr)}, 0.035, segs=8) | move(0.002, 0, {n(zz)})", W_NODE)
    # yapraklar
    leafdefs=[("w_leaf1",(0,0,0.20),25,0.040,(0.17,0.13),(0.38,-0.06),25,W_LEAF),
              ("w_leaf2",(0.004,0,0.42),150,0.038,(0.16,0.12),(0.35,-0.02),-25,W_LEAF2),
              ("w_leaf3",(0.008,0,0.64),265,0.034,(0.13,0.13),(0.29,0.03),18,W_LEAF)]
    for (nm,base,az,w,p1,p2,tw,m) in leafdefs:
        part(nm, sheet_str(leaf_grid(base,az,w,p1,p2,tw)), m)
    # başak ekseni (rachis) 12° yatık
    part("w_rachis", "cyl(0.0075, 0.25, segs=7) | move(0, 0, 0.125) | rot(0, 12, 0) | move(0.014, 0, 0.84)", W_NODE)
    # tane şablonu + kılçık şablonu (ara parçalar)
    L.append("wgrain = revolve([(0,0),(0.007,0.003),(0.013,0.014),(0.012,0.030),(0.006,0.044),(0,0.052)], segs=7)")
    L.append("wawn = cone(0.0018, 0.0002, 0.090, segs=4) | move(0, 0, 0.045)")
    tilt=math.radians(12)
    for k in range(9):
        s_dist=-0.01+k*0.026
        frac=k/8
        px=0.014+math.sin(tilt)*s_dist; pz=0.84+math.cos(tilt)*s_dist
        sc=1.08-0.35*frac
        gang=40-12*frac
        for j,sgn in enumerate((1,-1)):
            nm=f"w_grain{k+1}{'a' if j==0 else 'b'}"
            L.append(f"{nm} = wgrain | scale({n(sc)}, {n(sc)}, {n(sc)}) | rot(0, {n(12+sgn*gang)}, 0) | move({n(px)}, {n(sgn*0.007)}, {n(pz)}) | {W_GRAIN if (k+j)%2==0 else W_GRAIN2}")
            parts.append((nm, W_GRAIN))
        if k>=2:
            nm=f"w_awn{k+1}"
            aa=12+(18 if k%2 else -18)
            L.append(f"{nm} = wawn | scale(1, 1, {n(0.85+0.3*frac)}) | rot(0, {n(aa)}, 0) | move({n(px)}, 0, {n(pz+0.03)}) | {W_AWN}")
            parts.append((nm, W_AWN))
    # uç taneleri
    ex=0.014+math.sin(tilt)*0.235; ez=0.84+math.cos(tilt)*0.235
    for j,sgn in enumerate((1,-1)):
        nm=f"w_tip{'a' if j==0 else 'b'}"
        L.append(f"{nm} = wgrain | scale(0.72, 0.72, 0.72) | rot(0, {n(12+sgn*14)}, 0) | move({n(ex)}, {n(sgn*0.005)}, {n(ez)}) | {W_GRAIN}")
        parts.append((nm, W_GRAIN))
    return parts

def build_wheat(clump=False):
    L=["# v4 buğdayı: tombul sap, iki sıralı başak, kılçıklar. Boy ~1.12 m.\n"]
    parts=emit_wheat(L,[])
    if clump:
        copies=[(2,(0.055,0.02),6,40,0.93),(3,(-0.045,0.035),9,150,1.04),
                (4,(-0.02,-0.055),5,240,0.88),(5,(0.035,-0.045),11,320,0.97)]
        for (cn,(px,py),tilt,az,sc) in copies:
            for (nm,m) in parts:
                L.append(f"{nm}_c{cn} = {nm} | scale({n(sc)}, {n(sc)}, {n(sc)}) | rot(0, {n(tilt)}, 0) | rot(0, 0, {n(az)}) | move({n(px)}, {n(py)}, 0) | {m}")
    L.append('del("wgrain")'); L.append('del("wawn")')
    return "\n".join(L)+"\n"

# ================================================================ MISIR KOÇANI (ortak)
def emit_cob(L, parts, B, az_deg, tilt_deg, pre, around=10, rows_n=9, kr=0.0135, ksegs=6, krings=4, ksz=1.35, row0=0.05, rowstep=0.032, kradius=0.047, husk_offs=(-40,-14,14,40), core_prof=None):
    """Koçanı B noktasından az_deg azimuth, tilt_deg yatışla üretir."""
    def part(name, expr, m):
        L.append(f"{name} = {expr} | {m}"); parts.append((name,m))
    chain = f" | rot(0, {n(tilt_deg)}, 0) | rot(0, 0, {n(az_deg)}) | move({n(B[0])}, {n(B[1])}, {n(B[2])})"
    prof=core_prof or "[(0,0),(0.038,0.02),(0.050,0.10),(0.052,0.22),(0.040,0.32),(0,0.37)]"
    part(pre+"core", f"revolve({prof}, segs=10)"+chain, C_KERN2)
    if not any(p[0]=="ckernel" for p in parts):
        L.append(f"ckernel = sphere({n(kr)}, segs={ksegs}, rings={krings}) | scale(1, 1, {n(ksz)})")
    rows=[row0+i*rowstep for i in range(rows_n)]
    for ri,t in enumerate(rows):
        for ci in range(around):
            th=2*math.pi*(ci+0.5*(ri%2))/around
            r=kradius
            kx,ky=r*math.cos(th), r*math.sin(th)
            nm=f"{pre}k{ri}_{ci}"
            L.append(f"{nm} = ckernel | move({n(kx)}, {n(ky)}, {n(t)}){chain} | {C_KERN1 if (ri+ci)%2==0 else C_KERN2}")
            parts.append((nm, C_KERN1))
    azr=math.radians(az_deg)
    # ipek (silk) ucu
    part(pre+"silk", f"cone(0.020, 0.004, 0.085, segs=7) | move(0, 0, {n(0.35)})"+chain, C_SILK)
    # kavuz yaprakları (husk): koçan eksenine sarılır, uçları hafif açılır (lokal çerçeve + zincir)
    for i,off in enumerate(husk_offs):
        lo=math.radians(off)
        hb=(0.015*math.cos(lo), 0.015*math.sin(lo), -0.05)
        part(f"{pre}husk{i+1}", sheet_str(leaf_grid(hb,off,0.082,(0.06,0.17),(0.22,0.30),10))+chain, C_HUSK)
    return parts

# ================================================================ MISIR BİTKİSİ
def emit_corn(L, parts):
    def part(name, expr, m):
        L.append(f"{name} = {expr} | {m}"); parts.append((name,m))
    part("c_stalk", "cyl(0.038, 2.05, segs=10) | move(0, 0, 1.025)", C_STALK)
    for i,zz in enumerate([0.5,1.0,1.5]):
        part(f"c_node{i+1}", f"cyl(0.046, 0.055, segs=10) | move(0, 0, {n(zz)})", C_NODE)
    leafdefs=[(0.55,10,0.95,0.105,W_LEAF),(0.85,75,1.05,0.11,W_LEAF2),(1.15,140,1.0,0.105,W_LEAF),
              (1.45,205,0.9,0.095,W_LEAF2),(1.70,270,0.75,0.085,W_LEAF),(1.90,325,0.6,0.07,W_LEAF2)]
    for i,(zz,az,ln,w,m) in enumerate(leafdefs):
        part(f"c_leaf{i+1}", sheet_str(leaf_grid((0,0,zz),az,w,(ln*0.42,0.34),(ln,-0.48),20 if i%2 else -20)), m)
    # destek kökleri
    for i,az in enumerate([30,120,210,300]):
        part(f"c_root{i+1}", f"cone(0.017, 0.004, 0.30, segs=6) | move(0, 0, 0.15) | rot(0, 138, 0) | rot(0, 0, {az}) | move(0, 0, 0.17)", C_ROOT)
    # koçan: 40° azimuth, 38° yatış, 1.02 m yükseklikte
    azr=math.radians(40)
    B=(0.03*math.cos(azr), 0.03*math.sin(azr), 1.02)
    emit_cob(L, parts, B, 40, 38, "cob_")
    # tepe püskülü (tassel)
    part("c_tas0", "cone(0.019, 0.003, 0.34, segs=6) | move(0, 0, 2.21)", C_TASS)
    for i,(az,tilt,ln) in enumerate([(20,34,0.24),(95,38,0.26),(170,32,0.23),(245,40,0.25),(320,34,0.22)]):
        part(f"c_tas{i+1}", f"cone(0.014, 0.002, {n(ln)}, segs=5) | move(0, 0, {n(ln/2)}) | rot(0, {tilt}, 0) | rot(0, 0, {az}) | move(0, 0, 2.04)", C_TASS)
    return parts

def build_corn(clump=False):
    L=["# v4 mısır bitkisi: kalın sap, uzun yapraklar, taneli koçan, püskül. Boy ~2.4 m.\n"]
    parts=emit_corn(L,[])
    if clump:
        for (cn,(px,py),tilt,az,sc) in [(2,(0.22,0.10),4,120,0.92),(3,(-0.20,0.16),6,250,1.05)]:
            for (nm,m) in parts:
                L.append(f"{nm}_c{cn} = {nm} | scale({n(sc)}, {n(sc)}, {n(sc)}) | rot(0, {n(tilt)}, 0) | rot(0, 0, {n(az)}) | move({n(px)}, {n(py)}, 0) | {m}")
    L.append('del("ckernel")')
    return "\n".join(L)+"\n"

def build_cob():
    L=["# v4 mısır koçanı (yakın çekim): taneli koçan + kavuz yaprakları + ipek. Boy ~0.5 m.\n"]
    parts=[]
    emit_cob(L, parts, (0,0,0.03), 20, 14, "cob_")
    L.append('del("ckernel")')
    return "\n".join(L)+"\n"


# ================================================================ TARLA VARYANTLARI (hafif)
def build_wheat_field():
    L=["# v4 TARLA buğdayı (hafif, instancing için): tombul tane, 2 yaprak, kılçıksız. Boy ~1.09 m.\n"]
    parts=[]
    def part(name, expr, m):
        L.append(f"{name} = {expr} | {m}"); parts.append((name,m))
    st=[(0.00,0.000,0.017),(0.30,0.003,0.013),(0.62,0.008,0.010),(0.86,0.014,0.008)]
    seg=6; prof=[]
    for (z,cx,r) in st:
        pts=", ".join(f"({f4(cx+r*math.cos(2*math.pi*i/seg))}, {f4(r*math.sin(2*math.pi*i/seg))})" for i in range(seg))
        prof.append(f"({f4(z)}, [{pts}])")
    part("w_stem", "loft([\n    " + ",\n    ".join(prof) + "\n  ]) | smooth(20)", W_STEM)
    part("w_leaf1", sheet_str(leaf_grid((0,0,0.18),30,0.065,(0.17,0.13),(0.38,-0.06),20)), W_LEAF)
    part("w_leaf2", sheet_str(leaf_grid((0.004,0,0.45),160,0.058,(0.16,0.12),(0.35,-0.02),-20)), W_LEAF2)
    part("w_rachis", "cone(0.009, 0.004, 0.32, segs=6) | move(0, 0, 0.16) | rot(0, 12, 0) | move(0.014, 0, 0.83)", W_NODE)
    L.append("wgrainf = revolve([(0,0),(0.012,0.005),(0.019,0.019),(0.018,0.040),(0.010,0.056),(0,0.064)], segs=6)")
    L.append("wawnf = cone(0.0022, 0.0003, 0.11, segs=4) | move(0, 0, 0.055)")
    tilt=math.radians(12)
    for k in range(8):
        s_dist=-0.01+k*0.032
        frac=k/7
        px=0.014+math.sin(tilt)*s_dist; pz=0.83+math.cos(tilt)*s_dist
        sc=1.15-0.35*frac
        gang=42-14*frac
        for j,sgn in enumerate((1,-1)):
            nm=f"w_grain{k+1}{'a' if j==0 else 'b'}"
            L.append(f"{nm} = wgrainf | scale({n(sc)}, {n(sc)}, {n(sc)}) | rot(0, {n(12+sgn*gang)}, 0) | move({n(px)}, {n(sgn*0.010)}, {n(pz)}) | {W_GRAIN if (k+j)%2==0 else W_GRAIN2}")
        if k>=1:
            aa=12+(16 if k%2 else -16)
            L.append(f"w_awn{k+1} = wawnf | scale(1, 1, {n(0.9+0.3*frac)}) | rot(0, {n(aa)}, 0) | move({n(px)}, 0, {n(pz+0.035)}) | {W_AWN}")
    ex=0.014+math.sin(tilt)*0.25; ez=0.83+math.cos(tilt)*0.25
    for j,sgn in enumerate((1,-1)):
        nm=f"w_tip{'a' if j==0 else 'b'}"
        L.append(f"{nm} = wgrainf | scale(0.8, 0.8, 0.8) | rot(0, {n(12+sgn*14)}, 0) | move({n(ex)}, {n(sgn*0.005)}, {n(ez)}) | {W_GRAIN}")
    L.append('del("wgrainf")'); L.append('del("wawnf")')
    return "\n".join(L)+"\n"

def build_corn_field():
    L=["# v4 TARLA mısırı (hafif, instancing için): 1 bitki, iri 48 tane, 2 kavuz. Boy ~2.4 m.\n"]
    parts=[]
    def part(name, expr, m):
        L.append(f"{name} = {expr} | {m}"); parts.append((name,m))
    part("c_stalk", "cyl(0.040, 2.0, segs=7) | move(0, 0, 1.0)", C_STALK)
    for i,zz in enumerate([0.7,1.3]):
        part(f"c_node{i+1}", f"cyl(0.047, 0.05, segs=7) | move(0, 0, {n(zz)})", C_NODE)
    for i,(zz,az) in enumerate([(0.60,15),(1.00,95),(1.40,185),(1.75,275)]):
        part(f"c_leaf{i+1}", sheet_str(leaf_grid((0,0,zz),az,0.105,(0.40,0.32),(0.95,-0.45),18 if i%2 else -18)), C_LEAF if i%2==0 else C_LEAF2)
    azr=math.radians(40)
    B=(0.03*math.cos(azr), 0.03*math.sin(azr), 1.0)
    emit_cob(L, parts, B, 40, 38, "cob_", around=8, rows_n=6, kr=0.020, ksegs=5, krings=3, ksz=1.3,
             row0=0.06, rowstep=0.045, kradius=0.047, husk_offs=(-18,18),
             core_prof="[(0,0),(0.036,0.02),(0.046,0.10),(0.047,0.22),(0.036,0.30),(0,0.34)]")
    part("c_tas0", "cone(0.016, 0.002, 0.32, segs=5) | move(0, 0, 2.16)", C_TASS)
    for i,(az,tilt,ln) in enumerate([(30,36,0.22),(120,40,0.24),(210,34,0.21),(300,38,0.23)]):
        part(f"c_tas{i+1}", f"cone(0.011, 0.0015, {n(ln)}, segs=4) | move(0, 0, {n(ln/2)}) | rot(0, {tilt}, 0) | rot(0, 0, {az}) | move(0, 0, 2.02)", C_TASS)
    L.append('del("ckernel")')
    return "\n".join(L)+"\n"

if __name__ == "__main__":
    files = {
        "wheat-v4.sculta": build_wheat(False),
        "wheat-clump-v4.sculta": build_wheat(True),
        "corn-v4.sculta": build_corn(False),
        "corn-clump-v4.sculta": build_corn(True),
        "corn-cob-v4.sculta": build_cob(),
        "wheat-field-v4.sculta": build_wheat_field(),
        "corn-field-v4.sculta": build_corn_field(),
    }
    for fname, text in files.items():
        with open(os.path.join(HERE, fname), "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"{fname}: {len(text.splitlines())} satır")
