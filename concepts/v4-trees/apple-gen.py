#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
v4 tarzı elma ağacı — Sculta-Pipe üreteci (Z-up, metre).
Üretir: apple-tree-v4.sculta (tek ağaç), apple-orchard-v4.sculta (3'lü bahçe öbeği)
Tarz: referans görseldeki gibi tombul düşük poli — kalın gövde, yeşil taç topları, kırmızı elmalar.
Çalıştırma: python3 apple-gen.py
Sonra: npx -y sculta-3d eval --strict --scene --out X.glb --render preview-X-iso.png --view iso X.sculta
"""
import math, os

HERE = os.path.dirname(os.path.abspath(__file__))

def n(v): return '%g' % v
def f4(v): return f"{v:.4f}"

def mat(name, color, roughness=0.7, metallic=0.0):
    return f'mat("{name}", color={color}, metallic={metallic}, roughness={roughness})'

BARK   = mat("apple_bark_v4",  (0.40,0.28,0.17), 0.9)
LEAF1  = mat("apple_leaf_v4",  (0.30,0.62,0.24), 0.7)
LEAF2  = mat("apple_leaf2_v4", (0.39,0.69,0.27), 0.7)
LEAF3  = mat("apple_leaf3_v4", (0.25,0.55,0.21), 0.75)
APPLE1 = mat("apple_red_v4",   (0.92,0.17,0.12), 0.35)
APPLE2 = mat("apple_red2_v4",  (0.96,0.27,0.16), 0.35)


def emit_tree(L, parts):
    def part(name, expr, m):
        L.append(f"{name} = {expr} | {m}")
        parts.append((name, m))

    # gövde: hafif kıvrık kalın loft
    st = [(0.00,0.000,0.26),(0.50,0.010,0.21),(1.20,0.030,0.16),(1.90,0.050,0.12),(2.30,0.060,0.090)]
    seg = 7; prof = []
    for (z, cx, r) in st:
        pts = ", ".join(f"({f4(cx+r*math.cos(2*math.pi*i/seg))}, {f4(r*math.sin(2*math.pi*i/seg))})" for i in range(seg))
        prof.append(f"({f4(z)}, [{pts}])")
    part("t_trunk", "loft([\n    " + ",\n    ".join(prof) + "\n  ]) | smooth(20)", BARK)
    # kök çıkıntıları
    for i, az in enumerate([35, 125, 215, 305]):
        part(f"t_root{i+1}", f"cone(0.070, 0.020, 0.26, segs=6) | move(0, 0, 0.13) | rot(0, 60, 0) | rot(0, 0, {az}) | move(0, 0, 0.08)", BARK)

    # taç topları: (merkez, r, malzeme, elma yönleri [(azimuth, elevation-from-vertical)...])
    blobs = [
        (( 0.05, 0.00, 3.15), 1.08, LEAF1, [(20,72),(80,80),(150,68),(215,82),(300,75)]),
        ((-1.05, 0.30, 2.70), 0.85, LEAF2, [(120,78),(205,70),(335,82)]),
        (( 1.10,-0.25, 2.75), 0.90, LEAF1, [(40,75),(145,70),(265,80)]),
        (( 0.12, 1.10, 2.55), 0.80, LEAF3, [(60,72),(185,80),(305,68)]),
        ((-0.20,-1.05, 2.70), 0.85, LEAF2, [(95,75),(275,85)]),
        (( 0.80, 0.72, 2.25), 0.68, LEAF3, [(30,78),(155,70),(330,82)]),
        ((-0.55,-0.62, 3.00), 0.58, LEAF3, [(140,75),(320,80)]),
        (( 0.82, 0.42, 3.20), 0.54, LEAF2, [(45,72),(230,78)]),
        ((-0.72, 0.78, 2.35), 0.54, LEAF1, [(90,80),(260,72)]),
        ((-0.10, 0.15, 3.85), 0.62, LEAF2, [(70,65),(250,70)]),
    ]
    S = (0.05, 0.0, 1.55)  # dal başlangıç noktası (gövde üstü)
    for bi, (C, r, m, dirs) in enumerate(blobs):
        # dal: gövdeden top merkezine doğru
        E = (S[0]+(C[0]-S[0])*0.55, S[1]+(C[1]-S[1])*0.55, S[2]+(C[2]-S[2])*0.55)
        dx, dy, dz = E[0]-S[0], E[1]-S[1], E[2]-S[2]
        ln = math.sqrt(dx*dx+dy*dy+dz*dz)
        tilt = math.degrees(math.acos(max(-1, min(1, dz/ln))))
        az = math.degrees(math.atan2(dy, dx))
        part(f"t_branch{bi+1}", f"cone(0.058, 0.024, {n(ln)}, segs=6) | move(0, 0, {n(ln/2)}) | rot(0, {n(tilt)}, 0) | rot(0, 0, {n(az)}) | move({n(S[0])}, {n(S[1])}, {n(S[2])})", BARK)
        # taç topu (hafif basık, tombul)
        squash = (1.06, 1.0, 0.92) if bi % 2 == 0 else (1.0, 1.05, 0.95)
        part(f"t_canopy{bi+1}", f"sphere({n(r)}, segs=11, rings=8) | scale({squash[0]}, {squash[1]}, {squash[2]}) | move({n(C[0])}, {n(C[1])}, {n(C[2])}) | smooth(50)", m)
        # elmalar: top yüzeyine gömülü
        for ai, (azd, eld) in enumerate(dirs):
            azr, elr = math.radians(azd), math.radians(eld)
            d = (math.sin(elr)*math.cos(azr), math.sin(elr)*math.sin(azr), math.cos(elr))
            px = C[0] + d[0]*r*0.96*squash[0]
            py = C[1] + d[1]*r*0.96*squash[1]
            pz = C[2] + d[2]*r*0.96*squash[2]
            ar = 0.088 if (bi+ai) % 3 else 0.098
            part(f"t_apple{bi+1}_{ai+1}", f"sphere({n(ar)}, segs=7, rings=5) | scale(1, 1, 1.08) | move({n(px)}, {n(py)}, {n(pz)})",
                 APPLE1 if (bi+ai) % 2 == 0 else APPLE2)
    # yere düşmüş elmalar
    for i, (gx, gy) in enumerate([(0.55,0.4),(-0.5,0.55),(0.15,-0.7)]):
        part(f"t_fallen{i+1}", f"sphere(0.06, segs=7, rings=5) | move({n(gx)}, {n(gy)}, 0.055)", APPLE2 if i % 2 else APPLE1)
    return parts


def build_tree():
    L = ["# v4 elma ağacı: uzun kalın gövde, 10 taç topu, 27 iri kırmızı elma. Boy ~4.4 m, taç ~3.9 m.\n"]
    emit_tree(L, [])
    return "\n".join(L) + "\n"


def build_orchard():
    L = ["# v4 elma bahçe öbeği: 3 ağaç (ana + 2 yavru). Oyun dekoru/bahçe için.\n"]
    parts = emit_tree(L, [])
    for (cn, (px, py), tilt, az, sc) in [(2, (2.7, 0.9), 3, 120, 0.85), (3, (-2.5, -1.0), 4, 250, 1.08)]:
        for (nm, m) in parts:
            L.append(f"{nm}_c{cn} = {nm} | scale({n(sc)}, {n(sc)}, {n(sc)}) | rot(0, {n(tilt)}, 0) | rot(0, 0, {n(az)}) | move({n(px)}, {n(py)}, 0) | {m}")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    files = {
        "apple-tree-v4.sculta": build_tree(),
        "apple-orchard-v4.sculta": build_orchard(),
    }
    for fname, text in files.items():
        with open(os.path.join(HERE, fname), "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"{fname}: {len(text.splitlines())} satır")
