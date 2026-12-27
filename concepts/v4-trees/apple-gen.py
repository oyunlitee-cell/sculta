#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
v4 tarzı elma ağacı — Sculta-Pipe üreteci (Z-up, metre).
Üretir: apple-tree-v4.sculta (tek ağaç), apple-orchard-v4.sculta (3'lü bahçe öbeği)
Tasarım: referans görsele yakın — kısa kalın gövde (taç eteğiyle örtülü), tek bulut kütlesi taç
(15 sıkı üst üste top), parlak yeşiller, bol iri kırmızı elma. Boy ~4.3 m, taç ~3.7 m.
Çalıştırma: python3 apple-gen.py
Sonra: npx -y sculta-3d eval --strict --scene --out X.glb --render preview-X-iso.png --view iso X.sculta
"""
import math, os

HERE = os.path.dirname(os.path.abspath(__file__))

def n(v): return '%g' % v
def f4(v): return f"{v:.4f}"

def mat(name, color, roughness=0.7, metallic=0.0):
    return f'mat("{name}", color={color}, metallic={metallic}, roughness={roughness})'

BARK   = mat("apple_bark_v4",  (0.44,0.31,0.19), 0.9)
LEAF1  = mat("apple_leaf_v4",  (0.34,0.66,0.25), 0.65)
LEAF2  = mat("apple_leaf2_v4", (0.43,0.73,0.29), 0.65)
LEAF3  = mat("apple_leaf3_v4", (0.28,0.59,0.22), 0.7)
LEAF4  = mat("apple_leaf4_v4", (0.53,0.79,0.31), 0.6)   # güneş gören üst yeşil
APPLE1 = mat("apple_red_v4",   (0.94,0.18,0.13), 0.3)
APPLE2 = mat("apple_red2_v4",  (0.97,0.29,0.17), 0.3)


def emit_tree(L, parts):
    def part(name, expr, m):
        L.append(f"{name} = {expr} | {m}")
        parts.append((name, m))

    # gövde: kısa, kalın, hafif kıvrık loft (üstü taç eteğiyle örtülür)
    st = [(0.00,0.000,0.27),(0.40,0.010,0.22),(0.90,0.030,0.17),(1.30,0.050,0.13),(1.60,0.060,0.100)]
    seg = 7; prof = []
    for (z, cx, r) in st:
        pts = ", ".join(f"({f4(cx+r*math.cos(2*math.pi*i/seg))}, {f4(r*math.sin(2*math.pi*i/seg))})" for i in range(seg))
        prof.append(f"({f4(z)}, [{pts}])")
    part("t_trunk", "loft([\n    " + ",\n    ".join(prof) + "\n  ]) | smooth(20)", BARK)
    # kök çıkıntıları
    for i, az in enumerate([35, 125, 215, 305]):
        part(f"t_root{i+1}", f"cone(0.075, 0.022, 0.27, segs=6) | move(0, 0, 0.135) | rot(0, 60, 0) | rot(0, 0, {az}) | move(0, 0, 0.08)", BARK)

    # taç bulut kütlesi: sıkı üst üste 15 top — (merkez, r, malzeme)
    blobs = [
        (( 0.00, 0.00, 2.95), 1.02, LEAF1),   # çekirdek
        (( 0.10, 0.10, 3.60), 0.78, LEAF4),   # tepe (güneşli)
        ((-0.95, 0.25, 2.60), 0.80, LEAF2),   # sol
        (( 1.00,-0.20, 2.65), 0.84, LEAF1),   # sağ
        (( 0.15, 0.95, 2.50), 0.74, LEAF3),   # ön
        ((-0.15,-0.95, 2.60), 0.78, LEAF2),   # arka
        ((-0.75, 0.70, 1.80), 0.60, LEAF3),   # etek ön-sol (alçak)
        (( 0.75, 0.65, 1.75), 0.62, LEAF2),   # etek ön-sağ (alçak)
        ((-1.05,-0.30, 1.90), 0.62, LEAF1),   # etek sol (alçak)
        (( 1.05, 0.35, 1.95), 0.60, LEAF3),   # etek sağ (alçak)
        ((-0.55,-0.45, 3.25), 0.62, LEAF3),   # üst sol dolgu
        (( 0.60, 0.50, 3.35), 0.60, LEAF4),   # üst sağ dolgu (güneşli)
        ((-0.45, 0.35, 3.55), 0.55, LEAF2),   # tepe sol
        (( 0.50,-0.30, 3.60), 0.55, LEAF4),   # tepe sağ (güneşli)
        (( 0.05, 0.80, 1.80), 0.58, LEAF2),   # etek ön orta (alçak)
        ((-0.90, 0.85, 2.50), 0.48, LEAF2),   # dolgu ön-sol
        (( 0.95, 0.75, 2.60), 0.48, LEAF3),   # dolgu ön-sağ
        ((-1.15,-0.55, 2.50), 0.48, LEAF3),   # dolgu sol-arka
        (( 1.20,-0.60, 2.45), 0.48, LEAF2),   # dolgu sağ-arka
        ((-0.35, 0.15, 3.95), 0.46, LEAF4),   # dolgu tepe (güneşli)
        (( 0.35,-0.55, 3.30), 0.46, LEAF1),   # dolgu arka-üst
    ]
    S = (0.05, 0.0, 1.25)  # dal başlangıcı
    apple_count = 0
    for bi, (C, r, m) in enumerate(blobs):
        # dal: gövdeden top merkezine doğru (eteğin altında görünür)
        E = (S[0]+(C[0]-S[0])*0.5, S[1]+(C[1]-S[1])*0.5, S[2]+(C[2]-S[2])*0.5)
        dx, dy, dz = E[0]-S[0], E[1]-S[1], E[2]-S[2]
        ln = math.sqrt(dx*dx+dy*dy+dz*dz)
        tilt = math.degrees(math.acos(max(-1, min(1, dz/ln))))
        az = math.degrees(math.atan2(dy, dx))
        part(f"t_branch{bi+1}", f"cone(0.062, 0.026, {n(ln)}, segs=6) | move(0, 0, {n(ln/2)}) | rot(0, {n(tilt)}, 0) | rot(0, 0, {n(az)}) | move({n(S[0])}, {n(S[1])}, {n(S[2])})", BARK)
        # taç topu (hafif basık, yumuşak)
        squash = (1.07, 1.0, 0.92) if bi % 2 == 0 else (1.0, 1.06, 0.95)
        part(f"t_canopy{bi+1}", f"sphere({n(r)}, segs=10, rings=7) | scale({squash[0]}, {squash[1]}, {squash[2]}) | move({n(C[0])}, {n(C[1])}, {n(C[2])}) | smooth(60)", m)
        # elmalar: dışa bakan yüzeylere bolca (prosedürel düzenli)
        na = 4 if r > 0.7 else (3 if r > 0.55 else 2)
        for ai in range(na):
            azd = bi*47 + ai*(360.0/na) + (bi % 2)*30
            eld = 66 + ((bi+ai) % 3)*15
            azr, elr = math.radians(azd), math.radians(eld)
            d = (math.sin(elr)*math.cos(azr), math.sin(elr)*math.sin(azr), math.cos(elr))
            px = C[0] + d[0]*r*0.97*squash[0]
            py = C[1] + d[1]*r*0.97*squash[1]
            pz = C[2] + d[2]*r*0.97*squash[2]
            ar = 0.098 if (bi+ai) % 3 else 0.108
            apple_count += 1
            part(f"t_apple{apple_count}", f"sphere({n(ar)}, segs=7, rings=5) | scale(1, 1, 1.08) | move({n(px)}, {n(py)}, {n(pz)})",
                 APPLE1 if (bi+ai) % 2 == 0 else APPLE2)
    # yere düşmüş elmalar
    for i, (gx, gy) in enumerate([(0.6,0.45),(-0.55,0.6),(0.2,-0.75)]):
        part(f"t_fallen{i+1}", f"sphere(0.065, segs=7, rings=5) | move({n(gx)}, {n(gy)}, 0.06)", APPLE2 if i % 2 else APPLE1)
    return parts


def build_tree():
    L = ["# v4 elma ağacı: kısa gövde (etekle örtülü), bulut taç (21 top), bol iri elma. Boy ~4.4 m, taç ~3.8 m.\n"]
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
